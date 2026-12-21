"""Public CLI behavior, using exclusively fictional law and data."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import runpy
import stat
from types import SimpleNamespace
from unittest.mock import Mock
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "legal-roundtable.py"
SCOPE = {"jurisdiction": "synthetic", "forum": "Fictional Council", "governing_law": "Fictional Code",
         "as_of": "2025-01-01", "event_date": "2024-12-01", "calendar": "Gregorian",
         "purpose": "contract", "audience": "lawyer", "issue": "Fictional cancellation clause",
         "data_class": "synthetic"}
SOURCE = {"id": "s1", "registry_source": "fictional-gazette", "kind": "legislation",
          "title": "Synthetic Code", "url": "https://example.invalid/code",
          "pinpoint": "SYNTHETIC section 4", "published": "2024-01-01", "valid_from": "2024-01-01",
          "valid_until": None, "checked_on": "2025-01-02", "status": "applicable_asserted",
          "review": "human_asserted", "weight": "not_applicable", "adverse": "not_applicable",
          "excerpt": "SYNTHETIC: a fictional cancellation clause."}
DOC = {"scope": SCOPE, "policy": {"only": ["legal_contract_drafter"], "max_participants": 1},
       "sources": [SOURCE], "claims": [{"id": "c1", "kind": "legal", "text": "Fictional proposition",
          "citations": [{"source": "s1", "relation": "supports"}]}],
       "responses": [{"role": "legal_contract_drafter", "stage": "independent", "status": "received",
                       "text": "Synthetic opinion."}],
       "draft": {"status": "draft", "text": "Fictional draft only."}}


def cli(command, value=None, extra=()):
    data = value if isinstance(value, str) else json.dumps(value) if value is not None else None
    return subprocess.run([sys.executable, "-B", str(ENTRY), command, *extra],
                          input=data, text=True, capture_output=True, timeout=15)


class LegalRoundtable(unittest.TestCase):
    def test_all_enabled_and_no_execution(self):
        r = cli("plan")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertGreaterEqual(d["counts"]["total"], 30)
        self.assertEqual(d["counts"]["enabled"], d["counts"]["total"])
        self.assertEqual(d["counts"]["planned"], d["counts"]["total"])
        self.assertEqual(d["counts"]["recorded"], 0)
        self.assertEqual(d["budget"]["max_specialist_calls"], d["counts"]["planned"])
        self.assertEqual(d["execution"], "not_attempted")

    def test_explicit_budget_and_selection(self):
        r = cli("plan", {"only": ["legal_contract_drafter", "legal_citation_verifier"], "max_participants": 1})
        d = json.loads(r.stdout)
        self.assertEqual(d["counts"]["enabled"], 2)
        self.assertEqual(d["counts"]["planned"], 1)
        self.assertEqual(d["counts"]["budget_deferred"], 1)
        self.assertEqual(d["planned_order"], ["legal_contract_drafter"])

    def test_scope_and_unknown_status_hold(self):
        d = copy.deepcopy(DOC)
        del d["scope"]["forum"]
        d["sources"][0]["status"] = "unknown"
        r = cli("validate", d)
        self.assertEqual(r.returncode, 10)
        v = json.loads(r.stdout)
        self.assertEqual(v["status"], "HOLD")
        self.assertIn("SCOPE_REQUIRED:forum", v["issues"])
        self.assertTrue(any("AUTHORITY_STATUS" in item for item in v["issues"]))

    def test_complete_metadata_still_needs_lawyer(self):
        r = cli("validate", DOC)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["status"], "REVIEW_REQUIRED")
        self.assertTrue(d["lawyer_review_required"])
        self.assertFalse(d["authenticity_verified"])

    def test_valid_until_must_be_explicit(self):
        d=copy.deepcopy(DOC)
        del d["sources"][0]["valid_until"]
        r=cli("validate",d)
        self.assertEqual(r.returncode,10)
        self.assertTrue(any("VALID_UNTIL_UNKNOWN" in item for item in json.loads(r.stdout)["issues"]))

    def test_invented_calendar_and_profile_mismatch_hold(self):
        for cal in ("made_up","Solar Hijri"):
            d=copy.deepcopy(DOC)
            d["scope"].update({"calendar":cal,"event_original":"unverified","as_of_original":"unverified"})
            r=cli("validate",d)
            self.assertEqual(r.returncode,10)
            self.assertIn("CALENDAR_UNSUPPORTED_OR_MISMATCH",json.loads(r.stdout)["issues"])

    def test_inconsistent_usage_counters_refused(self):
        d=copy.deepcopy(DOC)
        d["responses"][0]["usage"]={"input_tokens":100,"output_tokens":100,"total_tokens":0}
        self.assertEqual(cli("report",d).returncode,2)
        self.assertEqual(cli("validate",d).returncode,2)

    def test_lexical_unsafe_path_and_reparse(self):
        module=runpy.run_path(str(ENTRY))
        for path in (r"\\server\share\input.json", "//server/share/input.json",
                     r"\\?\C:\secret.json", "../fixture.json", ".ssh/file.json", ".git/output.html",
                     "credentials.json"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    module["lexical_path"](path)
        node=Mock()
        node.lstat.return_value=SimpleNamespace(st_mode=stat.S_IFDIR,st_file_attributes=0x400)
        self.assertTrue(module["unsafe_link"](node))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            sensitive=root/".git";sensitive.mkdir()
            out=sensitive/"viewer.html"
            self.assertEqual(cli("ui",extra=("--output",str(out))).returncode,2)
            self.assertFalse(out.exists())
            # Actual symlink behavior on this platform (Windows privilege may
            # be unavailable; portable reparse classification remains tested).
            real=root/"real";real.mkdir();link=root/"link"
            try:
                link.symlink_to(real,target_is_directory=True)
            except OSError:
                if sys.platform!="win32":raise
            else:
                self.assertEqual(cli("ui",extra=("--output",str(link/"new.html"))).returncode,2)
                self.assertFalse((real/"new.html").exists())

    def test_expired_citation_and_adverse_hold(self):
        d = copy.deepcopy(DOC)
        d["sources"][0].update({"valid_until": "2024-11-30", "adverse": "adverse", "status": "superseded"})
        r = cli("validate", d)
        self.assertEqual(r.returncode, 10)
        issues = json.loads(r.stdout)["issues"]
        self.assertTrue(any("TIME_MISMATCH" in item for item in issues))
        self.assertTrue(any("ADVERSE" in item for item in issues))

    def test_fake_citation_contradiction_and_unverified_hold(self):
        d = copy.deepcopy(DOC)
        d["sources"][0]["review"] = "unverified"
        d["claims"][0]["citations"].extend([{"source": "missing-citation", "relation": "supports"},
                                          {"source": "s1", "relation": "contradicts"}])
        r = cli("validate", d)
        self.assertEqual(r.returncode, 10)
        issues = json.loads(r.stdout)["issues"]
        self.assertTrue(any("UNVERIFIED" in item for item in issues))
        self.assertTrue(any("MISSING_SOURCE" in item for item in issues))
        self.assertTrue(any("CONTRADICTION" in item for item in issues))

    def test_secondary_is_not_primary_authority(self):
        d = copy.deepcopy(DOC)
        d["sources"][0].update({"kind": "secondary", "registry_source": "fictional-commentary"})
        r = cli("validate", d)
        self.assertEqual(r.returncode, 10)
        self.assertTrue(any("PRIMARY_REQUIRED" in item for item in json.loads(r.stdout)["issues"]))

    def test_reports_preserve_received_and_usage_unknown(self):
        r = cli("report", DOC)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["status"], "REVIEW_REQUIRED")
        self.assertEqual(d["coverage"]["received"], 1)
        self.assertIsNone(d["usage"]["total_tokens"]["all_recorded_total"])
        self.assertEqual(d["responses"][0]["text"], "Synthetic opinion.")
        self.assertIn("Fictional draft only.", cli("report", DOC, ("--format", "markdown")).stdout)
        self.assertIn("DRAFT", cli("report", DOC, ("--format", "markdown")).stdout)

    def test_future_event_after_as_of_holds(self):
        data=copy.deepcopy(DOC)
        data["scope"]["event_date"]="2025-02-01"
        r=cli("validate",data)
        self.assertEqual(r.returncode,10)
        self.assertIn("EVENT_AFTER_AS_OF",json.loads(r.stdout)["issues"])

    def test_no_received_stage_is_incomplete_not_a_meeting(self):
        data=copy.deepcopy(DOC)
        data["responses"]=[]
        r=cli("report",data)
        self.assertEqual(r.returncode,0)
        self.assertEqual(json.loads(r.stdout)["coverage"]["status"],"incomplete")

    def test_registry_is_explicitly_configurable(self):
        data=copy.deepcopy(DOC)
        data["scope"].update({"jurisdiction":"custom-test","data_class":"synthetic"})
        data["sources"][0].update({"registry_source":"custom-source","url":"https://public-source.invalid/legal"})
        reg={"custom-test":{"label":"Fictional custom schema test","calendar":"Gregorian","hierarchy":"Human verification required","synthetic":True,"sources":[{"id":"custom-source","host":"public-source.invalid","kind":["legislation"],"primary":True}]}}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp).resolve()/"registry.json"
            path.write_text(json.dumps(reg))
            r=cli("validate",data,("--registry",str(path)))
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)["status"],"REVIEW_REQUIRED")

    def test_private_data_and_schema_refused_without_echo(self):
        d = copy.deepcopy(DOC)
        d["scope"]["data_class"] = "private"
        d["draft"]["text"] = "PRIVATE-SENTINEL"
        r = cli("report", d)
        self.assertEqual(r.returncode, 10)
        self.assertNotIn("PRIVATE-SENTINEL", r.stdout + r.stderr)
        r = cli("validate", '{"scope":{},"scope":{"SECRET":"private"}}')
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("SECRET", r.stdout + r.stderr)
        self.assertEqual(cli("plan", "x" * 1100000).returncode, 2)

    def test_ui_is_local_five_locale_no_external_assets(self):
        r = cli("ui")
        self.assertEqual(r.returncode, 0, r.stderr)
        for locale in ('"en"', '"fa"', '"ar"', '"zh-CN"', '"hi"'):
            self.assertIn(locale, r.stdout)
        self.assertIn("Content-Security-Policy", r.stdout)
        self.assertIn("connect-src 'none'", r.stdout)
        self.assertIn("rtl", r.stdout)
        self.assertNotIn("https://", r.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp).resolve() / "ui.html"
            self.assertEqual(cli("ui", extra=("--output", str(out))).returncode, 0)
            before = out.read_bytes()
            self.assertNotEqual(cli("ui", extra=("--output", str(out))).returncode, 0)
            self.assertEqual(out.read_bytes(), before)

    def test_synthetic_example_files(self):
        for name in ("contract", "article", "litigation", "defense"):
            path = ROOT / "examples" / (name + ".json")
            r = cli("report", extra=("--input", str(path)))
            self.assertIn(r.returncode, (0, 10), r.stderr)
            self.assertEqual(json.loads(r.stdout)["scope"]["data_class"], "synthetic")


if __name__ == "__main__":
    unittest.main()
