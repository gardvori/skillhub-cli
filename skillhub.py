#!/usr/bin/env python3
"""
skillhub-cli — Search, install, and share AI agent skills.
Think npm, but for AI agent skills.

Usage:
    skillhub search <query>          Search for skills
    skillhub install <skill>         Install a skill to ./skills/
    skillhub publish <path>          Publish a skill to the registry
    skillhub list                    List installed skills
    skillhub info <skill>            Show skill details
    skillhub update [skill]          Update installed skill(s)
    skillhub remove <skill>          Remove an installed skill
    skillhub init <name>             Scaffold a new skill
    skillhub sync                    Sync local registry cache
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path

try:
    import urllib.request
    import urllib.error
except ImportError:
    print("ERROR: urllib is required.", file=sys.stderr)
    sys.exit(1)

__version__ = "1.0.0"

# ─── Paths ────────────────────────────────────────────────────────────────────

HOME = Path.home()
SHUB_DIR = HOME / ".skillhub"
REGISTRY_FILE = SHUB_DIR / "registry.json"
CACHE_FILE = SHUB_DIR / "cache.json"
CONFIG_FILE = SHUB_DIR / "config.json"
LOCAL_SKILLS_DIR = Path.cwd() / "skills"

# ─── Default Registry (bundled) ───────────────────────────────────────────────

DEFAULT_REGISTRY = {
    "version": "1.0.0",
    "last_updated": datetime.now(timezone.utc).isoformat(),
    "skills": [
        {
            "name": "code-reviewer",
            "version": "1.2.0",
            "description": "Systematic code review with security, performance, and style checks",
            "author": "skillhub",
            "tags": ["code-review", "quality", "security"],
            "license": "MIT",
            "content": None,  # fetched on install
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "commit-helper",
            "version": "1.0.0",
            "description": "Generate conventional commit messages from git diff",
            "author": "skillhub",
            "tags": ["git", "commit", "automation"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "api-designer",
            "version": "1.1.0",
            "description": "Design RESTful and OpenAPI specs from natural language requirements",
            "author": "skillhub",
            "tags": ["api", "openapi", "design"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "test-generator",
            "version": "1.0.0",
            "description": "Auto-generate unit tests for Python, JavaScript, and TypeScript",
            "author": "skillhub",
            "tags": ["testing", "tdd", "python", "javascript"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "doc-writer",
            "version": "1.0.0",
            "description": "Write README, API docs, and changelogs from code analysis",
            "author": "skillhub",
            "tags": ["documentation", "readme", "changelog"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "debug-assistant",
            "version": "1.0.0",
            "description": "Systematic debugging: reproduce, isolate, fix, verify",
            "author": "skillhub",
            "tags": ["debugging", "troubleshooting"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "sql-optimizer",
            "version": "1.0.0",
            "description": "Analyze and optimize SQL queries with index recommendations",
            "author": "skillhub",
            "tags": ["sql", "database", "performance"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
        {
            "name": "prompt-engineer",
            "version": "1.3.0",
            "description": "Craft and optimize prompts for LLMs with templates and patterns",
            "author": "skillhub",
            "tags": ["prompt-engineering", "llm", "ai"],
            "license": "MIT",
            "content": None,
            "source": "builtin",
            "downloads": 0,
        },
    ],
}

# ─── Skill content templates ─────────────────────────────────────────────────

SKILL_TEMPLATES = {
    "code-reviewer": '''---
name: code-reviewer
version: 1.2.0
description: Systematic code review with security, performance, and style checks
author: skillhub
tags: [code-review, quality, security]
license: MIT
---

# Code Reviewer Skill

You are a senior code reviewer. When asked to review code, follow this checklist:

## Security
- [ ] SQL injection vulnerabilities
- [ ] XSS / CSRF risks
- [ ] Hardcoded secrets or credentials
- [ ] Insecure deserialization
- [ ] Path traversal risks

## Performance
- [ ] N+1 query patterns
- [ ] Missing database indexes
- [ ] Unnecessary memory allocation
- [ ] Blocking I/O in async context
- [ ] Missing caching opportunities

## Style & Maintainability
- [ ] Function length (< 50 lines)
- [ ] Meaningful variable names
- [ ] DRY violations
- [ ] Missing error handling
- [ ] Adequate comments for complex logic

## Output Format
For each issue found, report:
1. **Severity**: critical / warning / info
2. **Location**: file:line
3. **Description**: what's wrong
4. **Suggestion**: how to fix
''',
    "commit-helper": '''---
name: commit-helper
version: 1.0.0
description: Generate conventional commit messages from git diff
author: skillhub
tags: [git, commit, automation]
license: MIT
---

# Commit Helper Skill

Generate conventional commit messages following the Conventional Commits spec.

## Format
```
<type>(<scope>): <description>

[body]

[footer]
```

## Types
- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation only
- **style**: Formatting, semicolons, etc.
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Performance improvement
- **test**: Adding or correcting tests
- **chore**: Build process, auxiliary tools

## Rules
1. Use imperative mood: "add" not "added"
2. Don't capitalize first letter
3. No period at end of subject
4. Keep subject under 72 characters
5. Separate body from subject with blank line

## Process
1. Run `git diff --cached` to see staged changes
2. Identify the primary type
3. Determine the scope (module/component)
4. Write a concise description
5. Add body if the change needs explanation
''',
    "api-designer": '''---
name: api-designer
version: 1.1.0
description: Design RESTful and OpenAPI specs from natural language requirements
author: skillhub
tags: [api, openapi, design]
license: MIT
---

# API Designer Skill

Design RESTful APIs and generate OpenAPI 3.0 specifications.

## RESTful Design Principles
1. Use nouns for resources (`/users`, `/orders`)
2. Use HTTP methods for actions (GET, POST, PUT, DELETE, PATCH)
3. Use plural nouns for collections
4. Use nested resources for relationships (`/users/123/orders`)
5. Return appropriate HTTP status codes

## OpenAPI Output Structure
```yaml
openapi: 3.0.3
info:
  title: API Title
  version: 1.0.0
paths:
  /resource:
    get:
      summary: List resources
      responses:
        '200':
          description: Successful response
```

## Process
1. Parse the user's requirements
2. Identify resources and relationships
3. Define endpoints with HTTP methods
4. Specify request/response schemas
5. Add error responses
6. Generate complete OpenAPI spec
''',
    "test-generator": '''---
name: test-generator
version: 1.0.0
description: Auto-generate unit tests for Python, JavaScript, and TypeScript
author: skillhub
tags: [testing, tdd, python, javascript]
license: MIT
---

# Test Generator Skill

Generate comprehensive unit tests for source code.

## Test Structure (Arrange-Act-Assert)
1. **Arrange**: Set up test data and dependencies
2. **Act**: Execute the function under test
3. **Assert**: Verify the result

## Coverage Checklist
- [ ] Happy path (normal input)
- [ ] Edge cases (empty input, max values)
- [ ] Error cases (invalid input, exceptions)
- [ ] Boundary conditions
- [ ] Null/undefined handling

## Frameworks
- **Python**: pytest with fixtures
- **JavaScript**: Jest with describe/it
- **TypeScript**: Jest with ts-jest

## Rules
1. One assertion per test when possible
2. Descriptive test names: `should_return_empty_list_when_no_items`
3. Use factories/fixtures for test data
4. Mock external dependencies
5. Aim for >80% code coverage
''',
    "doc-writer": '''---
name: doc-writer
version: 1.0.0
description: Write README, API docs, and changelogs from code analysis
author: skillhub
tags: [documentation, readme, changelog]
license: MIT
---

# Doc Writer Skill

Generate and maintain project documentation.

## README Template
```markdown
# Project Name

One-line description.

## Features
- Feature 1
- Feature 2

## Installation
\```bash
npm install project-name
\```

## Usage
\```javascript
const project = require('project-name');
\```

## API Reference
...

## Contributing
...

## License
MIT
```

## Changelog Format (Keep a Changelog)
```markdown
## [Unreleased]
### Added
- New feature

## [1.0.0] - 2026-01-01
### Added
- Initial release
```

## Process
1. Analyze project structure
2. Extract public API from source
3. Generate README with installation and usage
4. Create API reference from docstrings
5. Maintain CHANGELOG.md
''',
    "debug-assistant": '''---
name: debug-assistant
version: 1.0.0
description: Systematic debugging - reproduce, isolate, fix, verify
author: skillhub
tags: [debugging, troubleshooting]
license: MIT
---

# Debug Assistant Skill

Follow the 4-phase debugging methodology.

## Phase 1: Understand
1. Read the error message carefully
2. Identify the expected vs actual behavior
3. Check recent changes (git log, git diff)
4. Search for similar issues

## Phase 2: Reproduce
1. Create minimal reproduction case
2. Verify the bug is consistent
3. Note environment details (OS, versions)
4. Check if it's environment-specific

## Phase 3: Isolate
1. Use binary search (comment out half the code)
2. Add logging at key points
3. Check variable values at each step
4. Use debugger breakpoints
5. Trace the data flow

## Phase 4: Fix & Verify
1. Apply the minimal fix
2. Run the reproduction case
3. Run existing tests
4. Add a regression test
5. Document the root cause

## Common Patterns
- **Null/undefined**: Check for missing initialization
- **Off-by-one**: Check loop boundaries
- **Race condition**: Check async ordering
- **Type coercion**: Check implicit conversions
''',
    "sql-optimizer": '''---
name: sql-optimizer
version: 1.0.0
description: Analyze and optimize SQL queries with index recommendations
author: skillhub
tags: [sql, database, performance]
license: MIT
---

# SQL Optimizer Skill

Analyze SQL queries and provide optimization recommendations.

## Analysis Checklist
- [ ] Full table scans (missing indexes)
- [ ] SELECT * (fetch only needed columns)
- [ ] N+1 queries (use JOINs or batch)
- [ ] Missing WHERE clause on large tables
- [ ] Unnecessary subqueries (use JOINs)
- [ ] Missing LIMIT on large result sets
- [ ] Implicit type conversions in WHERE
- [ ] Functions on indexed columns in WHERE

## Index Recommendations
```sql
-- For WHERE clause filtering
CREATE INDEX idx_column ON table_name (column);

-- For multi-column filters
CREATE INDEX idx_composite ON table_name (col1, col2);

-- For covering indexes
CREATE INDEX idx_covering ON table_name (col1) INCLUDE (col2, col3);
```

## EXPLAIN Analysis
1. Run `EXPLAIN ANALYZE <query>`
2. Look for Seq Scan on large tables
3. Check estimated vs actual rows
4. Identify high-cost operations
5. Look for missing index suggestions

## Output Format
For each issue:
1. **Query**: the problematic SQL
2. **Issue**: what's wrong
3. **Impact**: estimated performance impact
4. **Fix**: optimized query or index DDL
''',
    "prompt-engineer": '''---
name: prompt-engineer
version: 1.3.0
description: Craft and optimize prompts for LLMs with templates and patterns
author: skillhub
tags: [prompt-engineering, llm, ai]
license: MIT
---

# Prompt Engineer Skill

Design effective prompts using proven patterns.

## Core Patterns

### 1. Role + Task + Context
```
You are a [ROLE]. Your task is [TASK]. Context: [CONTEXT].
```

### 2. Few-Shot Examples
```
Input: "Hello" → Output: "Bonjour"
Input: "Goodbye" → Output: "Au revoir"
Input: [USER_INPUT] → Output:
```

### 3. Chain of Thought
```
Let's think through this step by step:
1. First, ...
2. Then, ...
3. Finally, ...
```

### 4. Structured Output
```
Respond in JSON format:
{
  "result": "...",
  "confidence": 0.0-1.0,
  "reasoning": "..."
}
```

### 5. Constraints & Guardrails
```
Rules:
- Do not hallucinate facts
- If unsure, say "I don't know"
- Keep responses under 200 words
- Use bullet points for lists
```

## Optimization Process
1. Start with a clear task description
2. Add role/persona for context
3. Include 2-3 examples (few-shot)
4. Specify output format
5. Add constraints and guardrails
6. Iterate based on output quality
''',
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def ensure_dirs():
    SHUB_DIR.mkdir(parents=True, exist_ok=True)


def load_registry() -> dict:
    """Load the skill registry, initializing if needed."""
    ensure_dirs()
    if REGISTRY_FILE.exists():
        with open(REGISTRY_FILE) as f:
            return json.load(f)
    else:
        save_registry(DEFAULT_REGISTRY)
        return DEFAULT_REGISTRY.copy()


def save_registry(registry: dict):
    ensure_dirs()
    registry["last_updated"] = datetime.now(timezone.utc).isoformat()
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2)


def load_installed() -> dict:
    """Load installed skills manifest."""
    manifest = SHUB_DIR / "installed.json"
    if manifest.exists():
        with open(manifest) as f:
            return json.load(f)
    return {"skills": {}}


def save_installed(installed: dict):
    ensure_dirs()
    manifest = SHUB_DIR / "installed.json"
    with open(manifest, "w") as f:
        json.dump(installed, f, indent=2)


def color(text: str, code: str) -> str:
    """Add ANSI color if terminal supports it."""
    if not sys.stdout.isatty():
        return text
    colors = {
        "green": "\033[32m", "yellow": "\033[33m", "blue": "\033[34m",
        "magenta": "\033[35m", "cyan": "\033[36m", "red": "\033[31m",
        "bold": "\033[1m", "dim": "\033[2m", "reset": "\033[0m",
    }
    return f"{colors.get(code, '')}{text}{colors.get('reset', '')}"


def print_skill_card(skill: dict, installed_names: set = None):
    """Pretty-print a skill entry."""
    if installed_names is None:
        installed_names = set()
    name = skill["name"]
    installed = " ✓" if name in installed_names else ""
    ver = color(f"v{skill.get('version', '?')}", "dim")
    desc = skill.get("description", "No description")
    author = color(skill.get("author", "unknown"), "cyan")
    tags = " ".join(color(f"#{t}", "blue") for t in skill.get("tags", []))
    dl = skill.get("downloads", 0)

    print(f"  {color(name, 'bold')}{color(installed, 'green')} {ver}")
    print(f"    {desc}")
    print(f"    {tags}  {author}  {color(f'⬇ {dl}', 'dim')}")
    print()


# ─── Commands ─────────────────────────────────────────────────────────────────

def cmd_search(args):
    """Search for skills in the registry."""
    registry = load_registry()
    installed = load_installed()
    installed_names = set(installed.get("skills", {}).keys())

    query = " ".join(args.query).lower()
    results = []
    for skill in registry["skills"]:
        searchable = " ".join([
            skill["name"],
            skill.get("description", ""),
            " ".join(skill.get("tags", [])),
            skill.get("author", ""),
        ]).lower()
        if query in searchable:
            results.append(skill)

    if not results:
        print(color(f"  No skills found for '{query}'", "yellow"))
        print(f"  Run '{color('skillhub sync', 'cyan')}' to refresh the registry.")
        return

    print(f"\n  {color(str(len(results)) + ' skill(s) found:', 'bold')}\n")
    for skill in results:
        print_skill_card(skill, installed_names)


def cmd_install(args):
    """Install a skill to the local skills directory."""
    registry = load_registry()
    installed = load_installed()

    name = args.name
    skill = None
    for s in registry["skills"]:
        if s["name"] == name:
            skill = s
            break

    if not skill:
        print(color(f"  Skill '{name}' not found in registry.", "red"))
        print(f"  Run '{color('skillhub search ' + name, 'cyan')}' to find similar skills.")
        sys.exit(1)

    # Determine install path
    install_dir = LOCAL_SKILLS_DIR / name
    if install_dir.exists() and not args.force:
        print(color(f"  Skill '{name}' is already installed.", "yellow"))
        print(f"  Use '{color('--force', 'cyan')}' to overwrite.")
        sys.exit(1)

    # Get content
    content = SKILL_TEMPLATES.get(name)
    if not content:
        print(color(f"  No content available for '{name}'.", "red"))
        sys.exit(1)

    # Write skill file
    install_dir.mkdir(parents=True, exist_ok=True)
    skill_file = install_dir / "SKILL.md"
    with open(skill_file, "w") as f:
        f.write(content)

    # Update installed manifest
    installed["skills"][name] = {
        "version": skill["version"],
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "path": str(install_dir),
    }
    save_installed(installed)

    # Update download count
    skill["downloads"] = skill.get("downloads", 0) + 1
    save_registry(registry)

    print(color(f"  ✓ Installed ", "green") + color(name, "bold") + color(f" v{skill['version']}", "dim"))
    print(f"  Location: {color(str(install_dir), 'cyan')}")
    print(f"  Activate: Copy {color(str(skill_file), 'cyan')} to your agent's skills directory")


def cmd_list(args):
    """List installed skills."""
    installed = load_installed()
    skills = installed.get("skills", {})

    if not skills:
        print(color("  No skills installed.", "dim"))
        print(f"  Run '{color('skillhub search <query>', 'cyan')}' to find skills.")
        return

    print(f"\n  {color(str(len(skills)) + ' installed skill(s):', 'bold')}\n")
    for name, meta in sorted(skills.items()):
        ver = color(f"v{meta.get('version', '?')}", "dim")
        path = color(meta.get("path", "?"), "cyan")
        installed_at = meta.get("installed_at", "?")[:10]
        print(f"  {color(name, 'bold')} {ver}")
        print(f"    {path}  {color(installed_at, 'dim')}")
    print()


def cmd_info(args):
    """Show detailed info about a skill."""
    registry = load_registry()
    installed = load_installed()
    installed_names = set(installed.get("skills", {}).keys())

    name = args.name
    skill = None
    for s in registry["skills"]:
        if s["name"] == name:
            skill = s
            break

    if not skill:
        print(color(f"  Skill '{name}' not found.", "red"))
        sys.exit(1)

    print(f"\n  {color(skill['name'], 'bold')} {color('v' + skill.get('version', '?'), 'dim')}")
    print(f"  {'─' * 40}")
    print(f"  {skill.get('description', 'No description')}")
    print()
    print(f"  {color('Author:', 'bold')}  {skill.get('author', 'unknown')}")
    print(f"  {color('License:', 'bold')} {skill.get('license', 'unknown')}")
    print(f"  {color('Tags:', 'bold')}    {', '.join(skill.get('tags', []))}")
    print(f"  {color('Source:', 'bold')}  {skill.get('source', 'unknown')}")
    print(f"  {color('Downloads:', 'bold')} {skill.get('downloads', 0)}")
    status = color("Installed ✓", "green") if name in installed_names else color("Not installed", "dim")
    print(f"  {color('Status:', 'bold')}  {status}")
    print()


def cmd_init(args):
    """Scaffold a new skill."""
    name = args.name
    if not re.match(r'^[a-z][a-z0-9-]+$', name):
        print(color("  Invalid skill name. Use lowercase letters, numbers, and hyphens.", "red"))
        print("  Example: my-skill-name")
        sys.exit(1)

    skill_dir = LOCAL_SKILLS_DIR / name
    if skill_dir.exists() and not args.force:
        print(color(f"  Directory '{skill_dir}' already exists.", "yellow"))
        print(f"  Use '{color('--force', 'cyan')}' to overwrite.")
        sys.exit(1)

    skill_dir.mkdir(parents=True, exist_ok=True)

    author = args.author or "anonymous"
    description = args.description or f"Custom skill: {name}"
    tags = args.tags or []

    content = f'''---
name: {name}
version: 1.0.0
description: {description}
author: {author}
tags: {tags}
license: MIT
---

# {name.replace("-", " ").title()}

{description}

## Instructions

Describe what this agent skill should do here.

## Examples

### Example 1
Input: ...
Output: ...

## Rules
- Rule 1
- Rule 2
'''

    skill_file = skill_dir / "SKILL.md"
    with open(skill_file, "w") as f:
        f.write(content)

    print(color(f"  ✓ Created skill scaffold: ", "green") + color(str(skill_file), "cyan"))
    print(f"  Edit the file to define your skill's behavior.")
    print(f"  Publish with: {color('skillhub publish ' + str(skill_dir), 'cyan')}")


def cmd_publish(args):
    """Publish a skill to the local registry."""
    path = Path(args.path)
    skill_file = path / "SKILL.md" if path.is_dir() else path

    if not skill_file.exists():
        print(color(f"  SKILL.md not found at '{path}'", "red"))
        sys.exit(1)

    # Parse frontmatter
    content = skill_file.read_text()
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
    if not fm_match:
        print(color("  No YAML frontmatter found in SKILL.md", "red"))
        sys.exit(1)

    # Simple frontmatter parsing (no PyYAML dependency)
    fm = {}
    for line in fm_match.group(1).split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if val.startswith("[") and val.endswith("]"):
                val = [v.strip().strip('"').strip("'") for v in val[1:-1].split(",") if v.strip()]
            fm[key] = val

    name = fm.get("name")
    if not name:
        print(color("  Frontmatter must include 'name'", "red"))
        sys.exit(1)

    registry = load_registry()

    # Check if already exists
    existing = None
    for s in registry["skills"]:
        if s["name"] == name:
            existing = s
            break

    entry = {
        "name": name,
        "version": fm.get("version", "1.0.0"),
        "description": fm.get("description", ""),
        "author": fm.get("author", "unknown"),
        "tags": fm.get("tags", []),
        "license": fm.get("license", "MIT"),
        "content": None,
        "source": "local",
        "downloads": 0,
    }

    if existing:
        if not args.force:
            print(color(f"  Skill '{name}' already in registry (v{existing['version']}).", "yellow"))
            print(f"  Use '{color('--force', 'cyan')}' to update.")
            sys.exit(1)
        for i, s in enumerate(registry["skills"]):
            if s["name"] == name:
                registry["skills"][i] = entry
                break
        print(color(f"  ✓ Updated ", "green") + color(name, "bold") + f" to v{entry['version']}")
    else:
        registry["skills"].append(entry)
        print(color(f"  ✓ Published ", "green") + color(name, "bold") + f" v{entry['version']}")

    save_registry(registry)


def cmd_update(args):
    """Update installed skill(s)."""
    registry = load_registry()
    installed = load_installed()
    installed_skills = installed.get("skills", {})

    if args.name:
        names = [args.name]
    else:
        names = list(installed_skills.keys())

    if not names:
        print(color("  No skills installed.", "dim"))
        return

    updated = 0
    for name in names:
        if name not in installed_skills:
            print(color(f"  '{name}' is not installed.", "yellow"))
            continue

        reg_skill = None
        for s in registry["skills"]:
            if s["name"] == name:
                reg_skill = s
                break

        if not reg_skill:
            print(color(f"  '{name}' not found in registry.", "yellow"))
            continue

        current_ver = installed_skills[name].get("version", "0.0.0")
        latest_ver = reg_skill.get("version", "0.0.0")

        if current_ver == latest_ver:
            print(f"  {color(name, 'bold')} is up to date ({color(current_ver, 'dim')})")
            continue

        content = SKILL_TEMPLATES.get(name)
        if content:
            install_dir = LOCAL_SKILLS_DIR / name
            install_dir.mkdir(parents=True, exist_ok=True)
            with open(install_dir / "SKILL.md", "w") as f:
                f.write(content)

        installed_skills[name]["version"] = latest_ver
        installed_skills[name]["updated_at"] = datetime.now(timezone.utc).isoformat()
        updated += 1
        print(color(f"  ✓ Updated ", "green") + color(name, "bold") + f" {current_ver} → {latest_ver}")

    save_installed(installed)
    if updated:
        print(f"\n  {color(str(updated) + ' skill(s) updated.', 'green')}")
    else:
        print(f"\n  All skills are up to date.")


def cmd_remove(args):
    """Remove an installed skill."""
    installed = load_installed()
    name = args.name

    if name not in installed.get("skills", {}):
        print(color(f"  '{name}' is not installed.", "yellow"))
        sys.exit(1)

    meta = installed["skills"].pop(name)
    save_installed(installed)

    # Remove files
    skill_path = Path(meta.get("path", ""))
    if skill_path.exists():
        shutil.rmtree(skill_path)

    print(color(f"  ✓ Removed ", "green") + color(name, "bold"))


def cmd_sync(args):
    """Sync the local registry cache."""
    ensure_dirs()
    registry = load_registry()
    count = len(registry["skills"])
    updated = registry.get("last_updated", "unknown")
    print(color(f"  ✓ Registry synced.", "green"))
    print(f"  {count} skills available. Last updated: {color(updated, 'dim')}")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="skillhub",
        description="Search, install, and share AI agent skills.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              skillhub search testing          Search for testing skills
              skillhub install code-reviewer   Install the code-reviewer skill
              skillhub list                    Show installed skills
              skillhub init my-skill           Create a new skill scaffold
              skillhub publish ./my-skill      Publish skill to registry
        """),
    )
    parser.add_argument("--version", action="version", version=f"skillhub {__version__}")

    sub = parser.add_subparsers(dest="command")

    # search
    p_search = sub.add_parser("search", help="Search for skills")
    p_search.add_argument("query", nargs="+", help="Search query")

    # install
    p_install = sub.add_parser("install", help="Install a skill")
    p_install.add_argument("name", help="Skill name")
    p_install.add_argument("--force", action="store_true", help="Overwrite if exists")

    # list
    sub.add_parser("list", help="List installed skills")

    # info
    p_info = sub.add_parser("info", help="Show skill details")
    p_info.add_argument("name", help="Skill name")

    # init
    p_init = sub.add_parser("init", help="Scaffold a new skill")
    p_init.add_argument("name", help="Skill name (lowercase, hyphens)")
    p_init.add_argument("--author", default="", help="Author name")
    p_init.add_argument("--description", default="", help="Skill description")
    p_init.add_argument("--tags", nargs="*", default=[], help="Tags")
    p_init.add_argument("--force", action="store_true", help="Overwrite if exists")

    # publish
    p_publish = sub.add_parser("publish", help="Publish a skill")
    p_publish.add_argument("path", help="Path to skill directory")
    p_publish.add_argument("--force", action="store_true", help="Overwrite if exists")

    # update
    p_update = sub.add_parser("update", help="Update installed skills")
    p_update.add_argument("name", nargs="?", default=None, help="Skill name (omit for all)")

    # remove
    p_remove = sub.add_parser("remove", help="Remove an installed skill")
    p_remove.add_argument("name", help="Skill name")

    # sync
    sub.add_parser("sync", help="Sync registry cache")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    commands = {
        "search": cmd_search,
        "install": cmd_install,
        "list": cmd_list,
        "info": cmd_info,
        "init": cmd_init,
        "publish": cmd_publish,
        "update": cmd_update,
        "remove": cmd_remove,
        "sync": cmd_sync,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
