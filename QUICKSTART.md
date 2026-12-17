# Quick Start

**60 seconds.** This gets you to using your plugins.

## Install in CodeBuddy Code

1. **Open CodeBuddy Code** in your terminal.

2. **Add the marketplace.** In CodeBuddy Code, type `/plugin marketplace add ` (with a space at the end), then **drag the unzipped `codebuddy-for-legal` folder onto the terminal window** — it'll fill in the path. Then press Enter.

   (Or type the full path: `/plugin marketplace add /Users/you/Desktop/codebuddy-for-legal`)

3. **Install your plugin and the shared toolkit.** Pick the one that matches your work from the table below, then:
   ```
   /plugin install privacy-legal@codebuddy-for-legal
   /plugin install legal-toolkit@codebuddy-for-legal
   ```

4. **Reload.** Run `/reload-plugins` (or restart CodeBuddy Code). This step is not optional — the plugin isn't live until it reloads.

5. **Run setup.** Takes 2 minutes (quick start) or 10-15 minutes (full).
   ```
   /privacy-legal:cold-start-interview
   ```

6. **Connect a research tool (optional).** Where a plugin lists a research MCP (for example CourtListener in `litigation-legal`), authorize it with `/mcp`; you'll also be prompted the first time a skill needs it. Without one, citations from model knowledge alone are flagged `[verify]`. For open official sources with no connector or API key, install `legal-research` and run `/legal-research:deep-research`.

## Install user-scoped, not project-scoped

When you run `/plugin install`, you may be asked whether to install for this project only or for all projects (user scope). **Pick user scope** (it is the default).

It's counterintuitive: project scope feels safer. But project scope blocks the plugin from reading files outside the project folder — your outlines in Downloads, your contract in Documents, your client file in Dropbox. Most skills need to read your files. User scope doesn't give the plugin any extra access to your files — the plugin can only read files you explicitly point it at or that are in the current directory. It just means the plugin works from any folder instead of one.

If you already installed project-scoped and want to switch: `/plugin uninstall <plugin>`, then `/plugin install <plugin>@codebuddy-for-legal` from your home directory.

## Which plugin is for me?

| You are a… | Install… | First command |
|---|---|---|
| Privacy lawyer / DPO | `privacy-legal` | `/privacy-legal:use-case-triage` |
| Commercial / contracts lawyer | `commercial-legal` | `/commercial-legal:review` |
| Corporate / M&A lawyer | `corporate-legal` | `/corporate-legal:diligence-issue-extraction` |
| Employment lawyer / HR counsel | `employment-legal` | `/employment-legal:wage-hour-qa` |
| Product counsel | `product-legal` | `/product-legal:is-this-a-problem` |
| IP lawyer / patent agent | `ip-legal` | `/ip-legal:clearance` |
| Litigator (in-house or firm) | `litigation-legal` | `/litigation-legal:matter-intake` |
| Regulatory / compliance counsel | `regulatory-legal` | `/regulatory-legal:reg-feed-watcher` |
| AI governance lead | `ai-governance-legal` | `/ai-governance-legal:use-case-triage` |
| Clinic supervisor (law school) | `legal-clinic` | `/legal-clinic:cold-start-interview` |
| Law student | `law-student` | `/law-student:cold-start-interview` |
| Legal ops / looking for skills | `legal-builder-hub` | `/legal-builder-hub:registry-browser` |

## What you're installing

Each plugin learns your playbook through a setup interview, writes it to a practice profile file (`~/.codebuddy/legal-for/<plugin>/practice-profile.md`), and every skill reads from it. The profile is yours — edit it, re-run setup, or tell a skill to update it.

The shared `legal-toolkit` plugin puts open-source document helpers on PATH: `legal-docx` (tracked-changes `.docx` redlines), `legal-xlsx` (`.xlsx` workbooks), and `legal-dashboard` (self-contained HTML dashboards). Install their Python dependencies once: `pip install python-docx openpyxl lxml`.

**Every output is a draft for attorney review.** The plugins flag what they're unsure about, mark citations by source, and gate anything irreversible. A lawyer reviews, verifies, and takes responsibility. They make that review faster; they don't replace it.

## What's in the box

12 practice-area plugins, the `legal-toolkit` helper plugin, the `legal-research` deep-research plugin, 5 local scheduled workflows, 18 connectors. The full reference is in [README.md](README.md).

## Stuck?

- **"Command not found"** after install → you forgot step 4. Run `/reload-plugins` or restart CodeBuddy Code.
- **"Run setup first"** → run `/<plugin>:cold-start-interview` before any other command.
- **Citations flagged `[verify]`** → connect a research tool (step 6) or run `/legal-research:deep-research`. Without one, every cite is from training data, not a current database.
- **"I can't read [file]"** → most often this means the plugin is project-scoped and the file is outside the project folder. See "Install user-scoped, not project-scoped" above — reinstall user-scoped or move the file into the project folder.
- **`legal-docx` / `legal-xlsx` fails to import** → run `pip install python-docx openpyxl lxml`.
- **The plugin doesn't do X** → run `/legal-builder-hub:related-skills-surfacer` to find a better match, or check the plugin's README for "What this plugin does not do."
