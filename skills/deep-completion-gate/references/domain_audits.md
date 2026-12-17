# Stage 2 Adversarial Audit Rubrics by Domain

Use the matching domain rubric during every `audit_adversarial` sub-step. A Step fails `audit_adversarial` (`rejected_rework`) if **any** rejection trigger fires.

---

## 1. Code, Logic & State Migrations

**Required Audit**:
- **Full Combination Matrix**: Enumerate `variants x preconditions x attachments/state x outcome`. Do not rely on testing 1–2 common branches.
- **Boundary & Container Limits**: Check fixed array/UI caps (e.g., max rows per page/tab), numeric clamps, empty/null states, and tie-breakers.
- **Backward Compatibility**: Verify how persisted state/saves created *before* your change behave on load (index order changes, renamed keys, missing fields, upgrade hooks).
- **Hook / Contract Parity**: When wrapping or intercepting external/platform functions, verify exact method names, arity, and parameter names.

**Rejection Triggers**:
- Any reachable invalid state maps to the wrong user-facing category/error.
- Data structure or UI tree change alters serialization/traversal order without a migration path.
- Happy-path works, while negative, missing-data, or concurrent-edit path fails silently.

---

## 2. UI, Visuals & Assets

**Required Audit**:
- **Reuse First**: Confirm during `discover` whether the host framework/platform already provides a standard container, chrome, icon, or widget before building custom visuals.
- **In-Context Composite Inspection**: View the new/updated UI rendered (or composited to scale) over an actual application screen—not isolated or purely in code.
- **Layout Stress**: Test shortest/longest localized labels, optional elements hidden vs shown, and dynamic resize states.

**Rejection Triggers**:
- Custom flat boxes or jarring mismatched visual style when native/platform widgets or matching assets are expected.
- Unintended text clipping, wrapping collisions, misaligned sockets/icons, or un-trimmed background/color fringes.
- Hardcoded colors/fonts/spacing that violate the surrounding screen's hierarchy or contrast.

---

## 3. Content, Copy, Dialogue & Localization

**Required Audit**:
- **No Unapproved Filters or Heuristics**: Confirm the pipeline did not arbitrarily introduce unrequested length thresholds, keyword exclusions, or heuristic hint injectors without explicit user approval.
- **Verified Speaker Provenance Only**: Confirm speaker/register metadata comes strictly from code/IL/dialogue-graph bindings—never from unanchored substring heuristics on keys or prose (`if alias in text`).
- **Full-Scene Continuity**: Verify sequential scenes (`*.1..N`, paired turns) include all adjacent siblings in order (even short lines `< 14` chars) without mid-scene gaps.
- **Automated Register-Shift Gate**: Scan all batch edits across *every* category for Korean speech-level shifts (`하십시오체` ↔ `해요체` ↔ `반말`) and consecutive-line predicate repetition against neighboring untouched lines.
- **Fixed-Seed Uncherry-Picked Sampling**: After `verify_mechanical` passes, sample **20–30 items** using a fixed random seed (grouped as complete user flows, e.g., greeting → wait → prompt → error → exit). Never rely solely on hand-picked good examples.
- **Frequency & Structural Scan**: Check top-10 opening words/phrases, 2-sentence template monotony ratio, and leakage of internal/meta terminology or off-topic details.
- **Flow Reading**: Read sampled lines end-to-end as a human user experiencing one session; verify register/tone consistency across transitions.

**Rejection Triggers**:
- **Unapproved Heuristic / Filter Added**: Pipeline invented length cutoffs, exclusions, or hint injection without asking the user first.
- **Polluted / Guessed Speaker Hints**: Register shifted due to substring-matched speaker aliases or guessed key names contradicting code/scene identity (e.g. uniformed subordinate downgraded to `해요체`).
- **Mid-Scene Blindness / Adjacent Repetition**: Dropped short neighbor caused duplicated predicate stems or broken flow across consecutive turns.
- **Format Drift**: Serializer altered XML declaration quotes (`version='1.0'`) or CSV structure without need.
- **Telegraphic / Clipped Compression**: Shortening a verbose draft left awkward fragments or forced 2 ideas into one cramped box.
- **Skeleton Clones**: >25–30% of samples reuse the same structural formula (e.g., `[Role intro]. [Hurry prompt].`, `Sorry, [System reason]. [Boilerplate].`).
- **System-Manual Prose**: Characters/UI speak like technical documentation or validation rules rather than natural human speech.
- **Literal Translation / Register Drift**: Translated lines mirror source syntax awkwardly or mix formal/casual speech registers.

**Mandatory Rework Method**:
- Switch to **blind rewrite** (hide the flawed existing draft; feed only role/speaker + situation + constraints + 2–3 golden human-edited anchors) and verify a small pilot before full batch execution.

---

## 4. Data, Pipelines & Deployment

**Required Audit**:
- **Environment Parity**: Verify exact byte/hash equivalence across build outputs, staging bundles, and target deploy destinations.
- **Persistence Precedence Check**: Verify runtime caches, overrides, or local override files do not silently mask freshly deployed assets or copy.
- **Idempotency & Safe Side-Effects**: Confirm repeated runs, reloads, or migrations neither duplicate records nor destroy user state.

**Rejection Triggers**:
- Stale local override/cache silently wins over updated repository data on next launch.
- Missing asset/config file in one of the deployment targets despite passing local workspace tests.
- Destructive action performed on user runtime processes/data outside authorized scope.
