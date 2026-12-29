#!/usr/bin/env python3
"""
ats_resume_check.cli — Zero-dependency local ATS formatting linter & lightweight numeric Fact-Diff.

Part of poetsc/ats-resume-templates (MIT License).
Web companions (no sign-up):
  - EN: https://prismresume.com/go/gh?to=/check
  - CN: https://prismresume.cn/go/gh-cn?to=/check

Checks for real ATS parsing traps & AI-edit hazards:
  - Word textboxes (w:txbxContent / v:textbox)
  - Multi-column layout tables & nested tables
  - Contact info trapped in headers / footers
  - Floating anchored drawings / shapes (wp:anchor)
  - Invisible Unicode artifacts (zero-width spaces, BOM, NBSP) & stray Markdown ** markers
  - Missing standard section headings & word-count sanity
  - PDF text-layer extractability & broken font encoding (via pdftotext)
  - Lightweight numeric Fact-Diff (--fact-diff <original>): flags metrics added in an AI rewrite
    that never appeared in the candidate's original resume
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
from typing import Iterable, List, Set, Tuple
import xml.etree.ElementTree as ET

from . import __version__


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "v": "urn:schemas-microsoft-com:vml",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

STANDARD_SECTIONS = {
    "experience": r"(?:^|\b|\s)(experience|work experience|professional experience|employment|internship|工作经历|实习经历|项目经历)(?:\b|\s|$)",
    "education": r"(?:^|\b|\s)(education|academic background|教育背景|教育经历)(?:\b|\s|$)",
    "skills": r"(?:^|\b|\s)(skills|technical skills|core competencies|tools|technologies|capabilities|core strengths|stack|专业技能|技能|技能特长)(?:\b|\s|$)",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")
ZERO_WIDTH_RE = re.compile(r"[\u200B-\u200D\u2060\uFEFF]")
NBSP_RE = re.compile(r"[\u00A0\u2007\u202F]")
FULLWIDTH_PUNCT_RE = re.compile(r"[\u3001-\u3002\u3008-\u3011\uFF01-\uFF0F\uFF1A-\uFF20\uFF3B-\uFF40\uFF5B-\uFF65]")
ASCII_ALNUM_RE = re.compile(r"[A-Za-z0-9]")
STRAY_MD_ITALIC_RE = re.compile(r"(?<!\*)\*(?!\s)[^*\n]{1,80}(?<!\s)\*(?!\*)")
STRAY_MD_BULLET_RE = re.compile(r"(?m)^[ \t]*\*[ \t]+\S")
STRAY_MD_BOLD_RE = re.compile(r"\*\*[^*\n]{2,60}\*\*")

# Lightweight numeric+unit matcher for Open-Core Fact-Diff (intentionally numeric-only)
METRIC_RE = re.compile(
    r"(?:[$¥€£]\s*\d+(?:[.,]\d+)?(?:\s*[kKmMbB万亿])?)"
    r"|(?:\b\d+(?:[.,]\d+)?\s*(?:%|x|ms|s|sec|min|hr|hrs|k|m|b|qps|rps|dau|mau|tps|gb|tb|p95|p99)\b)"
    r"|(?:\d+(?:\.\d+)?\s*(?:%|倍|万|亿|毫秒|秒|小时|人天|人月))",
    re.IGNORECASE,
)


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


def extract_plain_text(path: str) -> Tuple[str, str]:
    """Return (text, format) for .docx, .pdf, .md, or .txt."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        with zipfile.ZipFile(path, "r") as zf:
            doc_root = ET.fromstring(zf.read("word/document.xml"))
            return extract_docx_text(doc_root), "docx"
    if ext == ".pdf":
        pdftotext = shutil.which("pdftotext")
        if not pdftotext:
            return "", "pdf"
        proc = subprocess.run([pdftotext, path, "-"], capture_output=True, text=True)
        return (proc.stdout or "", "pdf") if proc.returncode == 0 else ("", "pdf")
    if ext in (".md", ".markdown", ".txt"):
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(), ext.lstrip(".")
    raise ValueError(f"Unsupported format: {ext}")


def _normalize_metric(token: str) -> str:
    return re.sub(r"[\s,]+", "", token.strip().lower())


def diff_numeric_facts(original_text: str, rewritten_text: str) -> List[str]:
    """Return numeric+unit tokens present in rewritten_text that never appeared in original_text."""
    orig_tokens: Set[str] = {_normalize_metric(m.group(0)) for m in METRIC_RE.finditer(original_text)}
    unverified: List[str] = []
    seen: Set[str] = set()
    for m in METRIC_RE.finditer(rewritten_text):
        raw = m.group(0).strip()
        norm = _normalize_metric(raw)
        if norm not in orig_tokens and norm not in seen:
            seen.add(norm)
            unverified.append(raw)
    return unverified


def _check_text_artifacts(text: str, fmt: str, issues: List[Issue]) -> None:
    zw_hits = len(ZERO_WIDTH_RE.findall(text))
    if zw_hits > 0:
        issues.append(
            Issue(
                severity="warn",
                code="INVISIBLE_UNICODE_CHARS",
                message=f"Found {zw_hits} invisible Unicode character(s) (zero-width space / word joiner / BOM).",
                fix="Paste through plain text or strip zero-width characters so keywords are not split silently.",
            )
        )
    nbsp_hits = len(NBSP_RE.findall(text))
    if nbsp_hits > 0:
        issues.append(
            Issue(
                severity="warn",
                code="NON_BREAKING_SPACES",
                message=f"Found {nbsp_hits} non-breaking space character(s) (U+00A0 / U+2007 / U+202F).",
                fix="Replace non-breaking spaces with regular ASCII spaces so ATS tokenizers do not glue words together.",
            )
        )
    fw_hits = 0
    for line in text.splitlines():
        if ASCII_ALNUM_RE.search(line):
            fw_hits += len(FULLWIDTH_PUNCT_RE.findall(line))
    if fw_hits > 0:
        issues.append(
            Issue(
                severity="warn",
                code="MIXED_FULLWIDTH_PUNCTUATION",
                message=f"Found {fw_hits} full-width punctuation character(s) mixed with Latin letters or digits.",
                fix="Replace full-width punctuation on English/numeric lines with standard ASCII punctuation.",
            )
        )
    if fmt in ("docx", "pdf", "txt"):
        bold_hits = len(STRAY_MD_BOLD_RE.findall(text))
        stripped_bold = STRAY_MD_BOLD_RE.sub("", text)
        italic_hits = len(STRAY_MD_ITALIC_RE.findall(stripped_bold))
        bullet_hits = len(STRAY_MD_BULLET_RE.findall(text))
        md_hits = bold_hits + italic_hits + bullet_hits
        if md_hits > 0:
            issues.append(
                Issue(
                    severity="warn",
                    code="STRAY_MARKDOWN_MARKERS",
                    message=f"Found {md_hits} raw Markdown marker(s) (**bold**, *italic*, or '* ' bullets) inside exported {fmt.upper()} text.",
                    fix="Clean raw Markdown formatting before pasting into Word or exporting PDF.",
                )
            )

def _check_headings_and_length(text: str, issues: List[Issue]) -> int:
    words = len(re.findall(r"\S+", text))
    lower_text = text.lower()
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
    if words < 120:
        issues.append(
            Issue(
                severity="warn",
                code="LOW_WORD_COUNT",
                message=f"Only {words} words extracted.",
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
    return words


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
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False, "_text": ""}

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
            return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False, "_text": ""}

        doc_root = ET.fromstring(zf.read("word/document.xml"))
        body_text = extract_docx_text(doc_root)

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

        all_tables = doc_root.findall(".//w:tbl", NS)
        stats["tables"] = len(all_tables)
        multi_col = 0
        nested = 0
        for tbl in all_tables:
            cols = tbl.findall("./w:tblGrid/w:gridCol", NS)
            if len(cols) >= 2:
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

        _check_text_artifacts(body_text, "docx", issues)
        stats["words"] = _check_headings_and_length(body_text, issues)

    passed = not any(i.severity == "error" for i in issues)
    return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": passed, "_text": body_text}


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
                fix="Install poppler (brew install poppler / apt install poppler-utils) or test at https://prismresume.com/go/gh?to=/resume-to-plain-text",
            )
        )
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": True, "_text": ""}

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
        return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": False, "_text": ""}

    text = proc.stdout or ""
    repl = text.count("\ufffd")
    stats["replacement_chars"] = repl

    words = len(re.findall(r"\S+", text))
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

    _check_text_artifacts(text, "pdf", issues)
    stats["words"] = _check_headings_and_length(text, issues)

    passed = not any(i.severity == "error" for i in issues)
    return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": passed, "_text": text}


def audit_text_file(path: str, fmt: str) -> dict:
    issues: List[Issue] = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    _check_text_artifacts(text, fmt, issues)
    words = _check_headings_and_length(text, issues)
    stats = {"file": path, "format": fmt, "words": words}
    passed = not any(i.severity == "error" for i in issues)
    return {"stats": stats, "issues": [asdict(i) for i in issues], "passed": passed, "_text": text}


def expand_targets(raw_targets: Iterable[str]) -> List[str]:
    files: List[str] = []
    for target in raw_targets:
        if os.path.isdir(target):
            for entry in sorted(os.listdir(target)):
                full = os.path.join(target, entry)
                if os.path.isfile(full) and os.path.splitext(entry)[1].lower() in (".docx", ".pdf", ".md", ".txt"):
                    files.append(full)
        else:
            files.append(target)
    return files


def audit_file(path: str, original_text: str | None = None, strict_facts: bool = False) -> dict:
    if not os.path.isfile(path):
        return {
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

    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        res = audit_docx(path)
    elif ext == ".pdf":
        res = audit_pdf(path)
    elif ext in (".md", ".markdown", ".txt"):
        res = audit_text_file(path, ext.lstrip("."))
    else:
        return {
            "stats": {"file": path, "format": ext.lstrip(".") or "unknown"},
            "issues": [
                {
                    "severity": "error",
                    "code": "UNSUPPORTED_FORMAT",
                    "message": f"Unsupported file extension: {ext}",
                    "fix": "Pass a .docx, .pdf, .md, or .txt resume file (or directory).",
                }
            ],
            "passed": False,
        }

    extracted = res.pop("_text", "")
    if original_text is not None and extracted:
        unverified = diff_numeric_facts(original_text, extracted)
        res["stats"]["unverified_metrics"] = unverified
        if unverified:
            sev = "error" if strict_facts else "warn"
            res["issues"].append(
                asdict(
                    Issue(
                        severity=sev,
                        code="UNVERIFIED_AI_METRIC",
                        message=f"Found {len(unverified)} numeric claim(s) not present in original resume: {', '.join(unverified)}",
                        fix="Verify every newly added number against real work/project telemetry, or replace with [Suggested: add real metric].",
                    )
                )
            )
            if strict_facts:
                res["passed"] = False

    return res


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ats-resume-check",
        description="Zero-dependency local ATS formatting linter & lightweight numeric Fact-Diff for resumes.",
    )
    parser.add_argument("files", nargs="+", help="One or more .docx, .pdf, .md, .txt resume files or directories.")
    parser.add_argument(
        "--fact-diff",
        metavar="ORIGINAL_FILE",
        help="Compare numeric metrics against ORIGINAL_FILE to flag numbers hallucinated during AI rewrites.",
    )
    parser.add_argument(
        "--strict-facts",
        action="store_true",
        help="Treat unverified numeric metrics in --fact-diff mode as errors (exit code 1).",
    )
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    original_text: str | None = None
    if args.fact_diff:
        if not os.path.isfile(args.fact_diff):
            print(f"[FAIL] --fact-diff original file not found: {args.fact_diff}", file=sys.stderr)
            return 1
        original_text, _ = extract_plain_text(args.fact_diff)

    targets = expand_targets(args.files)
    results = []
    any_failed = False
    any_issues = False

    for path in targets:
        res = audit_file(path, original_text=original_text, strict_facts=args.strict_facts)
        if not res["passed"]:
            any_failed = True
        if res["issues"]:
            any_issues = True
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
        if any_issues:
            print(
                "\nTip: Need 1-click single-column A4/Letter formatting or full Fact-Guard review? "
                "https://prismresume.com/go/gh?to=/paste (EN) | https://prismresume.cn/go/gh-cn?to=/paste (CN)"
            )

    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
