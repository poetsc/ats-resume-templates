# ATS Template Parsing Benchmark: Why 14 / 20 Popular Free Word Templates Break

[English](BENCHMARK.md) · [Back to README](README.md) · [简体中文 README](README.zh-CN.md)

![What a Human Sees vs What ATS Extracts](assets/ats-xray-comparison.png)

## TL;DR

We inspected the underlying OOXML (`word/document.xml`, `word/header*.xml`, `word/footer*.xml`) and exported PDF text layers (`pdftotext`) of **20 widely downloaded free Word (`.docx`) resume templates** across popular template portals, and ran the exact same structural audit (`scripts/ats_check.py`) against all **19 templates in this repository**.

- **Popular free templates audited**: **14 / 20 (70%)** contained at least one high-severity ATS parsing trap (floating text boxes, multi-column layout tables, header/footer contact traps, or icon-font/graphic skill bars).
- **This repository (`templates/docx/*.docx`)**: **19 / 19 (100%) PASS** — zero floating text boxes, zero nested layout tables, zero header/footer contact traps, linear top-to-bottom text stream.

---

## Breakdown of Real-World Failure Modes

All 20 structured failure & rewrite records are open-sourced under MIT in [`dataset/ats_parsing_pitfalls.jsonl`](dataset/ats_parsing_pitfalls.jsonl) (also mirrored on [Hugging Face](https://huggingface.co/datasets/prismresume/ats-resume-templates-benchmark), [Kaggle](https://www.kaggle.com/datasets/prismresume/ats-resume-templates-and-parsing-benchmark), and [Zenodo DOI](https://doi.org/10.5281/zenodo.25314655)).

| Failure Mode | XML / PDF Signature | What Breaks in Real ATS Parsers | Fix Used in This Repo |
|---|---|---|---|
| **Floating Text Boxes** (`p01`) | `w:txbxContent` / `v:textbox` | Legacy parsers skip the block completely or extract text twice via `mc:Fallback` | Plain top-level `w:p` paragraphs only |
| **Two-Column Sidebars** (`p02`) | Multi-column `w:tbl` / sidebars | `pdftotext` interleaves left-column skills into the middle of right-column experience bullets | Strict single-column linear flow |
| **Header/Footer Contact Info** (`p03`) | Email/phone inside `word/header1.xml` | Parsers reading only `word/document.xml` miss candidate name, email, and phone | Contact block in main document body |
| **Nested Layout Tables** (`p06`) | `w:tbl` inside `w:tc` | Cell traversal scrambles dates, company names, and titles | Zero nested tables; right-aligned tab stops for dates |
| **Graphic Skill Bars & Icon Glyphs** (`p05`) | Shapes / Private Use Area Unicode (`U+E000–U+F8FF`) | Dropped silently or rendered as garbage boxes (``) in plain text | Grouped plain-text skills (`Backend: Go, PostgreSQL, Redis`) |
| **Rasterized / Image-Only PDF** (`p04`) | `pdftotext` outputs 0 characters | ATS ingests an empty document | Real selectable vector text layer |

---

## Reproduce This Audit Locally in 1 Second

No pip dependencies required — Python 3 standard library only:

```bash
# 1. Verify all 19 templates in this repo pass with 0 structural errors
python3 scripts/ats_check.py templates/docx/*.docx

# 2. Audit your own .docx or .pdf resume (add --json for CI pipelines)
python3 scripts/ats_check.py /path/to/your-resume.docx
python3 scripts/ats_check.py /path/to/your-resume.pdf --json

# 3. Inspect raw linear reading order of an exported PDF
pdftotext /path/to/your-resume.pdf - | head -n 40
```

### Prefer a Browser Check or Instant Rebuild?

- **Free No-Login Browser ATS Checker**: [prismresume.com/go/gh?to=/check](https://prismresume.com/go/gh?to=/check) (English) · [prismresume.cn/go/gh-cn?to=/check](https://prismresume.cn/go/gh-cn?to=/check) (中文)
- **Rebuild Broken Plain Text / AI Drafts into Clean Single-Column A4/Letter**: [prismresume.com/go/gh?to=/paste](https://prismresume.com/go/gh?to=/paste) (English) · [prismresume.cn/go/gh-cn?to=/paste](https://prismresume.cn/go/gh-cn?to=/paste) (中文)
