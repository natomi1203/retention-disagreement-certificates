#!/usr/bin/env python3
"""Fail-closed verification for the aggregate-only public release."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path, PurePosixPath
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reference.retention_disagreement import build_certificate  # noqa: E402


class VerificationError(RuntimeError):
    """Raised when any public-release invariant fails."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def close(actual: float, expected: float, context: str, tolerance: float = 1e-12) -> None:
    require(
        math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance),
        f"{context}: expected {expected!r}, found {actual!r}",
    )


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise VerificationError(f"cannot parse JSON artifact {path.relative_to(ROOT)}: {error}") from error
    require(isinstance(value, dict), f"JSON artifact must have an object root: {path.relative_to(ROOT)}")
    return value


def expected_artifact_paths() -> set[str]:
    paths = {"README.md", "CITATION.cff", "PUBLICATION_BOUNDARY.md"}
    paths.update(path.relative_to(ROOT).as_posix() for path in sorted((ROOT / "evidence").glob("*.json")))
    paths.update(
        path.relative_to(ROOT).as_posix()
        for path in sorted((ROOT / "protocols").iterdir())
        if path.is_file() and path.suffix in {".json", ".md"}
    )
    for relative in (
        "paper/paper.pdf",
        "paper/paper.tex",
        "paper/references.bib",
        "paper/CITATION_AUDIT.md",
        "paper/retention-disagreement-phase.svg",
    ):
        paths.add(relative)
    for directory, pattern in (("scripts", "*.py"), ("reference", "*.py"), ("tests", "test_*.py")):
        paths.update(
            path.relative_to(ROOT).as_posix()
            for path in sorted((ROOT / directory).glob(pattern))
            if path.is_file()
        )
    return paths


def load_manifest(release: dict[str, Any]) -> dict[str, str]:
    manifest_path = ROOT / "MANIFEST.sha256"
    require(manifest_path.is_file(), "MANIFEST.sha256 is missing")
    require(
        digest(manifest_path) == release.get("artifact_manifest_sha256"),
        "MANIFEST.sha256 does not match RELEASE.json",
    )

    entries: dict[str, str] = {}
    for line_number, line in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), start=1):
        require(bool(line.strip()), f"blank line in MANIFEST.sha256 at line {line_number}")
        parts = line.split("  ", 1)
        require(len(parts) == 2, f"invalid MANIFEST.sha256 line {line_number}")
        expected_digest, relative = parts
        require(len(expected_digest) == 64, f"invalid SHA-256 length at manifest line {line_number}")
        require(all(character in "0123456789abcdef" for character in expected_digest), f"invalid SHA-256 at manifest line {line_number}")
        pure_path = PurePosixPath(relative)
        require(not pure_path.is_absolute() and ".." not in pure_path.parts, f"unsafe manifest path: {relative}")
        require(relative not in entries, f"duplicate manifest path: {relative}")
        entries[relative] = expected_digest

    expected_paths = expected_artifact_paths()
    require(set(entries) == expected_paths, "manifest path set does not match the public artifact set")
    for relative, expected_digest in entries.items():
        path = ROOT / relative
        require(path.is_file(), f"manifest artifact is missing: {relative}")
        require(digest(path) == expected_digest, f"artifact digest mismatch: {relative}")
    return entries


def verify_json_identity(path: Path, artifact: dict[str, Any]) -> None:
    identity_keys = ("schema_version", "protocol_version", "amendment_version", "binding_version", "manifest_version")
    require(
        any(isinstance(artifact.get(key), str) and artifact[key] for key in identity_keys),
        f"JSON artifact has no schema/protocol identity: {path.relative_to(ROOT)}",
    )


def verify_private_marker_boundary(paths: set[str]) -> None:
    forbidden = (
        "/" + "Users/",
        "gs" + "://",
        "s3" + "://",
        "BE" + "GIN " + "PRIVATE " + "KEY",
        "AK" + "IA",
        "AI" + "za",
        "gh" + "p_",
        "X " + "Pipelines",
        "Shi" + "buya",
        "Fu" + "dan",
        "Kau" + "che",
        "KM" + "CR",
    )
    text_paths = set(paths) | {"RELEASE.json", "MANIFEST.sha256"}
    for relative in sorted(text_paths):
        path = ROOT / relative
        if path.suffix == ".pdf":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise VerificationError(f"cannot scan {relative} for private markers: {error}") from error
        require(not any(marker in text for marker in forbidden), f"private marker found in {relative}")


def verify_release() -> None:
    release = load_json(ROOT / "RELEASE.json")
    require(release.get("schema_version") == "retention_disagreement_public_release_v2", "unexpected release schema")
    require(release.get("version") == "1.2.0", "unexpected release version")
    require(release.get("source_revision") == "f2b9f3030acb9c9d68bf67da5138e464bf5ffa72", "unexpected private source revision")
    for field in ("raw_data_published", "row_level_candidates_published", "identifiers_published", "production_authorization"):
        require(release.get(field) is False, f"release boundary field must be false: {field}")
    require(release.get("empirical_probability_sample") is False, "empirical studies must be classified as fixed cohorts")
    require(
        release.get("private_chronology_independently_verified") is False,
        "private chronology must not be represented as independently verified",
    )

    manifest = load_manifest(release)
    pdf = ROOT / "paper" / "paper.pdf"
    require(pdf.read_bytes().startswith(b"%PDF-"), "paper/paper.pdf is not a PDF")
    require(digest(pdf) == release.get("pdf_sha256"), "paper PDF digest mismatch")

    evidence_paths = sorted((ROOT / "evidence").glob("*.json"))
    protocol_json_paths = sorted((ROOT / "protocols").glob("*.json"))
    protocol_paths = sorted(path for path in (ROOT / "protocols").iterdir() if path.is_file())
    require(len(evidence_paths) == release.get("evidence_files") == 11, "unexpected evidence file count")
    require(len(protocol_paths) == release.get("protocol_files") == 21, "unexpected protocol file count")
    for path in evidence_paths + protocol_json_paths:
        verify_json_identity(path, load_json(path))

    certificates_path = ROOT / "evidence" / "disagreement_effect_certificates_v1.json"
    certificate_artifact = load_json(certificates_path)
    require(
        "model-based superpopulation sensitivity" in certificate_artifact.get("reported_cap_role", ""),
        "certificate cap role is not classified as a sensitivity analysis",
    )
    require(
        "none is represented as a probability sample" in certificate_artifact.get("empirical_sampling_classification", ""),
        "empirical sampling classification is missing",
    )
    certificates = certificate_artifact.get("certificates")
    require(isinstance(certificates, dict), "certificate artifact has no certificates object")

    expected_certificates = {
        "online_retail_validation": (0, 1959, 0.005),
        "online_retail_locked_test": (0, 2690, 0.005),
        "amazon_musical_instruments_target_blind_pilot": (4096, 4096, 0.005),
    }
    for name, (disagreeing, total, minimum_effect) in expected_certificates.items():
        record = certificates.get(name)
        require(isinstance(record, dict), f"missing certificate: {name}")
        require(record.get("disagreeing_clusters") == disagreeing, f"wrong disagreeing count: {name}")
        require(record.get("total_clusters") == total, f"wrong total count: {name}")
        close(float(record.get("minimum_effect_of_interest")), minimum_effect, f"minimum effect: {name}")
        expected = build_certificate(disagreeing, total, minimum_effect)
        close(float(record.get("bounded_metric_effect_upper")), expected.bounded_metric_effect_upper, f"effect upper: {name}")
        close(
            float(record.get("one_sided_upper_disagreement_probability")),
            expected.upper_disagreement_probability,
            f"disagreement upper: {name}",
        )

    amazon_certificate = certificates["amazon_musical_instruments_target_blind_pilot"]
    close(
        float(amazon_certificate.get("operational_admission_disagreement_threshold")),
        0.02,
        "Amazon operational admission threshold",
    )
    require(
        certificate_artifact.get("inputs_sha256", {}).get("reference_implementation")
        == manifest.get("reference/retention_disagreement.py"),
        "certificate reference implementation digest is not bound to the public implementation",
    )

    amazon_artifact = load_json(ROOT / "evidence" / "amazon_musical_instruments_external_result_v1.json")
    amazon_gate = amazon_artifact.get("label_free_admission_gate", {})
    close(float(amazon_gate.get("thresholds", {}).get("candidate")), 0.02, "Amazon candidate gate")
    close(float(amazon_gate.get("thresholds", {}).get("first_prune")), 0.02, "Amazon first-prune gate")
    amazon = amazon_artifact["locked_result"]["primary_true_sum_minus_max_recall"]
    require(amazon.get("clusters") == 23039, "wrong Amazon locked cluster count")
    close(float(amazon.get("estimate")), -0.03271264667158587, "Amazon primary estimate")
    require(
        amazon.get("ci95") == [-0.03550501323842181, -0.029920280104749924],
        "wrong Amazon primary confidence interval",
    )

    taobao = load_json(ROOT / "evidence" / "taobao_learned_narrow_beam_result_v3.json")["locked"]["contrasts"]
    require(taobao["learned_tree_recall"].get("clusters") == 20148, "wrong Taobao locked cluster count")
    close(float(taobao["learned_tree_recall"].get("estimate")), -0.000048116162618842794, "Taobao Recall estimate")
    close(float(taobao["learned_tree_path_survival"].get("estimate")), 0.003576864535768645, "Taobao path estimate")
    close(float(taobao["learned_tree_path_survival"].get("holm_adjusted_p")), 0.00039996000399960006, "Taobao adjusted p")

    verify_private_marker_boundary(set(manifest))


def main() -> None:
    try:
        verify_release()
    except (VerificationError, KeyError, TypeError, ValueError, OSError) as error:
        print(f"retention-disagreement public release: FAIL: {error}", file=sys.stderr)
        raise SystemExit(1) from error
    print("retention-disagreement public release: PASS")


if __name__ == "__main__":
    main()
