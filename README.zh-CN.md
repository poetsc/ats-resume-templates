# 免费 ATS 友好单栏简历模板集（Word `.docx` / Markdown / 纯文本）

[![DOI](https://zenodo.org/badge/github/1479071777.svg)](https://doi.org/10.5281/zenodo.25314655)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![ATS Linter](https://img.shields.io/badge/ATS_Linter-19%2F19_PASS-1F5A46)](BENCHMARK.md)

[English](README.md) | **简体中文**

一套干净、开源的 **20 份单栏 ATS 安全简历模板**、**零依赖 Python 本地 ATS 静态体检脚本**与**可复现 OOXML 解析实测报告**——**免注册、无水印、无隐藏文本框、MIT 协议开源**。

> **免登录在线工具与开源镜像**：
> - [GitHub Pages 在线 ATS 规则自查与 19 份 `.docx` 一键下载 →](https://poetsc.github.io/ats-resume-templates/)
> - [Hugging Face Space 在线纯文本 ATS Linter 演示 →](https://huggingface.co/spaces/prismresume/ats-resume-linter)
> - [MIT 开源基准数据集：Hugging Face](https://huggingface.co/datasets/prismresume/ats-resume-templates-benchmark) · [Kaggle](https://www.kaggle.com/datasets/prismresume/ats-resume-templates-and-parsing-benchmark) · [Zenodo 学术 DOI](https://doi.org/10.5281/zenodo.25314655)

![6 套免注册单栏 ATS 模板的真实渲染效果](assets/templates-preview-grid.png)

仓库里的每一份模板都是完整填好的真实岗位范例（不做空框架或占位乱码），统一采用从上到下的单栏线性阅读流，确保主流企业网申系统（北森、Moka、Workday、Greenhouse 等）与招聘官都能准确读取你的每一行经历。

---

## 为什么做这个仓库：实测 20 份热门免费模板，14 份机筛翻车

我们拆包实测了全网 20 份热门免费 Word 简历模板的底层 XML（`word/document.xml`、`word/header*.xml`）和 `pdftotext` 文本层，发现 **70% 存在高危 ATS 解析陷阱**（隐藏浮动文本框 `w:txbxContent`、双栏排版表格错行、页眉吞掉手机号/邮箱）。

![人类看到的双栏排版 vs ATS 机筛实际读出来的错行文本](assets/ats-xray-comparison.png)

👉 查看完整可复现拆包报告与数据集：**[`BENCHMARK.md`](BENCHMARK.md)**（及 [`dataset/ats_parsing_pitfalls.jsonl`](dataset/ats_parsing_pitfalls.jsonl)）。

---

## 本地零依赖 ATS 静态体检与数字防编造核查（`ats-resume-check`）

仅依赖 **Python 3 标准库**，100% 离线 1 秒扫描 `.docx` / `.pdf` / `.md` / `.txt` 简历里的机筛雷区与 AI 改写编造数字：

![CLI ATS 静态体检与 Fact-Diff 运行示例](assets/cli-demo.png)

```bash
# 免克隆直接运行（需 uv）
uvx --from git+https://github.com/poetsc/ats-resume-templates ats-resume-check my-resume.docx

# 或克隆后用纯 Python 3 直接跑
python3 scripts/ats_check.py templates/docx

# 对比原简历与 AI 改写稿，揪出大模型顺手编造的新增数字指标（轻量数字 Fact-Diff）
python3 scripts/ats_check.py rewritten-resume.md --fact-diff original-resume.md --strict-facts

# 输出 JSON 报告接入 CI
python3 scripts/ats_check.py my-resume.pdf --json
```

覆盖检查项：Word 浮动文本框（`w:txbxContent` / `v:textbox`）、多栏排版表格与嵌套表格、页眉页脚吞联系方式、AI 聊天复制带入的零宽不可见字符（`U+200B`/`U+FEFF`）与残留 `**` 星号、纯图片/乱码 PDF 文本层，以及 AI 改写新增的未核实数字指标。

### 装进 Claude Code / Cursor / Codex 当求职 Skill 使用

让 AI 编程助手帮你改简历时，自动先过本地 ATS 结构检查 + `--fact-diff` 防数字编造校验（零云端上传）：

```bash
git clone https://github.com/poetsc/ats-resume-templates.git /tmp/ats-resume-templates
cp -r /tmp/ats-resume-templates/skills/ats-resume-audit ~/.claude/skills/ats-resume-audit
```

详见 [`skills/ats-resume-audit/SKILL.md`](skills/ats-resume-audit/SKILL.md)。

### 接入 GitHub Actions（给 Git 托管简历加自动质检）

```yaml
- uses: poetsc/ats-resume-templates@v2
  with:
    files: "resume.docx resume.pdf"
```

---

## 直接下载模板

### 1. 可编辑 Word 模板（`.docx`）

点击下方任意文件后点 **Download raw file** 直接下载，可在 Microsoft Word、WPS、LibreOffice、Google Docs 或 Apple Pages 中直接编辑：

| 方向 | 文件 | 适用场景 |
|---|---|---|
| **通用经典单栏** | [`templates/docx/ATS-Resume-Template-Classic.docx`](templates/docx/ATS-Resume-Template-Classic.docx) | 运营、商务、职能与通用校招/社招岗位 |
| **软件工程师（应届/实习）** | [`templates/docx/Software-Engineer-Resume-Template-New-Grad.docx`](templates/docx/Software-Engineer-Resume-Template-New-Grad.docx) | 计算机应届生与实习（教育背景 + 实习 + 项目经历） |
| **后端软件工程师** | [`templates/docx/Software-Engineer-Resume-Template-Backend.docx`](templates/docx/Software-Engineer-Resume-Template-Backend.docx) | 社招后端、分布式系统与基础设施研发 |
| **零实习本科生** | [`templates/docx/Internship-Resume-Template-No-Experience.docx`](templates/docx/Internship-Resume-Template-No-Experience.docx) | 用课程项目、竞赛与校园经历填满单页 |
| **学术 CV（硕博/读研申请）** | [`templates/docx/Academic-CV-Template-PhD-Application.docx`](templates/docx/Academic-CV-Template-PhD-Application.docx) | 研究生复试、博士申请与科研岗 |
| **考研复试（中文单页）** | [`templates/docx/Academic-CV-Template-Graduate-Interview-ZH.docx`](templates/docx/Academic-CV-Template-Graduate-Interview-ZH.docx) | 考研复试、高校夏令营，适合 A4 黑白打印 |
| **学术 CV（博后/教职）** | [`templates/docx/Academic-CV-Template-Postdoc.docx`](templates/docx/Academic-CV-Template-Postdoc.docx) | 博士后、基金课题、论文与教学经历 |
| **加拿大求职规范** | [`templates/docx/Canadian-Resume-Template-Classic.docx`](templates/docx/Canadian-Resume-Template-Classic.docx) | 多伦多 / 温哥华 / 蒙特利尔规范（无照片、无隐私字段） |
| **注册护士（RN）** | [`templates/docx/Nursing-Resume-Template-Registered-Nurse.docx`](templates/docx/Nursing-Resume-Template-Registered-Nurse.docx) | 临床护理、执业资质与病区指标置顶 |
| **IT 项目经理（PMP）** | [`templates/docx/Project-Manager-Resume-Template-IT-Tech.docx`](templates/docx/Project-Manager-Resume-Template-IT-Tech.docx) | 云迁移 / ERP 交付、预算与里程碑成果 |
| **数据分析师（初级）** | [`templates/docx/Data-Analyst-Resume-Template-Entry-Level.docx`](templates/docx/Data-Analyst-Resume-Template-Entry-Level.docx) | SQL、Python/pandas、Tableau 与分析作品项目 |
| **跨行转岗（混合式）** | [`templates/docx/Career-Change-Resume-Template-Hybrid.docx`](templates/docx/Career-Change-Resume-Template-Hybrid.docx) | 可迁移核心能力 + 清晰倒序经历 |
| **澳洲求职规范（A4）** | [`templates/docx/Australian-Resume-Template-Classic.docx`](templates/docx/Australian-Resume-Template-Classic.docx) | 墨尔本 / 悉尼规范（A4 纸、无照片与出生日期） |
| **财务分析（FP&A）** | [`templates/docx/Finance-Resume-Template-Financial-Analyst.docx`](templates/docx/Finance-Resume-Template-Financial-Analyst.docx) | 财务建模、损益分析与预算偏差管控 |
| **数字增长 / 市场运营** | [`templates/docx/Marketing-Resume-Template-Digital-Growth.docx`](templates/docx/Marketing-Resume-Template-Digital-Growth.docx) | 投放 ROI、落地页转化与用户留存实验 |
| **基础教育教师** | [`templates/docx/Teacher-Resume-Template-Elementary.docx`](templates/docx/Teacher-Resume-Template-Elementary.docx) | 教师资格、课程设计与教学评估成果 |
| **SaaS 客户经理（AE）** | [`templates/docx/Sales-Resume-Template-Account-Executive.docx`](templates/docx/Sales-Resume-Template-Account-Executive.docx) | B2B SaaS 业绩达成率、ARR 与漏斗管理 |
| **客户成功经理（CSM）** | [`templates/docx/Customer-Service-Resume-Template-Customer-Success.docx`](templates/docx/Customer-Service-Resume-Template-Customer-Success.docx) | 续费率 NRR/GRR、客户上线与大客维护 |
| **UX / 产品设计师** | [`templates/docx/UX-Designer-Resume-Template-Product-Designer.docx`](templates/docx/UX-Designer-Resume-Template-Product-Designer.docx) | 单栏 ATS 安全版式 + 作品集链接与业务指标 |
| **机械工程师（EIT）** | [`templates/docx/Engineering-Resume-Template-Mechanical.docx`](templates/docx/Engineering-Resume-Template-Mechanical.docx) | SolidWorks、GD&T、仿真分析与 BOM 降本 |

如果需要更多**中文岗位单栏模板（考研复试、春招实习、程序员、财会、国企/银行表格式等共 90+ 款免注册直下 `.docx`）**，可直接访问国内站免费模板区：
- **全部免注册无水印 Word 模板库**：[prismresume.cn/templates/free-download](https://prismresume.cn/go/gh-cn?to=/templates/free-download)
- **国企 / 银行 / 事业单位表格式 Word 模板**：[prismresume.cn/templates/free-download/table](https://prismresume.cn/go/gh-cn?to=/templates/free-download/table)
- **海外英文 90+ 岗位 `.docx` 模板库**：[prismresume.com/templates/free-download](https://prismresume.com/go/gh?to=/templates/free-download)

### 2. Git 版本管理友好的 Markdown 模板（`.md`）

适合习惯用 Git 管理多版本简历的开发者：
- [`templates/markdown/bilingual-swe-zh-en.md`](templates/markdown/bilingual-swe-zh-en.md)（中英双语程序员简历模板）
- [`templates/markdown/graduate-interview-zh.md`](templates/markdown/graduate-interview-zh.md)（虚构的 2026 年春季复试示例。申请夏令营时可删去初试成绩，并按实际进度调整项目时间。）
- [`templates/markdown/software-engineer.md`](templates/markdown/software-engineer.md)
- [`templates/markdown/ats-classic.md`](templates/markdown/ats-classic.md)
- [`templates/markdown/new-grad-internship.md`](templates/markdown/new-grad-internship.md)
- [`templates/markdown/academic-cv.md`](templates/markdown/academic-cv.md)

### 3. 纯文本模板（`.txt`）

适合剥离格式的传统网申文本框与邮件正文粘贴：
- [`templates/plain-text/software-engineer.txt`](templates/plain-text/software-engineer.txt)
- [`templates/plain-text/general-ats.txt`](templates/plain-text/general-ats.txt)

---

## 投前自查清单与改写示例

- [`checklists/ats-60-second-audit.md`](checklists/ats-60-second-audit.md) — 60 秒格式排雷清单（纯文本全选粘贴测试、页眉陷阱、PDF 断行错乱、时间与时态一致性）
- [`checklists/before-after-bullets.md`](checklists/before-after-bullets.md) — 研发、运营、产品、金融与学生项目的真实「流水账 → 量化成果」改写对照（不编造虚假数据）

---

## 怎么选最省心？（透明边界对照）

如果你只投 1–3 家公司、且习惯在本地 Word/Git 手动排版，**直接用本开源仓就完全够用**。遇到不想调 Word 页边距、AI 改完满屏星号或春招高强度海投时，配套网页端可以无缝接力：

| 方案 | 适合谁 | 核心能力 | 费用与免费边界 |
|---|---|---|---|
| **1. 本开源仓（纯本地离线）** | 只投少数岗位、习惯 Word / Git 掌控一切 | 20 套 `.docx` + 6 套 `.md` + 2 套 `.txt` + 离线 Python 检测脚本 `ats_check.py` | **100% 开源免费（MIT）** |
| **2. 棱镜简历免登网页工具** | 不想折腾 Word 边距与 AI 脏粘贴，想 10 秒自检 | [免登 ATS 体检](https://prismresume.cn/go/gh-cn?to=/check)、[AI 文本一键排 A4](https://prismresume.cn/go/gh-cn?to=/paste)、[90+ 免费单栏 Word](https://prismresume.cn/go/gh-cn?to=/templates/free-download)、[自我评价生成器](https://prismresume.cn/go/gh-cn?to=/self-evaluation)、免费二维码 + 3 张图片作品 | **免登录直接用**（注册送 3 次 AI 与无水印初始导出，4 套经典模板免费导出） |
| **3. 完整可视化编辑与春招套件** | 考研复试 / 春招冲刺 / 社招同时投 20+ 岗位 | 465 套模板（含 6 套数据驱动信息图、10 套国企表格）、双向一键铺满一页、防编造 Fact Guard 润色、[JD 截图匹配](https://prismresume.cn/go/gh-cn?to=/jd-match)、[真实简历 AI 模拟面试](https://prismresume.cn/go/gh-cn?to=/interview/intro)、7 列海投看板、[证件照先预览换底](https://prismresume.cn/go/gh-cn?to=/id-photo) | **无自动续费陷阱**（体验卡与 Pro 边界公开透明，详见 [定价页](https://prismresume.cn/go/gh-cn?to=/pricing)） |

*说明：任何模板或工具都不能替代真实经历。干净的单栏格式与准确文本层只是帮你避免因为排版与解析失误被系统误伤。*

### 开源生态与配套工具

- **保研 / 夏令营网申半自动填表**：用本仓库单栏模板整理好简历与 PDF 附件后，如需批量填报多所高校的保研夏令营或预推免报名系统，可配合开源扩展 [解放 Liberation](https://github.com/qyx0509-sys/Liberation)（MIT 开源、本地优先、不上传数据、永久禁止自动提交）减少重复填表。

---

## 参与贡献与开源协议

想补充缺失岗位模板（Rust、Go、运维/SRE、测开、安全、产品、中文考研复试/国企表格）或新检测规则？欢迎提交 PR，规则与本地校验命令见 **[`CONTRIBUTING.md`](CONTRIBUTING.md)**。

MIT License — 个人或教学场景均可自由使用、修改与分发。如果这个仓库帮你省掉了调 Word 页边距的时间，欢迎点个 **★ Star** 收藏，让更多正在求职的同学看到！
