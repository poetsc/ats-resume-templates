import os
import sys
import tempfile
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "src"))

from ats_resume_check.cli import audit_file, diff_numeric_facts, main  # noqa: E402


class TestAtsResumeCheck(unittest.TestCase):
    def test_all_19_repo_docx_templates_pass(self):
        docx_dir = os.path.join(REPO_ROOT, "templates", "docx")
        files = sorted(f for f in os.listdir(docx_dir) if f.endswith(".docx"))
        self.assertEqual(len(files), 19)
        for name in files:
            res = audit_file(os.path.join(docx_dir, name))
            self.assertTrue(res["passed"], f"Template failed: {name} -> {res['issues']}")
            self.assertEqual(res["stats"]["textboxes"], 0)
            self.assertEqual(res["stats"]["nested_tables"], 0)
            self.assertEqual(res["stats"]["header_contact_hits"], 0)

    def test_trapped_docx_caught(self):
        doc_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:body>
            <w:p><w:r><w:t>Experience Education Skills **bold** \u200b</w:t></w:r></w:p>
            <w:txbxContent><w:p><w:r><w:t>Hidden textbox</w:t></w:r></w:p></w:txbxContent>
          </w:body>
        </w:document>"""
        hdr_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:p><w:r><w:t>alex@example.com | (415) 555-0192</w:t></w:r></w:p>
        </w:hdr>"""
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "trapped.docx")
            with zipfile.ZipFile(p, "w") as zf:
                zf.writestr("word/document.xml", doc_xml)
                zf.writestr("word/header1.xml", hdr_xml)
            res = audit_file(p)
            codes = {i["code"] for i in res["issues"]}
            self.assertFalse(res["passed"])
            self.assertIn("DOCX_TEXTBOX", codes)
            self.assertIn("CONTACT_IN_HEADER_FOOTER", codes)
            self.assertIn("INVISIBLE_UNICODE_CHARS", codes)
            self.assertIn("STRAY_MARKDOWN_MARKERS", codes)

    def test_numeric_fact_diff_catches_hallucinated_metrics(self):
        orig = "Experience\nEducation\nSkills\nBuilt Go API handling 1,200 RPS and reduced latency from 780ms to 95ms."
        rewritten = (
            "Experience\nEducation\nSkills\n"
            "Architected Go API handling 1200 RPS, cutting latency from 780ms to 95ms, "
            "boosting revenue by 42% and serving 10k QPS across 50万 users."
        )
        unverified = diff_numeric_facts(orig, rewritten)
        self.assertIn("42%", unverified)
        self.assertIn("10k", [u.lower() for u in unverified])
        self.assertIn("50万", unverified)
        # 1200 RPS, 780ms, 95ms already existed in original
        self.assertNotIn("780ms", unverified)
        self.assertNotIn("95ms", unverified)

    def test_cli_fact_diff_strict_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            orig_p = os.path.join(tmp, "orig.md")
            new_p = os.path.join(tmp, "new.md")
            base = "Experience\nEducation\nSkills\n" + ("word " * 130)
            with open(orig_p, "w") as f:
                f.write(base + "\nCut p95 latency to 95ms.\n")
            with open(new_p, "w") as f:
                f.write(base + "\nCut p95 latency to 95ms and grew DAU by 38%.\n")
            rc_warn = main([new_p, "--fact-diff", orig_p])
            rc_strict = main([new_p, "--fact-diff", orig_p, "--strict-facts"])
            self.assertEqual(rc_warn, 0)
            self.assertEqual(rc_strict, 1)

    def test_word_joiner_nbsp_mixed_fullwidth_and_stray_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "artifacts.txt")
            text = (
                "Experience\nEducation\nSkills\n"
                "Py\u2060thon\u00a03\u202f12\n"
                "Skills\uff1a Python\uff0c Go\n"
                "* Built *distributed* services\n"
                + ("word " * 120)
            )
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
            res = audit_file(p)
            codes = {i["code"] for i in res["issues"]}
            self.assertIn("INVISIBLE_UNICODE_CHARS", codes)
            self.assertIn("NON_BREAKING_SPACES", codes)
            self.assertIn("MIXED_FULLWIDTH_PUNCTUATION", codes)
            self.assertIn("STRAY_MARKDOWN_MARKERS", codes)

    def test_pure_cjk_lines_do_not_trigger_mixed_fullwidth(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "cjk.txt")
            text = (
                "工作经历\n教育背景\n专业技能\n"
                "负责后端系统设计与性能优化，提升系统稳定性。\n"
                + ("word " * 120)
            )
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
            res = audit_file(p)
            codes = {i["code"] for i in res["issues"]}
            self.assertNotIn("MIXED_FULLWIDTH_PUNCTUATION", codes)


if __name__ == "__main__":
    unittest.main()
