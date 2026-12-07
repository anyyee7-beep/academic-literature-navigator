# Academic Literature Navigator | 学术文献导航

An Agent Skill for verified academic literature research and self-contained, clickable PDF reading packs. 一个将学术文献检索、核验、精读和交互式 PDF 交付串联起来的可复用技能。

## Features / 功能

- Clickable Chinese and English indexes, reading cards, internal links and PDF bookmarks.
- Merge lawfully obtained PDFs into one offline-readable document; retain publisher links for missing full text.
- Validate link targets, bookmarks, page counts and original-page rendering.
- No OpenAI API key required by the PDF builder; search and research are performed by the host agent, not by the Python scripts.

## Install / 安装

This repository root is one Agent Skill folder. Clone or copy it as `academic-literature-navigator` into the supported skill directory for your agent. Agent-specific discovery and permissions vary.

| Agent | Project-level skill directory (example) |
| --- | --- |
| Codex | `.agents/skills/` |
| Claude Code | `.claude/skills/` |
| Cursor | `.cursor/skills/` |
| GitHub Copilot | `.github/skills/` |
| Gemini CLI | `.gemini/skills/` |

For generic agents without automatic skill discovery, ask the agent to read `SKILL.md` and follow its instructions. Python execution, files and (for research) authorized internet access are required. Native loading and the full research workflow have not been independently tested on every agent.

## Quick test / 快速测试

Python 3.10+ is required. From the repository root:

```sh
python -m pip install -r requirements.txt
python scripts/make_demo.py
python scripts/build_guide.py examples/manifest.example.json demo.pdf
python scripts/validate_pdf.py demo.pdf demo.navigation.json --all-pages --report validation.json
```

Open `demo.pdf` and click the index and full-text buttons. Demo articles are synthetic and must not be cited as academic research.

## Usage / 使用

Ask your agent to use `academic-literature-navigator` for your topic, specify literature count, language, journal quality and output requirements. The agent verifies references, obtains authorized full text, prepares a project-local JSON manifest and calls the scripts. See [SKILL.md](SKILL.md), [Chinese manual](使用说明书.md) and [manifest schema](references/manifest-fields.md).

Example prompt:

> 使用 academic-literature-navigator，围绕我的研究主题检索10篇高质量论文，逐篇核验信息和获取状态，按相关性分级，交付可离线阅读的交互式文献导航 PDF，并执行全部链接及原文完整性校验。

## Limitations / 注意事项

- The scripts do not crawl CNKI, bypass paywalls, automatically establish source authenticity or obtain copyrighted papers. The agent must verify citations and lawful access independently.
- Do not publish private research data, access credentials, private manifests, or publisher PDFs without permission.
- The core PDF generation and validation were tested using synthetic papers; cross-agent installation requires verification on the target platform.
- PyMuPDF is an external dependency with its own licensing terms. This repository does not grant rights over third-party content. A project license has not yet been selected by the owner; public visibility alone does not grant an open-source license.
