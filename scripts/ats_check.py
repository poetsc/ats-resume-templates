#!/usr/bin/env python3
"""
ats_check.py — Zero-dependency local ATS formatting & parsing linter for .docx and .pdf resumes.

Part of poetsc/ats-resume-templates (MIT License).
Web companion (no sign-up): https://prismresume.com/check

Checks for real ATS parsing traps that drop text or scramble reading order in
Workday, Greenhouse, Lever, Taleo, iCIMS, Beisen, and Moka:
  - Word textboxes (w:txbxContent / v:textbox)
  - Multi-column layout tables & nested tables
  - Contact info hidden in headers / footers
  - Floating anchored drawings / shapes (wp:anchor)
  - Missing standard section headings & word-count / page-length risk
  - PDF text-layer extractability & ligature/garbled-character checks (via pdftotext)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from dataclasses import asdict, dataclass
from typing import List
import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "v": "urn:schemas-microsoft-com:vml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

STANDARD_SECTIONS = {
    "experience": r"\b(experience|work experience|professional experience|employment|internship|工作经历|实习经历)\b",
    "education": r"\b(education|academic background|教育背景|教育经历)\b",
    "skills": r"\b(skills|technical skills|core competencies|tools|technologies|capabilities|core strengths|stack|专业技能|技能)\b",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")


@dataclass
class Issue:
    severity: str  # "error" | "warn" | "info"
    code: str
    message: str
    fix: str


def extract_docx_text(root: ET.Element) -> str:
    paragraphs: List[str] = []
    for p in root.findall(".//w:p", NS):
        runs = [t.text for t in p.findall(".//w:t", NS) if t.text]
        if runs:
            paragraphs.append("".join(runs))
    return "\n".join(paragraphs)


def audit_docx(path: str) -> dict:
    issues: List[Issue] = []
    stats = {
        "file": path,
        "format": "docx",
        "words": 0,
        "tables": 0,
        "multi_col_tables": 0,
        "nested_tables": 0,
        "textboxes": 0,
        "floating_objects": 0,
        "header_contact_hits": 0,
    }

    if not zipfile.is_zipfile(path):
        issues.append(
            Issue(
                severity="error",
                code="INVALID_DOCX",
                message="File is not a valid OOXML .docx archive.",
                fix="Re-save as standard Word Document (.docx) in Word, Google Docs, or LibreOffice.",
            )
        )
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False}

    with zipfile.ZipFile(path, "r") as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            issues.append(
                Issue(
                    severity="error",
                    code="MISSING_DOCUMENT_XML",
                    message="word/document.xml not found in archive.",
                    fix="Re-export using a standard .docx writer.",
                )
            )
            return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False}

        doc_root = ET.fromstring(zf.read("word/document.xml"))
        body_text = extract_docx_text(doc_root)
        words = len(re.findall(r"\S+", body_text))
        stats["words"] = words

        # 1. Textboxes (frequently dropped or reordered by legacy ATS)
        txbx = len(doc_root.findall(".//w:txbxContent", NS)) + len(doc_root.findall(".//v:textbox", NS))
        stats["textboxes"] = txbx
        if txbx > 0:
            issues.append(
                Issue(
                    severity="error",
                    code="DOCX_TEXTBOX",
                    message=f"Found {txbx} Word text box element(s).",
                    fix="Move text out of floating text boxes into normal linear paragraphs.",
                )
            )

        # 2. Tables & multi-column / nested tables
        all_tables = doc_root.findall(".//w:tbl", NS)
        stats["tables"] = len(all_tables)
        multi_col = 0
        nested = 0
        for tbl in all_tables:
            cols = tbl.findall("./w:tblGrid/w:gridCol", NS)
            if len(cols) >= 2:
                # Allow compact 2-column header/title-date rows with <= 2 rows, flag layout tables
                rows = tbl.findall("./w:tr", NS)
                if len(rows) > 2 or len(cols) > 2:
                    multi_col += 1
            if tbl.findall(".//w:tbl", NS):
                nested += 1
        stats["multi_col_tables"] = multi_col
        stats["nested_tables"] = nested
        if multi_col > 0:
            issues.append(
                Issue(
                    severity="warn",
                    code="DOCX_LAYOUT_TABLE",
                    message=f"Found {multi_col} multi-column layout table(s).",
                    fix="Use single-column paragraphs with right-aligned tab stops for dates instead of layout tables.",
                )
            )
        if nested > 0:
            issues.append(
                Issue(
                    severity="error",
                    code="DOCX_NESTED_TABLE",
                    message=f"Found {nested} nested table(s), which commonly scramble ATS reading order.",
                    fix="Flatten nested tables into standard single-column sections.",
                )
            )

        # 3. Floating anchored drawings / images
        anchors = len(doc_root.findall(".//wp:anchor", NS))
        stats["floating_objects"] = anchors
        if anchors > 0:
            issues.append(
                Issue(
                    severity="warn",
                    code="DOCX_FLOATING_OBJECT",
                    message=f"Found {anchors} floating image/shape anchor(s).",
                    fix="Remove decorative shapes, skill bars, or floating graphics.",
                )
            )

        # 4. Contact info trapped in headers/footers
        hf_hits = 0
        for name in sorted(names):
            if re.match(r"^word/(header|footer)\d*\.xml$", name):
                hf_root = ET.fromstring(zf.read(name))
                hf_text = extract_docx_text(hf_root).strip()
                if hf_text and (EMAIL_RE.search(hf_text) or PHONE_RE.search(hf_text)):
                    hf_hits += 1
        stats["header_contact_hits"] = hf_hits
        if hf_hits > 0:
            issues.append(
                Issue(
                    severity="error",
                    code="CONTACT_IN_HEADER_FOOTER",
                    message=f"Contact info detected inside {hf_hits} header/footer XML part(s).",
                    fix="Place your name, email, phone, and LinkedIn/GitHub in the top body paragraphs.",
                )
            )

        # 5. Standard headings check
        lower_text = body_text.lower()
        for sec, pattern in STANDARD_SECTIONS.items():
            if not re.search(pattern, lower_text, re.IGNORECASE):
                issues.append(
                    Issue(
                        severity="warn",
                        code=f"MISSING_SECTION_{sec.upper()}",
                        message=f"Could not detect a standard '{sec}' section heading.",
                        fix=f"Use a conventional heading like '{sec.title()}' so parsers classify entries cleanly.",
                    )
                )

        # 6. Word count sanity check
        if words < 120:
            issues.append(
                Issue(
                    severity="warn",
                    code="LOW_WORD_COUNT",
                    message=f"Only {words} words extracted from body XML.",
                    fix="Verify your main resume text is not stored inside images or text boxes.",
                )
            )
        elif words > 950:
            issues.append(
                Issue(
                    severity="info",
                    code="LONG_RESUME",
                    message=f"Extracted {words} words (typical 1-page resume is 350-650 words).",
                    fix="For non-academic roles, trim older or repetitive bullets to keep scanning crisp.",
                )
            )

    passed = not any(i.severity == "error" for i in issues)
    return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": passed}


def audit_pdf(path: str) -> dict:
    issues: List[Issue] = []
    stats = {"file": path, "format": "pdf", "words": 0, "replacement_chars": 0}

    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        issues.append(
            Issue(
                severity="warn",
                code="PDFTOTEXT_NOT_INSTALLED",
                message="pdftotext (poppler) is not installed on PATH; skipping PDF text-layer extraction.",
                fix="Install poppler (brew install poppler / apt install poppler-utils) or test at https://prismresume.com/resume-to-plain-text",
            )
        )
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": True}

    proc = subprocess.run([pdftotext, path, "-"], capture_output=True, text=True)
    if proc.returncode != 0:
        issues.append(
            Issue(
                severity="error",
                code="PDF_EXTRACT_FAILED",
                message=f"pdftotext failed: {proc.stderr.strip()}",
                fix="Re-export the PDF without password protection or broken xref tables.",
            )
        )
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False}

    text = proc.stdout or ""
    words = len(re.findall(r"\S+", text))
    repl = text.count("\ufffd")
    stats["words"] = words
    stats["replacement_chars"] = repl

    if words < 50:
        issues.append(
            Issue(
                severity="error",
                code="IMAGE_ONLY_OR_EMPTY_PDF",
                message=f"Extracted only {words} words — PDF may be scanned/flattened as an image.",
                fix="Export as a real text-layer PDF from Word, Google Docs, LaTeX, or a structured HTML-to-PDF editor.",
            )
        )
    if repl > 0:
        issues.append(
            Issue(
                severity="error",
                code="BROKEN_FONT_ENCODING",
                message=f"Found {repl} Unicode replacement character(s) (U+FFFD) in extracted text.",
                fix="Switch to standard system/embedded fonts (Calibri, Arial, Inter, Noto Sans) without broken font subsetting.",
            )
        )

    lower_text = text.lower()
    for sec, pattern in STANDARD_SECTIONS.items():
        if not re.search(pattern, lower_text, re.IGNORECASE):
            issues.append(
                Issue(
                    severity="warn",
                    code=f"MISSING_SECTION_{sec.upper()}",
                    message=f"Could not detect a standard '{sec}' section heading in extracted PDF text.",
                    fix=f"Ensure '{sec.title()}' is plain text (not an SVG/image graphic).",
                )
            )

    passed = not any(i.severity == "error" for i in issues)
    return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": passed}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Local zero-dependency ATS formatting linter for .docx and .pdf resumes."
    )
    parser.add_argument("files", nargs="+", help="One or more .docx or .pdf resume files to audit.")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    args = parser.parse_args()

    results = []
    any_failed = False

    for path in args.files:
        if not os.path.isfile(path):
            results.append(
                {
                    "stats": {"file": path},
                    "issues": [
                        {
                            "severity": "error",
                            "code": "FILE_NOT_FOUND",
                            "message": f"File not found: {path}",
                            "fix": "Check the path and try again.",
                        }
                    ],
                    "passed": False,
                }
            )
            any_failed = True
            continue

        ext = os.path.splitext(path)[1].lower()
        if ext == ".docx":
            res = audit_docx(path)
        elif ext == ".pdf":
            res = audit_pdf(path)
        else:
            res = {
                "stats": {"file": path, "format": ext.lstrip(".") or "unknown"},
                "issues": [
                    {
                        "severity": "error",
                        "code": "UNSUPPORTED_FORMAT",
                        "message": f"Unsupported file extension: {ext}",
                        "fix": "Pass a .docx or .pdf resume file.",
                    }
                ],
                "passed": False,
            }
        if not res["passed"]:
            any_failed = True
        results.append(res)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for res in results:
            st = res["stats"]
            status = "PASS" if res["passed"] else "FAIL"
            print(f"[{status}] {st.get('file')} ({st.get('format', '?')}, {st.get('words', 0)} words)")
            for iss in res["issues"]:
                print(f"  - [{iss['severity'].upper()}] {iss['code']}: {iss['message']}")
                print(f"    Fix: {iss['fix']}")
        if not any_failed:
            print(f"\nAll {len(results)} file(s) passed ATS structural checks.")

    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
