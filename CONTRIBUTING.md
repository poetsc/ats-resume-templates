# Contributing to `ats-resume-templates`

Thank you for helping make clean, ATS-safe resume templates freely accessible under the MIT License!

We welcome pull requests for **new role templates** (`.docx`, `.md`, `.txt`), **new ATS linter checks** in `scripts/ats_check.py`, **before/after bullet rewrites**, and **localized templates/docs**.

---

## High-Priority Role Tracks Wanted (Good First Issues)

If you want to contribute a new single-column template, these tracks are currently open:

- **Engineering & Infra**: DevOps / SRE, Rust / Systems Engineer, Security Engineer (AppSec / SecOps), QA / SDET, Embedded / Firmware Engineer, iOS / Android Mobile Engineer
- **Data & Quant**: Machine Learning Engineer, Quantitative Researcher / Quant Dev, Analytics Engineer
- **Product & Business**: Product Manager (B2B SaaS / AI), Operations / Supply Chain, Management Consultant
- **Chinese Campus & Public Sector (中文模板)**: 考研复试单页中文模板 (`.md` / `.docx`), 国企/银行三线表式简历模板, 春招零实习计算机/产品模板

---

## Hard Quality Rules (Required for Every Template PR)

1. **Zero Personal Data**: Use realistic fictional names, companies, emails (`@example.com`), and phone numbers (`555-01xx`). Never commit real private information.
2. **Complete, Realistic Content**: Never submit blank frames or `Lorem ipsum` placeholders. Include realistic quantified bullets without absurd fabricated hype.
3. **Strict Single-Column ATS Structure**:
   - No Word floating text boxes (`w:txbxContent` / `v:textbox`)
   - No multi-column layout tables or nested tables
   - Contact info placed in the main body top block (never hidden in headers/footers)
   - Fits cleanly on **1 page** (or 2 full pages for Academic CVs) without orphan trailing lines
4. **Must Pass Local Linter**: Run the zero-dependency linter before opening a PR:

```bash
python3 scripts/ats_check.py templates/docx/*.docx
```

All `.docx` templates must report `[PASS]` with `0` errors.

---

## How to Submit a Pull Request

1. Fork this repository and create a branch (e.g., `feat/template-devops-sre`).
2. Add your template under `templates/docx/`, `templates/markdown/`, or `templates/plain-text/`.
3. Add a row to the table in `README.md` (and `README.zh-CN.md` if applicable).
4. Run `python3 scripts/ats_check.py` on any new `.docx` file and paste the `[PASS]` output in your PR description.
5. Open a Pull Request — we review PRs quickly and credit contributors in release notes!
