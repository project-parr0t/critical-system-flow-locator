---
name: deep-completion-gate
description: >-
  Enforces a generalized hierarchical Goal -> Step -> Sub-step planning and
  verification schema with mandatory 3-stage completion gates (Stage 1:
  mechanical build/lint/schema pass; Stage 2: adversarial real-sample quality
  audit; Stage 3: evidence-based completion report) AND Mandatory Rule-Locking
  Protocol. Use whenever planning, implementing, modifying rules, or declaring
  completion on multi-step tasks across any project, to prevent marking tasks
  done right after Stage 1 alone or relying on conversation memory for invariants.
---

# Deep Completion Gate

A task is **NOT done** when it merely builds, passes automated lint/schema rules, or runs cleanly on a single happy-path test. Those checks prove **Stage 1 eligibility only**—never real-world quality or true completion.

## Core Prohibitions

- **Never equate Stage 1 with completion**: Build = 0 errors, length/regex lint = 0 issues, schema = valid, or "window opens" MUST NEVER be reported as "completed" or "quality improved".
- **Never distort, shrink, or partially execute user instructions**: Always fulfill 100% of the user's requested scope without silently substituting a narrow sample, skim, or partial checklist. Never declare completion while any requested scope remains unexecuted; if any part is genuinely impossible or blocked, explicitly report the exact omitted scope and concrete reason instead of pretending it was done.
- **Never write flat file-by-file checklists as top-level steps**: Top-level steps MUST represent user-visible, outcome-level goals in the hierarchy below.
- **Never patch symptoms repeatedly**: When a Stage 2 audit exposes a systemic defect, halt single-item hotfixes, diagnose why the pipeline allowed it, and rework the generation/implementation method.
- **Mandatory Rule-Locking Protocol**: Whenever the user points out ANY defect class, prohibition, or quality invariant, you MUST immediately lock it in before moving on — NEVER rely on conversation memory across turns, compactions, or sessions:
  1. **Persist in canonical rules**: Record the invariant in the project's canonical rules document/skill.
  2. **Encode an executable gate**: Add a deterministic automated check inside the project's unified mandatory verification runner so that any future regression fails RED automatically.
  3. **Require unified runner exit 0**: Never declare completion or deploy until the unified mandatory verification runner passes all checks cleanly after the final edit.

## Hierarchical Completion Schema (`Goal -> Step -> Sub-step`)

Every non-trivial plan MUST instantiate this hierarchy:

- **`goal`** (Global Objective): What the end user experiences when everything succeeds + concrete rejection criteria.
- **`steps[]`** (Global Outcome Milestones): Coherent functional or experiential outcomes (e.g., `"Deliver natural localized dialogue"`, `"Ship native-styled inspector UI"`), NOT `"Edit Foo.ext"`.
- **`sub_steps[]`** (5 Mandatory Lifecycle Phases per Step):
  1. `discover` — Inspect existing platform/framework native components for reuse, verify backward compatibility with persisted state/schemas, and pinpoint true root causes.
  2. `implement` — Execute the change. For bulk authored/generated text or assets with systemic flaws, prefer **blind rewrite from intent + golden anchor examples** (validated via a **small pilot** first) over trimming bad drafts.
  3. `verify_mechanical` (**Stage 1 Gate**) — Run compilation, linters, type/schema checks, unit tests, and artifact parity. *Grants entry to Stage 2 only.*
  4. `audit_adversarial` (**Stage 2 Gate**) — Inspect uncherry-picked real outputs in actual usage context (see domain rubrics). If structural defects remain, set status to `rejected_rework`, record `rework_reason`, and loop back to `implement`.
  5. `report_evidence` (**Stage 3 Gate**) — Present objective completion proof: Stage 1 counts + Stage 2 real samples/visuals/matrix results + honest residual risks.

## Strict State Promotion Rules

1. **Sub-step states**: `pending` → `in_progress` → (`pass` | `rejected_rework` | `na`).
   - `na` requires an explicit one-line justification in `evidence`.
   - `rejected_rework` blocks Step promotion and forces a loop back to `implement` -> `verify_mechanical` -> `audit_adversarial`.
2. **Step promotion**: A `Step` moves to `done` ONLY when all 5 child `sub_steps` are `pass` (or justified `na`).
3. **Goal promotion**: The global `Goal` may be declared complete ONLY when every `Step` is `done` and cross-step integration is verified.

## References (Progressive Disclosure)

- Full formal YAML/JSON schema, state machine, pilot-before-scale protocol, and worked example: [plan_schema.md](./references/plan_schema.md)
- Stage 2 adversarial audit rubrics & rejection triggers by domain (Code/Logic, UI/Visual, Content/Localization, Data/Deploy): [domain_audits.md](./references/domain_audits.md)
