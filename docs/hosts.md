# Portable Agent Skills and host setup

The local CLI and browser planner work without an AI host. The six folders under [skills](../skills/) are portable SKILL.md instruction bundles. Copy only reviewed skill folders to an explicitly chosen isolated, trusted project if no collisions exist. Keep the reviewed kit checkout separately accessible; tell the host its exact path when requesting the local CLI. The skill doesn't install external tools, discover projects, modify host settings, run models or create native subagents. Host/provider compatibility remains unverified in actual apps.

| Host/surface | Documented project skill directory | Invocation |
|---|---|---|
| Codex | `.agents/skills/` | explicitly request `$legal-roundtable` |
| Claude Code | `.claude/skills/` | `/legal-roundtable` |
| Cursor / Grok Build Agents Window | `.agents/skills/` or documented `.cursor/skills/` | select legal-roundtable in skill menu |
| Grok Terminal | `.grok/skills/` | select skill |
| Legacy Gemini CLI | `.agents/skills/` documented alias | `/skills list`, then activate legal-roundtable |
| Google Antigravity | `.agents/skills/` | `/legal-roundtable` |
| Other Agent Skills-compatible host | host's documented local/project path | explicitly activate |

Claude Desktop chat differs from Claude Code; this toolkit does not supply a legal MCP server or desktop extension. No provider API support, native role package or verified host-specific plugin is claimed. Use local CLI and reviewed snapshots instead. Google directs new Gemini CLI users to Antigravity, so choose your actual installed surface. Current Cursor documentation redirects to Grok Build; confirm version-dependent paths. Do not copy into global settings or overwrite existing project instructions. Existing project authorization boundaries remain primary.

Manual test: open a fresh synthetic workspace, confirm skill discovery and invoke planning only, inspect scope and budget, then separately authorize a small independent-review test in the host only if it exposes and constrains actual reviewers. If it cannot independently dispatch under appropriate restrictions, state single-review/incomplete coverage. Never simulate responses, fall back to paid models or pass client/privileged information to the host.

Official docs: [Agent Skills](https://agentskills.io/specification), [Claude Code skills](https://code.claude.com/docs/en/skills), [Grok Build skills](https://docs.grok.com/build/agents-window/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/), [Antigravity skills](https://antigravity.google/docs/skills/).
