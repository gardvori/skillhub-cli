# skillhub-cli 🔧

> **Search, install, and share AI agent skills.**
> Think `npm`, but for AI agent skills.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-brightgreen.svg)](https://python.org)

---

## Why skillhub?

AI agents are everywhere — but managing their **skills** (reusable instruction sets) is a mess.
Everyone publishes skills in their own repo with no standard way to discover, version, or install them.

`skillhub-cli` solves this:

- 🔍 **Search** skills by name, tag, or description
- 📦 **Install** skills to your project with one command
- 🚀 **Publish** your own skills to the registry
- 🔄 **Update** skills when new versions are released
- 🏗️ **Scaffold** new skills with a standardized template

Inspired by [mattpocock/skills](https://github.com/mattpocock/skills) (76K+ stars) — but with a proper CLI workflow.

## Quick Start

```bash
# Install skillhub-cli
pip install skillhub-cli

# Search for skills
skillhub search testing

# Install a skill
skillhub install code-reviewer

# List installed skills
skillhub list

# View skill details
skillhub info code-reviewer
```

Or run directly without installing:

```bash
# Clone and run
git clone https://github.com/gardvori/skillhub-cli.git
cd skillhub-cli
python3 skillhub.py search code
```

## Commands

| Command | Description |
|---|---|
| `skillhub search <query>` | Search for skills by keyword, tag, or author |
| `skillhub install <name>` | Install a skill to `./skills/<name>/` |
| `skillhub install <name> --force` | Overwrite existing installation |
| `skillhub list` | Show all installed skills |
| `skillhub info <name>` | Display detailed skill metadata |
| `skillhub init <name>` | Scaffold a new skill from template |
| `skillhub publish <path>` | Publish a skill to the local registry |
| `skillhub update [name]` | Update installed skill(s) |
| `skillhub remove <name>` | Uninstall a skill |
| `skillhub sync` | Refresh the local registry cache |
| `skillhub --version` | Show version info |

## Bundled Skills

| Skill | Description | Tags |
|---|---|---|
| `code-reviewer` | Systematic code review checklist (security, performance, style) | `code-review`, `quality`, `security` |
| `commit-helper` | Generate conventional commit messages from git diff | `git`, `commit`, `automation` |
| `api-designer` | Design RESTful APIs and generate OpenAPI specs from natural language | `api`, `openapi`, `design` |
| `test-generator` | Auto-generate unit tests for Python, JS, and TS | `testing`, `tdd`, `python`, `javascript` |
| `doc-writer` | Write README, API docs, and changelogs from code analysis | `documentation`, `readme`, `changelog` |
| `debug-assistant` | 4-phase systematic debugging methodology | `debugging`, `troubleshooting` |
| `sql-optimizer` | Analyze and optimize SQL queries with index recommendations | `sql`, `database`, `performance` |
| `prompt-engineer` | Craft effective LLM prompts with proven patterns | `prompt-engineering`, `llm`, `ai` |

## Creating Your Own Skills

```bash
# 1. Scaffold a new skill
skillhub install code-reviewer   # install an example first
skillhub init my-awesome-skill --author "Your Name" --description "Does cool things" --tags cool ai

# 2. Edit the skill
vim skills/my-awesome-skill/SKILL.md

# 3. Publish to local registry
skillhub publish ./skills/my-awesome-skill

# 4. Verify it's in the registry
skillhub search my-awesome
```

### Skill Format

Skills are Markdown files with YAML frontmatter:

```markdown
---
name: my-skill
version: 1.0.0
description: What this skill does
author: Your Name
tags: [tag1, tag2]
license: MIT
---

# My Skill

Instructions for the AI agent go here...
```

## Requirements

- Python 3.8+
- No external dependencies (pure stdlib)

## Project Structure

```
skillhub-cli/
├── skillhub.py          # Main CLI entry point
├── setup.py             # Package installer
├── README.md            # This file
├── LICENSE              # MIT License
├── FUNDING.yml          # GitHub Sponsors config
├── .gitignore
└── skills/              # Installed skills directory (created on first install)
```

## Roadmap

- [ ] Remote registry support (publish/retrieve from skillhub registry server)
- [ ] Skill dependency management
- [ ] Skill versioning with semver resolution
- [ ] Interactive search with fuzzy matching
- [ ] Skill rating and reviews
- [ ] CI/CD integration plugins
- [ ] Web dashboard for skill discovery

## Contributing

Contributions are welcome! Feel free to:

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

## License

[MIT](LICENSE) — use freely, modify freely, share freely.

## Related Projects

- [mattpocock/skills](https://github.com/mattpocock/skills) — The original skills collection that inspired this project
- [hermes-agent](https://github.com/NousResearch/hermes-agent) — AI agent framework
- [agentmemory](https://github.com/rohitg00/agentmemory) — Persistent memory for AI agents
