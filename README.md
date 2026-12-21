# Legal Roundtable

**Local-first legal research, drafting, citation review and academic defense toolkit.**

Version 0.1.0 · MIT · Python 3.11+ · 45 role definitions · six portable Agent Skills · five-language local planner · no third-party Python packages.

**Not a lawyer or a legal advice service.** The kit helps qualified lawyers, researchers and students structure evidence and review. It does not independently authenticate citations, determine current law, predict a case, provide final advice, file documents, contact clients, publish articles, fabricate academic results or replace human judgment. Every proposed draft requires review by qualified counsel in the applicable jurisdiction; academic work also requires compliance with institution policy.

[فارسی](docs/guide.fa.md) · [English](docs/guide.en.md) · [العربية](docs/guide.ar.md) · [简体中文](docs/guide.zh-CN.md) · [हिन्दी](docs/guide.hi.md)

## What it does

- Plans independent reviews across seven teams: intake/jurisdiction and primary-source research, legal documents/contracts, disputes/procedure, legal specialties, ethics/privacy/privilege, legal articles/magazines, and academic research/thesis defense/moot court.
- Keeps all roles enabled and planned by default, with explicit allowlist, disable list and budget guidance. A planned role is not an actual response.
- Checks **supplied** scope, source registry, date/authority assertions, citations/pinpoints, primary-source support, contradictions, adverse treatment, draft status and separately recorded role opinions. Returns HOLD for gaps, or REVIEW_REQUIRED for complete metadata. Neither is legal approval.
- Generates safe JSON/Markdown review reports and a local five-locale HTML roster workspace with RTL Persian/Arabic, role search, selection and policy download. The viewer makes no model calls.
- Includes configurable jurisdiction registries with official reference destinations for Iran, EU, England/Wales and US federal law, plus a fictional training registry. Registry listings are not a live legal corpus or proof of source accessibility, authority or completeness.
- Includes fictional contract, article, litigation and academic defense fixtures. All sample laws, responses, counts/claims are explicitly synthetic, not evidence.

## Start here

Use Python 3.11+ from the reviewed checkout. No installation or network access needed.

```sh
# Plan all 45 roles (no execution)
python3 -B legal-roundtable.py plan

# View a synthetic contract review; exit 0 means metadata REVIEW_REQUIRED, not legal approval
python3 -B legal-roundtable.py report --input examples/contract.json --format markdown

# View an intentionally unresolved fictional litigation report (exit 10 HOLD)
python3 -B legal-roundtable.py validate --input examples/litigation.json

# Create a new local HTML planner; open this file in your browser
python3 -B legal-roundtable.py ui --output legal-planner.html

# Export a policy from UI, then use the downloaded file
python3 -B legal-roundtable.py plan --input legal-roundtable-policy.json
```

The output command refuses existing files and redirecting paths; use a new owner-approved private location outside shared repositories for real sanitized outputs. A local report may be written explicitly with `report ... --output /approved/new-report.md`. The CLI reads explicit JSON paths or stdin only; it does not discover project files. The data classification is a user assertion, not a DLP guarantee: **do not input client or privileged information, identifiers, confidential documents, credentials or private source**. The default tool does not store data or send it to any service. Keep sanitized output local unless separately reviewed and approved for sharing.

## Use with an existing AI host

The included [portable skills](skills/) describe a review workflow; use the host's native independent reviewers only when separately approved, actually available and tool restrictions are verified. Follow [host setup](docs/hosts.md) for Codex, Claude Code, Cursor/Grok, legacy Gemini CLI and Antigravity. The CLI itself never dispatches agents, calls external APIs, opens MCP connections or launches a provider. No provider integration or certified real-host compatibility is claimed in v0.1.0.

## Evidence model

Read the [schema and gates](docs/evidence.md), [source registry notes](docs/sources.md), [academic defense guide](docs/academic.md) and [privacy and security policy](SECURITY.md). Cite the authoritative original text with pinpoint, jurisdiction, forum, applicable date and verification provenance. Never infer current validity or binding force from a public URL. A human reviewer must independently check any assertion that a citation exists, supports a claim, is current and has no known adverse treatment.

## Verify

```sh
python3 -B -m unittest discover -s tests
# Optional local Chrome/Chromium synthetic GUI smoke; exit 3 = not verified if unavailable
python3 -B tests/browser_ui_smoke.py
```

Tests exercise synthetic schema, budget planning, incomplete coverage, source/date/adverse/contradiction gates, privacy refusal and local output. CI is configured; execution on remote runners and real host compatibility are not claimed until verified.

Based on the workflow ideas and local-first patterns of [Agent Roundtable](https://github.com/amirrezaardebili/agent-roundtable) (MIT). See [NOTICE](NOTICE) and [LICENSE](LICENSE).
