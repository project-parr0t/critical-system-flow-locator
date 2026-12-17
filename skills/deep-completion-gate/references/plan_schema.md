# Hierarchical Plan Schema (`Goal -> Step -> Sub-step`)

Use this schema to structure plans so global objectives govern concrete implementation and Stage 2 adversarial audits gate completion across every Step.

## Schema Definition

```yaml
goal:
  summary: "<User-facing end outcome across the whole request>"
  acceptance_bar: "<What must hold true in real usage, beyond mechanical pass>"
  status: pending | in_progress | blocked | done

steps:
  - id: step_1
    title: "<Global outcome milestone (what improves for the user)>"
    domain: code_logic | ui_visual | content_copy | data_deploy | mixed
    outcome_criteria: "<Observable proof that this Step actually solved the problem>"
    status: pending | in_progress | done | failed   # 'done' ONLY when all 5 sub_steps are pass/na
    sub_steps:
      - phase: discover
        status: pending | in_progress | pass | rejected_rework | na
        action: "<Check native APIs/components, persisted state migration, root cause>"
        evidence: "<Observed symbols, schema diff, or justification if na>"

      - phase: implement
        status: pending | in_progress | pass | rejected_rework | na
        action: "<Implement change; use pilot + blind rewrite if bulk-remediating>"
        evidence: "<Modified modules/assets; pilot outcome before full scale>"

      - phase: verify_mechanical   # Stage 1 (prerequisite only — NOT done)
        status: pending | in_progress | pass | rejected_rework | na
        action: "<Run compiler, linters, schema validators, unit tests, deploy parity>"
        evidence: "<Exact command outputs and zero-error counts>"

      - phase: audit_adversarial   # Stage 2 (real-world quality gate)
        status: pending | in_progress | pass | rejected_rework | na
        action: "<Apply domain rubric from domain_audits.md without cherry-picking>"
        evidence: "<Random sample / rendered preview / full matrix findings>"
        rework_reason: "<Required if rejected_rework: structural cause + fix approach>"

      - phase: report_evidence     # Stage 3 (truthful completion summary)
        status: pending | in_progress | pass | rejected_rework | na
        action: "<Compile Stage 1 metrics + Stage 2 real samples + residual limits>"
        evidence: "<User-facing evidence summary>"
```

## Anti-Drift & Rework Rules

1. **Single-Phase Lock**: Never skip `audit_adversarial` when `verify_mechanical` passes cleanly. Mechanical checks confirm structural validity; adversarial audits confirm user-level quality.
2. **Pilot-Before-Scale Rule (Bulk Operations)**:
   When updating `N >= 15` generated/authored artifacts (copy entries, UI templates, migrations):
   - Run a small pilot (`2–5` representative groups/items) through `implement` + `verify_mechanical` + `audit_adversarial` FIRST.
   - Only scale to `N` after the pilot passes `audit_adversarial` without systemic artifacts (e.g., template repetition, clipped phrasing, layout overflow).
3. **Blind-Rewrite Rule (Systemic Copy/Design Defects)**:
   If `audit_adversarial` rejects output for "robotic structure", "stale style", or "formulaic repetition", **do NOT ask an AI or script to "shorten/tweak the bad draft"**. Hide the defective draft, supply only **role/intent + scenario + constraint + 2–3 golden human anchors**, and regenerate fresh.
4. **Root-Cause Escalation on Rework**:
   If `audit_adversarial` hits `rejected_rework` more than once on the same Step, examine whether the upstream generator, prompt, component API, or test harness itself is missing an invariant—fix the mechanism before retrying.

---

## Worked Example (Project-Agnostic): Billing Notification Redesign & Copy Cleanup

```yaml
goal:
  summary: "Replace generic developer-written billing alerts with native-styled banners and natural concise copy."
  acceptance_bar: "Alert banners reuse the app's design-system toast/card tokens, render cleanly on mobile & desktop, and pass blind human readability across random locale samples."
  status: in_progress

steps:
  - id: step_1
    title: "Adopt native alert banner component with verified visual parity"
    domain: ui_visual
    outcome_criteria: "Banner uses design-system tokens and renders cleanly at both breakpoints without clipping."
    status: done
    sub_steps:
      - phase: discover
        status: pass
        action: "Audit existing design-system AlertBanner API vs custom inline CSS box."
        evidence: "Found native AlertBanner component supports warning/danger variants and leading icons."
      - phase: implement
        status: pass
        action: "Migrate inline HTML alert to AlertBanner with responsive padding."
        evidence: "Updated NotificationContainer; zero custom hex colors."
      - phase: verify_mechanical
        status: pass
        action: "Run TypeScript build, component unit tests, and CSS lint."
        evidence: "tsc 0 errors; 14/14 unit tests pass."
      - phase: audit_adversarial
        status: pass
        action: "Capture rendered screenshots at 1440px and 375px across long CJK/EN strings."
        evidence: "Inspected rendered PNGs: zero text truncation, badge alignment intact, visual tone matches app."
      - phase: report_evidence
        status: pass
        action: "Report test output alongside mobile/desktop rendered screenshots."
        evidence: "Included screenshot comparison and breakpoint notes."

  - id: step_2
    title: "Rewrite 120 billing/error copy strings into natural user-facing language"
    domain: content_copy
    outcome_criteria: "100% pass length/placeholder checks AND <=10% template repetition in uncherry-picked 20-key audit."
    status: in_progress
    sub_steps:
      - phase: discover
        status: pass
        action: "Sample 20 existing keys; diagnose why users flagged them as stiff."
        evidence: "17/20 follow '[System action] failed because [technical code]. Please try again.'"
      - phase: implement
        status: pass
        action: "Hide old drafts; run blind rewrite pilot on 10 keys using 3 user-written anchors + intent metadata."
        evidence: "Pilot yielded 10 natural 1-sentence prompts; scaled cleanly to all 120 keys."
      - phase: verify_mechanical
        status: pass
        action: "Validate placeholders, charset, max width, and locale parity."
        evidence: "0 validator issues across 120 keys."
      - phase: audit_adversarial
        status: rejected_rework
        action: "Draw fixed-seed random 20-key sample and inspect in realistic checkout flow."
        evidence: "6/20 still started with 'Action required:'; phrasing felt repetitive."
        rework_reason: "Generator overused prefix pattern; add diversity constraint + loop back to implement."
      - phase: report_evidence
        status: pending
        action: "Pending rework pass before declaring Goal complete."
```
