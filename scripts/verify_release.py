#!/usr/bin/env python3
"""Verify the aggregate-only public release for the third PTD paper."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def close(actual: float, expected: float, tolerance: float = 1e-12) -> None:
    assert math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance), (actual, expected)


def main() -> None:
    release = json.loads((ROOT / "RELEASE.json").read_text(encoding="utf-8"))
    assert release["schema_version"] == "retention_disagreement_public_release_v1"
    assert release["source_revision"] == "f2b9f3030acb9c9d68bf67da5138e464bf5ffa72"
    assert release["raw_data_published"] is False
    assert release["row_level_candidates_published"] is False
    assert release["identifiers_published"] is False
    assert release["production_authorization"] is False

    pdf = ROOT / "paper" / "paper.pdf"
    assert pdf.read_bytes().startswith(b"%PDF-")
    assert digest(pdf) == release["pdf_sha256"]

    evidence_paths = sorted((ROOT / "evidence").glob("*.json"))
    protocol_paths = sorted((ROOT / "protocols").glob("*.json"))
    assert len(evidence_paths) == release["evidence_files"] == 11
    assert len(list((ROOT / "protocols").iterdir())) == release["protocol_files"] == 20
    for path in evidence_paths + protocol_paths:
        json.loads(path.read_text(encoding="utf-8"))

    certificates = json.loads(
        (ROOT / "evidence" / "disagreement_effect_certificates_v1.json").read_text(encoding="utf-8")
    )["certificates"]
    close(certificates["online_retail_validation"]["bounded_metric_effect_upper"], 0.0015280463916598208)
    close(certificates["online_retail_locked_test"]["bounded_metric_effect_upper"], 0.0011130352365503748)

    amazon = json.loads(
        (ROOT / "evidence" / "amazon_musical_instruments_external_result_v1.json").read_text(encoding="utf-8")
    )["locked_result"]["primary_true_sum_minus_max_recall"]
    assert amazon["clusters"] == 23039
    close(amazon["estimate"], -0.03271264667158587)
    assert amazon["ci95"] == [-0.03550501323842181, -0.029920280104749924]

    taobao = json.loads(
        (ROOT / "evidence" / "taobao_learned_narrow_beam_result_v3.json").read_text(encoding="utf-8")
    )["locked"]["contrasts"]
    assert taobao["learned_tree_recall"]["clusters"] == 20148
    close(taobao["learned_tree_recall"]["estimate"], -0.000048116162618842794)
    close(taobao["learned_tree_path_survival"]["estimate"], 0.003576864535768645)
    close(taobao["learned_tree_path_survival"]["holm_adjusted_p"], 0.00039996000399960006)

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
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix == ".pdf":
            continue
        text = path.read_text(encoding="utf-8")
        assert not any(marker in text for marker in forbidden), (path, "private marker")

    print("retention-disagreement public release: PASS")


if __name__ == "__main__":
    main()
