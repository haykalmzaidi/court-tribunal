"""Tests for the blueprint provenance audit (court.py verify-sources).

Run from the repository root:

    python -m unittest discover -s tests -v
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COURT_PY = ROOT / ".opencode" / "skills" / "court" / "court.py"


def run(args, cwd=ROOT):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=120,
    )


def blueprint(**overrides):
    data = {
        "domain_mode": "universal",
        "web_verified": True,
        "sources": [
            {"title": "A real standard", "url": "https://example.org/standard", "version_or_date": "2026", "establishes": "the rule"}
        ],
        "quantitative_methodology": ["exact metric with a bound"],
        "qualitative_methodology": ["construct-validity criterion"],
        "unverified_caveats": [],
    }
    data.update(overrides)
    return data


class TestVerifySources(unittest.TestCase):
    def _audit(self, data, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "blueprint.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return run([COURT_PY, "verify-sources", "--file", path, *extra])

    def test_complete_blueprint_passes(self):
        result = self._audit(blueprint())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("audit: OK", result.stdout)

    def test_missing_source_field_fails(self):
        data = blueprint()
        del data["sources"][0]["url"]
        result = self._audit(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing url", result.stdout)

    def test_duplicate_url_fails(self):
        src = {"title": "B", "url": "https://example.org/standard", "version_or_date": "2026", "establishes": "again"}
        result = self._audit(blueprint(sources=blueprint()["sources"] + [src]))
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicates the url", result.stdout)

    def test_non_web_url_fails(self):
        data = blueprint(sources=[{"title": "T", "url": "file:///etc/passwd", "version_or_date": "x", "establishes": "y"}])
        result = self._audit(data)
        self.assertEqual(result.returncode, 1)
        self.assertIn("non-web url", result.stdout)

    def test_unverified_without_disclosure_fails(self):
        result = self._audit(blueprint(web_verified=False))
        self.assertEqual(result.returncode, 1)
        self.assertIn("unverified_caveats", result.stdout)

    def test_unverified_with_disclosure_passes(self):
        result = self._audit(blueprint(web_verified=False, unverified_caveats=["paywalled statute not reachable"]))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_empty_sources_fails(self):
        result = self._audit(blueprint(sources=[]))
        self.assertEqual(result.returncode, 1)
        self.assertIn("sources[] is missing or empty", result.stdout)

    def test_invalid_json_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "blueprint.json"
            path.write_text("{not json", encoding="utf-8")
            result = run([COURT_PY, "verify-sources", "--file", path])
        self.assertEqual(result.returncode, 1)
        self.assertIn("invalid blueprint JSON", result.stderr)

    def test_missing_file_fails(self):
        result = run([COURT_PY, "verify-sources", "--file", ROOT / "does-not-exist.json"])
        self.assertEqual(result.returncode, 1)
        self.assertIn("blueprint not found", result.stderr)

    def test_fetch_is_opt_in(self):
        result = self._audit(blueprint())
        self.assertNotIn("reachable", result.stdout)


if __name__ == "__main__":
    unittest.main()
