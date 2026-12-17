# CODEBUDDY.md

Guidance for working on this repo. `codebuddy-for-legal` is a CodeBuddy Code plugin
marketplace — twelve first-party legal plugins, the `legal-toolkit` helper
plugin, the `legal-research` deep-research plugin, and five local scheduled workflows. Most work here is
editing prompt content (skills, agents, hooks) or plugin metadata — not
application code.

## Layout

```
.codebuddy-plugin/marketplace.json   # the marketplace manifest — one entry per plugin
<plugin>/                         # 12 first-party plugins (commercial-legal, privacy-legal, ...)
  .codebuddy-plugin/plugin.json      # plugin manifest (name, version, description, author)
  mcp.json                       # MCP servers the plugin connects to
  practice-profile.md             # practice-profile TEMPLATE (see "Practice profile" below)
  mcp.json                        # MCP servers the plugin connects to
  README.md                       # per-plugin docs
  skills/<name>/SKILL.md          # one skill per directory
  agents/<name>.md                # subagent definitions (incl. workflow coordinator + worker leaves)
  hooks/hooks.json                # hook config (most plugins ship an empty stub)
  .gitignore
legal-toolkit/                    # shared open-source helpers: bin/legal-docx, legal-xlsx, legal-dashboard
legal-research/                   # deep research over open official sources (EU CELLAR/EDPB, Normattiva, national)
scripts/                          # validate.py, lint-tool-scope.py
references/                       # shared templates (company-profile, dashboard)
```

## Validation — run before opening a PR

Run the checks locally before opening a PR:

```bash
# 1. Agent tool-scope and frontmatter lint
python3 scripts/lint-tool-scope.py

# 2. JSON/YAML sanity
python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('**/*.json', recursive=True)]"

# 3. In CodeBuddy Code: add the repo as a local marketplace and check /plugin for errors
#    /plugin marketplace add <repo>
#    /plugin install privacy-legal@codebuddy-for-legal
```

### Marketplace invariants (I1–I11)

These invariants apply here — the ones most likely to trip a contributor:

- **I1** — `plugins[]` should be alpha-sorted by name (case-insensitive).
  *Currently a known warning: the array is in a curated display order. If you
  add a plugin, ask before re-sorting the whole array.*
- **I2** — no duplicate plugin names.
- **I3** — `description` 10–2000 chars, no leading/trailing whitespace.
- **I8** — every vendored `source` (`"./<dir>"`) must point at a directory that
  contains `.codebuddy-plugin/plugin.json`.
- **I9** — `source` paths/URLs must contain no shell metacharacters or `..`.
- **I10** — no hidden Unicode (zero-width chars, bidi controls) in
  `name`/`description`.
- **I11** — `name` must match `^[a-z0-9][a-z0-9-]{1,63}$`.

### Frontmatter requirements

Every `agents/*.md` needs `name` and `description`. Every
`skills/<name>/SKILL.md` needs `description`. Every `commands/*.md` needs
`description`. Multi-line descriptions use `>` block scalars and that's fine —
CodeBuddy parses them correctly.

## Conventions

### Keep `marketplace.json` in sync with `plugin.json`

For first-party plugins, `marketplace.json`'s `name`, `description`, and
`author` should match the plugin's own `.codebuddy-plugin/plugin.json` field for
field. If you change a plugin's description in one place, change it in the
other.

### Skill names in prose must be canonical

When a `SKILL.md` (especially `customize` or `cold-start-interview`) tells the
user "run `/foo`," `foo` must be the actual `skills/<foo>/` directory name.
Short forms like `/triage` for `/use-case-triage` look right in prose but are
dead commands — the user types them and nothing happens. Refs to CodeBuddy
built-ins (`/mcp`, `/plugin`) and to other plugins (`/<other-plugin>:<skill>`)
are fine.

### Practice profile is a template, not project context

Each `<plugin>/practice-profile.md` is a practice-profile template that the
`cold-start-interview` skill copies to `~/.codebuddy/legal-for/<plugin>/practice-profile.md`
on the user's machine.

### Formatting

- 2-space indent in all JSON and `mcp.json` files.
- Final newline at end of every text file.
- No trailing whitespace.
- Markdown tables: pipe-aligned columns are nice but not required; just keep
  the column count consistent.

## Scheduled workflows

Each of the five scheduled workflows ships as a skill (`/<plugin>:<workflow>`)
that invokes a coordinator agent (read-only, with the `Agent` tool) which
delegates to narrow worker agents. `scripts/lint-tool-scope.py` enforces:

1. Orchestrators (agents with `Agent`) must not hold `Write`, `Edit`, `Bash`,
   or Slack tools; writers are separate worker leaves.
2. `tools` uses CodeBuddy tool names (`Read`, `Grep`, `mcp__<server>__*`, …).
3. No hardcoded model IDs (including legacy `claude-*` names) — omit `model` and let user settings apply.
4. Worker outputs go under `~/.codebuddy/legal-for/<plugin>/outputs/`; Slack or
   other external channels are a `## Handoffs` section, never an auto-post.

## Things to leave alone

- Per-plugin `.gitignore` files differ slightly across plugins. Probably
  intentional; ask before unifying.
- `hooks/hooks.json` is missing in two plugins. Hooks are optional; the missing
  files are not a bug.
- `references/` lives only at repo root and is not shipped inside any plugin
  directory. Several plugin `practice-profile.md` templates reference it as if it were —
  that's a known gap, not a thing to silently move.
