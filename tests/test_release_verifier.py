from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_verifier(repository: Path, optimized: bool = False) -> subprocess.CompletedProcess[str]:
    command = [sys.executable]
    if optimized:
        command.append("-O")
    command.append(str(repository / "scripts" / "verify_release.py"))
    return subprocess.run(command, cwd=repository, text=True, capture_output=True, check=False)


class ReleaseVerifierTests(unittest.TestCase):
    def copy_release(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory()
        destination = Path(temporary.name) / "release"
        shutil.copytree(
            ROOT,
            destination,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store"),
        )
        return temporary, destination

    def test_clean_release_passes_normal_and_optimized_python(self) -> None:
        for optimized in (False, True):
            result = run_verifier(ROOT, optimized=optimized)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("public release: PASS", result.stdout)

    def test_empty_evidence_artifact_fails(self) -> None:
        temporary, repository = self.copy_release()
        self.addCleanup(temporary.cleanup)
        path = repository / "evidence" / "retention_disagreement_phase_diagram_v2.json"
        path.write_text("{}\n", encoding="utf-8")
        result = run_verifier(repository)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL", result.stderr)

    def test_corrupted_estimate_fails_under_optimized_python(self) -> None:
        temporary, repository = self.copy_release()
        self.addCleanup(temporary.cleanup)
        path = repository / "evidence" / "amazon_musical_instruments_external_result_v1.json"
        artifact = json.loads(path.read_text(encoding="utf-8"))
        artifact["locked_result"]["primary_true_sum_minus_max_recall"]["estimate"] = -0.999
        path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        result = run_verifier(repository, optimized=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL", result.stderr)

    def test_missing_protocol_fails(self) -> None:
        temporary, repository = self.copy_release()
        self.addCleanup(temporary.cleanup)
        (repository / "protocols" / "reachability_protocol.json").unlink()
        result = run_verifier(repository)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL", result.stderr)

    def test_false_probability_sample_claim_fails(self) -> None:
        temporary, repository = self.copy_release()
        self.addCleanup(temporary.cleanup)
        path = repository / "RELEASE.json"
        artifact = json.loads(path.read_text(encoding="utf-8"))
        artifact["empirical_probability_sample"] = True
        path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
        result = run_verifier(repository)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL", result.stderr)


if __name__ == "__main__":
    unittest.main()
