# Free ATS-Friendly Resume Templates (DOCX, Markdown & Plain Text)

[![DOI](https://zenodo.org/badge/github/1479071777.svg)](https://doi.org/10.5281/zenodo.25314655)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![ATS Linter](https://img.shields.io/badge/ATS_Linter-19%2F19_PASS-1F5A46)](BENCHMARK.md)

**English** | [简体中文](README.zh-CN.md)

A clean, open-source collection of **20 single-column, ATS-safe resume templates**, a **zero-dependency Python ATS linter**, and a **reproducible XML parsing benchmark** — **no sign-up, no email wall, no watermark, MIT licensed**.

> **Live Browser Tools & Open Datasets (Free, No Sign-Up)**:
> - [Interactive ATS Bullet Linter & 19 One-Click `.docx` Downloads (GitHub Pages) →](https://poetsc.github.io/ats-resume-templates/)
> - [Hugging Face Space: Live ATS Resume Linter Demo →](https://huggingface.co/spaces/prismresume/ats-resume-linter)
> - [Open MIT Datasets: Hugging Face](https://huggingface.co/datasets/prismresume/ats-resume-templates-benchmark) · [Kaggle](https://www.kaggle.com/datasets/prismresume/ats-resume-templates-and-parsing-benchmark) · [Zenodo CERN Archive (DOI)](https://doi.org/10.5281/zenodo.25314655)

![6 Single-Column ATS Resume Templates rendered from .docx](assets/templates-preview-grid.png)

Every template in this repository is a complete, realistic filled-in example (never a blank frame or lorem ipsum) built around linear top-to-bottom reading order so standard applicant tracking systems (Workday, Greenhouse, Lever, Taleo, iCIMS) and human recruiters read your text cleanly.

---

## Why This Repo Exists: 14 / 20 Popular Free Templates Fail ATS Parsing

We unpacked the OOXML (`word/document.xml`, `word/header*.xml`) and `pdftotext` output of 20 widely downloaded free Word resume templates: **70% broke ATS text extraction** due to floating text boxes (`w:txbxContent`), two-column sidebar tables, or header-trapped contact info.

![What a Human Sees vs What ATS Extracts](assets/ats-xray-comparison.png)

👉 Read the full reproducible teardown & dataset in **[`BENCHMARK.md`](BENCHMARK.md)** (and [`dataset/ats_parsing_pitfalls.jsonl`](dataset/ats_parsing_pitfalls.jsonl)).

---

## Local CLI ATS Linter & Numeric Fact-Diff (`ats-resume-check`)

Audit any `.docx`, `.pdf`, `.md`, or `.txt` resume locally in 1 second with **Python 3 standard library only** (zero runtime dependencies, 100% offline):

![CLI ATS Linter & Fact-Diff Demo](assets/cli-demo.png)

```bash
# Run directly with uvx (no clone required)
uvx --from git+https://github.com/poetsc/ats-resume-templates ats-resume-check my-resume.docx

# Or run directly from a clone with Python 3 stdlib
python3 scripts/ats_check.py templates/docx

# Flag numeric metrics hallucinated during an AI rewrite (lightweight numeric Fact-Diff)
python3 scripts/ats_check.py rewritten-resume.md --fact-diff original-resume.md --strict-facts

# Machine-readable JSON report for CI pipelines
python3 scripts/ats_check.py my-resume.pdf --json
```

Detects real ATS & AI-editing traps: Word floating text boxes (`w:txbxContent` / `v:textbox`), multi-column layout tables & nested tables, contact info trapped in headers/footers, invisible Unicode zero-width characters (`U+200B`/`U+FEFF`), stray Markdown `**` markers, image-only or broken-encoding PDFs, and newly invented numeric claims in AI rewrites.

### Use as a Claude Code / Cursor / Codex Agent Skill

Give your coding agent strict local ATS linting + anti-hallucination Fact-Diff guardrails whenever it helps edit your resume:

```bash
git clone https://github.com/poetsc/ats-resume-templates.git /tmp/ats-resume-templates
cp -r /tmp/ats-resume-templates/skills/ats-resume-audit ~/.claude/skills/ats-resume-audit
```

See [`skills/ats-resume-audit/SKILL.md`](skills/ats-resume-audit/SKILL.md) for the full 4-step workflow.

### Use as a GitHub Action (CI for Version-Controlled Resumes)

```yaml
- uses: poetsc/ats-resume-templates@v2
  with:
    files: "resume.docx resume.pdf"
```

---

## Download Templates Directly

### 1. Editable Word Templates (`.docx`)

Click any file below and hit **Download raw file**, or open it in Microsoft Word, Google Docs, LibreOffice, or Apple Pages:

| Track | File | Best For |
|---|---|---|
| **ATS Classic** | [`templates/docx/ATS-Resume-Template-Classic.docx`](templates/docx/ATS-Resume-Template-Classic.docx) | Operations, business, general corporate roles |
| **Software Engineer (New Grad)** | [`templates/docx/Software-Engineer-Resume-Template-New-Grad.docx`](templates/docx/Software-Engineer-Resume-Template-New-Grad.docx) | CS students & new grads (Education + Internship + Projects) |
| **Software Engineer (Backend)** | [`templates/docx/Software-Engineer-Resume-Template-Backend.docx`](templates/docx/Software-Engineer-Resume-Template-Backend.docx) | Experienced backend / distributed systems engineers |
| **Internship (No Experience)** | [`templates/docx/Internship-Resume-Template-No-Experience.docx`](templates/docx/Internship-Resume-Template-No-Experience.docx) | Undergrads using coursework, projects & campus orgs |
| **Academic CV (PhD Application)** | [`templates/docx/Academic-CV-Template-PhD-Application.docx`](templates/docx/Academic-CV-Template-PhD-Application.docx) | Graduate school, PhD & research positions |
| **Graduate Interview (Chinese)** | [`templates/docx/Academic-CV-Template-Graduate-Interview-ZH.docx`](templates/docx/Academic-CV-Template-Graduate-Interview-ZH.docx) | One-page A4 CV for postgraduate interviews and research summer camps |
| **Academic CV (Postdoc / Faculty)** | [`templates/docx/Academic-CV-Template-Postdoc.docx`](templates/docx/Academic-CV-Template-Postdoc.docx) | Postdoctoral fellowships, grants, publications & teaching |
| **Canadian Format Resume** | [`templates/docx/Canadian-Resume-Template-Classic.docx`](templates/docx/Canadian-Resume-Template-Classic.docx) | Toronto / Vancouver / Montréal / Ottawa norms (no photo, no SIN) |
| **Registered Nurse (RN)** | [`templates/docx/Nursing-Resume-Template-Registered-Nurse.docx`](templates/docx/Nursing-Resume-Template-Registered-Nurse.docx) | Med-Surg / Telemetry RNs (licensure, ratios, EHRs up top) |
| **IT Project Manager (PMP)** | [`templates/docx/Project-Manager-Resume-Template-IT-Tech.docx`](templates/docx/Project-Manager-Resume-Template-IT-Tech.docx) | Cloud/ERP migrations, budgets, RAID & delivery outcomes |
| **Data Analyst (Entry-Level)** | [`templates/docx/Data-Analyst-Resume-Template-Entry-Level.docx`](templates/docx/Data-Analyst-Resume-Template-Entry-Level.docx) | SQL, Python/pandas, Tableau & analytics portfolio projects |
| **Career Change (Hybrid)** | [`templates/docx/Career-Change-Resume-Template-Hybrid.docx`](templates/docx/Career-Change-Resume-Template-Hybrid.docx) | Transferable capabilities + clean chronological work history |
| **Australian Resume (A4)** | [`templates/docx/Australian-Resume-Template-Classic.docx`](templates/docx/Australian-Resume-Template-Classic.docx) | Melbourne / Sydney / Brisbane norms (A4, Australian English, no photo/DOB) |
| **Finance (FP&A Analyst)** | [`templates/docx/Finance-Resume-Template-Financial-Analyst.docx`](templates/docx/Finance-Resume-Template-Financial-Analyst.docx) | Corporate FP&A, 3-statement modeling, P&L & EBITDA variance |
| **Marketing (Digital Growth)** | [`templates/docx/Marketing-Resume-Template-Digital-Growth.docx`](templates/docx/Marketing-Resume-Template-Digital-Growth.docx) | Paid acquisition, CAC/ROAS, landing-page A/B testing & lifecycle |
| **Teacher (Elementary K–6)** | [`templates/docx/Teacher-Resume-Template-Elementary.docx`](templates/docx/Teacher-Resume-Template-Elementary.docx) | State licensure, literacy benchmarks, IEP/504 & PBIS outcomes |
| **Sales (SaaS Account Executive)** | [`templates/docx/Sales-Resume-Template-Account-Executive.docx`](templates/docx/Sales-Resume-Template-Account-Executive.docx) | B2B SaaS quota attainment, ARR closed, pipeline & MEDDPICC |
| **Customer Success Manager (SaaS)** | [`templates/docx/Customer-Service-Resume-Template-Customer-Success.docx`](templates/docx/Customer-Service-Resume-Template-Customer-Success.docx) | Managed ARR book, NRR/GRR retention, onboarding & Gainsight |
| **UX / Product Designer** | [`templates/docx/UX-Designer-Resume-Template-Product-Designer.docx`](templates/docx/UX-Designer-Resume-Template-Product-Designer.docx) | ATS-safe single-column UX resume with portfolio link, Figma & metrics |
| **Mechanical Engineer (EIT)** | [`templates/docx/Engineering-Resume-Template-Mechanical.docx`](templates/docx/Engineering-Resume-Template-Mechanical.docx) | SolidWorks CAD, ASME Y14.5 GD&T, ANSYS FEA, DFM & BOM savings |

Want all **90+ editable English `.docx` tracks** (Full-Stack, UK CV, Travel ICU Nurse, Agile PM, Senior BI, SDR/BDR, Electrical/Civil PE, Cover Letters, References)?
- **All Free Word `.docx` Packs (No Sign-Up)**: [prismresume.com/templates/free-download](https://prismresume.com/go/gh?to=/templates/free-download)
- **Software Engineer `.docx` Pack**: [prismresume.com/templates/free-download/software-engineer-resume](https://prismresume.com/go/gh?to=/templates/free-download/software-engineer-resume)
- **ATS Single-Column `.docx` Pack**: [prismresume.com/templates/free-download/ats-resume-template](https://prismresume.com/go/gh?to=/templates/free-download/ats-resume-template)
- **Academic CV `.docx` Pack**: [prismresume.com/templates/free-download/academic-cv](https://prismresume.com/go/gh?to=/templates/free-download/academic-cv)

### 2. Version-Controlled Markdown Templates (`.md`)

Ideal for developers who keep their resume in Git:
- [`templates/markdown/software-engineer.md`](templates/markdown/software-engineer.md)
- [`templates/markdown/ats-classic.md`](templates/markdown/ats-classic.md)
- [`templates/markdown/new-grad-internship.md`](templates/markdown/new-grad-internship.md)
- [`templates/markdown/academic-cv.md`](templates/markdown/academic-cv.md)
- [`templates/markdown/bilingual-swe-zh-en.md`](templates/markdown/bilingual-swe-zh-en.md) *(Chinese / English bilingual SWE template)*
- [`templates/markdown/graduate-interview-zh.md`](templates/markdown/graduate-interview-zh.md) *(Fictional spring 2026 example. For a summer camp application, omit the entrance exam scores and adjust the project dates.)*

### 3. Plain-Text Templates (`.txt`)

Clean ASCII layouts for legacy application portals that strip formatting:
- [`templates/plain-text/software-engineer.txt`](templates/plain-text/software-engineer.txt)
- [`templates/plain-text/general-ats.txt`](templates/plain-text/general-ats.txt)

---

## Checklists & Rewrites

- [`checklists/ats-60-second-audit.md`](checklists/ats-60-second-audit.md) — 60-second formatting sanity check (plain-text paste test, header traps, broken PDF line wraps, date/tense consistency)
- [`checklists/before-after-bullets.md`](checklists/before-after-bullets.md) — Real duty-to-impact bullet rewrites across software engineering, operations, product, finance, and student projects (without fabricating numbers)

---

## Choose Your Workflow (Honest Comparison)

If you only apply to 1–3 roles and enjoy editing locally in Word or Git, **this open-source repo is all you need**. When you want faster layout control, browser-side format cleanup, or targeted tailoring across 20+ roles, our companion web tools pick up where local files get tedious:

| Workflow | Best For | Key Capabilities | Cost / Boundary |
|---|---|---|---|
| **1. This GitHub Repo (Local & Offline)** | Applying to 1–3 roles; developers who prefer Word/Git | 20 `.docx` + 6 `.md` + 2 `.txt` templates + offline Python ATS linter (`scripts/ats_check.py`) | **100% Free / MIT** |
| **2. Free Browser Tools (No Sign-Up)** | Fixing dirty ChatGPT/LinkedIn/2-page resumes in seconds | [ATS Checker](https://prismresume.com/go/gh?to=/check), [Paste-to-Format](https://prismresume.com/go/gh?to=/paste), [LinkedIn PDF Cleanup](https://prismresume.com/go/gh?to=/linkedin-to-resume), [2-Page to 1-Page Trimmer](https://prismresume.com/go/gh?to=/one-page-resume), [No-Login Cover Letter](https://prismresume.com/go/gh?to=/cover-letter), [Plain-Text Cleaner](https://prismresume.com/go/gh?to=/resume-to-plain-text), [Chinese-to-US Red-Flag Audit](https://prismresume.com/go/gh?to=/chinese-resume-to-english) | **Free, no sign-up** (generous daily limits; free account includes starter PDF/Word export) |
| **3. Full Visual Editor & Tailoring Suite** | Active job hunts (20+ roles) needing speed & zero-hallucination AI | 465 templates (incl. data-driven infographics), two-way auto-fit to 1 page, Fact-Guard AI rewrite (highlights unverified numbers), JD keyword & alias matching, resume-driven mock interviews, 7-column tracker | **One-time 7-Day / 90-Day Pass** (zero auto-renewal traps; see [Pricing](https://prismresume.com/go/gh?to=/pricing)) |

*Note: No template or tool can guarantee passing a company's screening or landing an interview. Clean formatting simply ensures your real experience parses accurately and scans smoothly for human recruiters.*

### Open-Source Ecosystem & Companion Tools

- **Chinese Grad-School & Summer Camp Application Helper (Liberation)**: After preparing your clean single-column academic CV and PDF attachment from this repo, you can pair it with the MIT-licensed, local-first Chrome extension [Liberation](https://github.com/qyx0509-sys/Liberation) to semi-automatically fill repetitive university portal forms (runs locally with zero cloud upload and never auto-submits).

---

## Contributing & License

Missing your role track (Rust, DevOps/SRE, Security, Quant, Product Manager)? PRs are very welcome — see **[`CONTRIBUTING.md`](CONTRIBUTING.md)** for the 2-minute checklist and `ats_check.py` verification step.

MIT License — free to use, modify, and share for personal or educational use. If this repo saved you hours fighting Word margins, consider leaving a **★ Star** so other job seekers can find it!
