#!/usr/bin/env python3
"""Tests for check_vault.py: run with `python -m unittest scripts/test_check_vault.py`."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from check_vault import check  # noqa: E402


def person(name, born, page=None, birth=None, spouse=()):
    return {"displayName": name, "birthDate": born, "personPage": page,
            "birthUnionId": birth, "spouseUnionIds": list(spouse), "sex": "M"}


class CheckVault(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.write("family-tree.json", json.dumps({
            "people": {"I7": person("Child", "1902", "people/child.md", "F1"),
                       "P": person("Parent", "1900", "people/parent.md", spouse=["F1"])},
            "unions": {"F1": {"partnerIds": ["P"], "childIds": ["I7"]}}}))
        self.write("web/lib/birthPlaceChartColors.ts", "test: (n) => /\\bchile\\b/.test(n),")
        self.write("people/child.md", "---\ntreeId: I7\n---\n[r](../sources/corpus/a/reference.md) [x](gone.md)\n")
        self.write("sources/corpus/a/extracted.pdf.md", "![](_page_1_Picture_2.jpeg)\n")
        self.write("people/parent.md", "---\ntreeId: P\n---\nNo evidence.\n")
        self.write("sources/corpus/a/reference.md", "[p](../../../people/parent.md)\n")
        self.write("sources/corpus/a/source.yaml", "remote:\n  primary_pdf_url: x\nfiles:\n  scan: media/none.jpg\n")
        self.write("sources/corpus/a/transcription.fr.md", "Texte\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_finds_each_planted_problem(self):
        found = {code for code, _, _ in check(self.root)[0]}
        self.assertEqual(found, {"tree-date", "page-unsourced", "broken-link", "file-missing",
                                 "pdf-not-kept", "no-translation", "one-way", "lost-picture",
                                 "birthplace-missing"})

    def test_people_cut_off_from_the_direct_line(self):
        tree = json.loads((self.root / "family-tree.json").read_text())
        tree["people"]["X"] = person("Stranger", "1800")
        self.write("family-tree.json", json.dumps(tree))
        found = [subject for code, subject, _ in check(self.root)[0] if code == "tree-island"]
        self.assertEqual(found, ["X"])

    def test_birthplace_the_chart_cannot_colour(self):
        tree = json.loads((self.root / "family-tree.json").read_text())
        tree["people"]["I7"]["birthPlace"] = "Parral, Chile"
        tree["people"]["P"]["birthPlace"] = "Atlantis"
        self.write("family-tree.json", json.dumps(tree))
        found = [(code, detail) for code, _, detail in check(self.root)[0] if code.startswith("birthplace")]
        self.assertEqual(found, [("birthplace-unmapped", "Parent: Atlantis")])


if __name__ == "__main__":
    unittest.main()
