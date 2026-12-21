# English quick guide

Legal Roundtable plans research, legal drafting, publication and thesis/defense review; it is not a lawyer or a legal advice service. The local program uses Python 3.11+ without extra packages, keys or network calls. Only use synthetic or expressly approved public-sanitized material; never supply client identities, privileged matter or private files.

1. From the reviewed checkout, create a **new** HTML planner with `python3 -B legal-roundtable.py ui --output legal-planner.html`. Open it locally, search/select reviewers and set the call budget. The default plans all roles, not actual execution. Download policy JSON.
2. Preview offline: `python3 -B legal-roundtable.py plan --input legal-roundtable-policy.json`. If a host is used, approve independent roles separately and verify their actual permissions/results; no automatic model/provider calls.
3. Review the fictional contract: `python3 -B legal-roundtable.py report --input examples/contract.json --format markdown`. For an unresolved example, `python3 -B legal-roundtable.py validate --input examples/litigation.json` returns HOLD.
4. For a sanitized matter, follow [schema](evidence.md): jurisdiction, forum, governing law, event/as-of date and calendar, purpose/audience, source locator and pinpoint, verified status, claims and contrary authorities. Unknown matters HOLD. The tool checks supplied metadata, not current law or source authenticity.
5. Every output is DRAFT and needs a qualified lawyer in the applicable jurisdiction; academic work also needs institutional integrity/supervisor review. No automatic filing, client contact or publication.

[Fictional examples](../examples/) · [Host setup](hosts.md) · [Official sources](sources.md) · [Academic defense](academic.md).
