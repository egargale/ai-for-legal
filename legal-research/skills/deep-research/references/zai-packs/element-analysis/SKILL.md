---
name: element-analysis
description: Break a legal claim, defense, or test into its required elements, map the authority and facts to each element, and surface what is missing to satisfy it. The gap list is the primary output. Use when the question is whether a claim or defense is made out, or what would be needed to prove or defeat it.
---

# Element analysis

Decompose a claim, defense, or legal test into the elements it requires, then check each element against the available authority and facts. The goal is not a yes/no verdict — it is an honest map of what is established and what is missing.

## Method

1. **State the rule and its source.** Identify the claim/defense/test and where its elements come from (statute, regulation, or controlling case). If you have not verified the element list against a retrieved or user-supplied source, identify the retrieval gap and do not supply the elements from model memory.
2. **Break it into numbered elements.** One row per element; do not merge or drop elements to reach a tidier conclusion.
3. **Map to each element:** the authority that supplies it (with provenance tag), the facts that support it, and any authority or facts cutting against it. Quote operative language only when you have the source text.
4. **Mark each element's status:** satisfied / not satisfied / indeterminate-on-this-record — with the reason.
5. **Output the gap list first.** The most useful result is "to make out X you still need: … (this element unproven, that authority unverified, this fact unknown)." Lead with it.

## Discipline

- **Never conclude the claim is made out — or defeated — while any element is indeterminate.** Say which elements are open and what would close them.
- Do not state an element's standard more broadly than its source supports. If the formulation is jurisdiction- or date-sensitive, treat it as a currency item: verify the controlling test rather than stating one from memory.
- Do not invent an element, a supporting authority, or a fact to fill a row. An empty row is information.
