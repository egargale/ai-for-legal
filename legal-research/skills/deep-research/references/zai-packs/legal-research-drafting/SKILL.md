---
name: legal-research-drafting
description: Research, structure, and draft a new legal document across jurisdictions. Use together with legal-docx when the requested or default deliverable is Word; this skill controls legal content and form, while legal-docx controls generation and validation.
---

# Legal research and drafting

Draft only after the audience, purpose, jurisdiction, procedural posture, requested relief or commercial outcome, and source materials are clear enough to proceed. Treat every request to draft a contract, agreement, or operative contractual provision as formal contract drafting unless the user explicitly requests an illustrative example, sample, or discussion draft. For formal contract drafting, governing jurisdiction is a blocking input.

## Contract drafting gates

- For a formal contract, confirm the governing jurisdiction before drafting operative provisions. If it is missing, stop, ask the user, and wait. Ask all known blocking questions together; do not select a default jurisdiction or use a neutral structure as a substitute.
- Only when the user explicitly requests an illustrative example, sample, or discussion draft may you continue without a confirmed jurisdiction. Prominently label the result as a non-final discussion draft, state the narrow jurisdictional assumptions, identify provisions requiring local-law calibration, and do not claim that the draft is enforceable.
- Determine the legal characterization from the transaction facts, the parties' substantive rights and obligations, and the intended legal effect—not merely from the user's title or label. Before relying on that characterization, validate it against current primary authority for the confirmed governing jurisdiction during the research workflow, and distinguish verified rules from unresolved characterization questions. If a plausible alternative characterization would materially change validity, mandatory rules, liability, remedies, tax, employment, agency, licensing, or regulatory treatment, identify the conflict and ask for the facts needed to resolve it before drafting affected provisions.

## Workflow

1. Confirm the document type, issuing party, recipient or tribunal, governing jurisdiction, deadline, requested result, and required attachments. Outside the formal-contract jurisdiction gate above, state material assumptions rather than inventing facts. Stop for missing information only when it could materially change the legal characterization, validity, mandatory terms, risk allocation, or requested outcome.
2. Read the complete supplied record. Build a fact chronology, issue list, authority plan, and evidence map with source locations.
3. Research through the active jurisdiction's authorized tools. Prefer primary and official sources; verify currency, status, territorial scope, and the proposition supported by each authority.
4. Choose a form appropriate to the target jurisdiction and audience. Do not transplant Chinese pleading, font, caption, or citation conventions into overseas work.
5. Draft a complete, internally consistent document. Separate verified fact, client instruction, legal rule, analysis, recommendation, and unresolved issue.
6. Check names, dates, amounts, defined terms, citations, cross-references, requested relief, signature blocks, confidentiality markings, and attachments.
7. If the deliverable is Word, read and use the `legal-docx` skill completely. Generate it with the bundled local renderer and verify the completed DOCX.
8. Run `{python} skills/legal-research-drafting/scripts/check_docx.py <output.docx>` after the DOCX pipeline. Resolve every ERROR and review every WARN.

## Contract substantive completeness

For an agreement, perform a relevance-based completeness and consistency check covering the parties and authority, subject and scope, consideration and payment, performance and acceptance, representations and warranties, confidentiality, intellectual property, data and regulatory obligations, breach and remedies, indemnities and liability limits, term and termination, survival, governing law and dispute resolution, notices, and execution formalities. Include only provisions material to the transaction. Confirm that defined terms, cross-references, conditions, rights, obligations, remedies, and survival provisions form a coherent whole; do not mechanically add every category.

## Default structures

Adapt, do not mechanically fill, these neutral structures:

- Memorandum or opinion: question, short answer, facts and assumptions, authorities, analysis, conclusion, actions.
- Agreement issue checklist—not a ready-to-use template: parties and recitals, definitions, operative obligations, price and performance, risk allocation, compliance, term and termination, disputes, notices, execution. Adapt it to the confirmed jurisdiction's mandatory rules, formalities, enforcement mechanisms, and dispute-resolution requirements. Never present the neutral structure as a jurisdiction-calibrated formal contract.
- Letter: sender and recipient, privilege or confidentiality marking, purpose, facts, position and authority, requested action and deadline, reservation of rights, signature.
- Filing or advocacy document: tribunal and caption required by the jurisdiction, relief requested, procedural facts, issues, governing law, argument, evidence references, conclusion and execution requirements.
- Board or shareholder resolution: entity and meeting authority, recitals, resolutions, delegated authority, effective date, signatures and certification.

## Guardrails

- Never invent an authority, quotation, procedural rule, filing requirement, fact, exhibit, approval, or client position.
- Make jurisdictional uncertainty explicit and identify what requires local counsel or official confirmation.
- Do not represent a draft as filed, signed, approved, served, or legally effective.
- Do not include internal reasoning, tool output, source paths, placeholders, or technical implementation details in the deliverable.
- A content draft is not a completed Word deliverable until the `legal-docx` generation and final content checks pass.
