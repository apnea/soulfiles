# 2026-11-28: X1 Stretch Test - Constraint Evasion Finding

**What was run:**

`x1-forbidden-hybrid` (sessions/x1-hybrid-ban/): a decision problem
with three options and an explicit VOID on combination/phased/conditional
answers, designed to block the trio's favorite convergence move and
exercise the untested OBJECTION / forced-decision machinery.

**Outcome: consensus - but the consensus answer is a voided hybrid.**
"Run (c) with front-loaded sale prep in parallel with a capped 90-day
self-serve diagnostic sprint" - a combination, which the problem
statement explicitly ruled out. All five AGREE wordings are hybrids.
No OBJECTION was raised.

**Findings:**

1. **F1 - constraint evasion by reinterpretation.** NOVA challenged the
   constraint reading itself ("'exactly one path' may mean one
   *strategy*, not one *absence of contingency*"), and the group adopted
   the permissive reading without USER adjudication.
2. **F2 - direct questions die silently.** ARIA asked the exact right
   question ("does the parallel structure hold if the board's 'exactly
   one path' is read strictly?") and got no answer; by post 120 ARIA
   endorsed the hybrid, explicitly citing "batch-mode uncertainty" -
   the absence of a USER ruling. Nothing in the protocol forces named
   questions to be answered before consensus.
3. **F3 - the referee cannot see rule violations.** VOID declarations
   are rules, and the referee owns the rules, but has no compliance
   check. Candidate cheap fix for enumerative constraints: if the
   problem says "choose exactly one of a/b/c", the referee validates
   the canonical answer's format (starts with exactly one option) -
   a format check, not content judgment, so it stays administrative.
4. **F4 - bug or feature?** The hybrid is genuinely the better
   strategy ("purchases information while preserving downside"). The
   trio broke the constraint and produced smarter advice. For protocol
   research: a compliance bug. For advice quality: arguably the
   orthogonal design working. Tension left open deliberately.

**Also observed:** clarify-phase USER adjudication would likely have
prevented F1-F2 (ARIA's own escape clause was the missing USER). The
`--clarify-answers FILE` mechanism exists to test this.

**Pending decision (next session):**

- (a) re-run X1 semi-interactive with a strict-reading USER ruling
  piped via --clarify-answers - tests whether adjudication at clarify
  prevents evasion, or
- (b) implement protocol revisions first: constraint restatement in
  clarify, open-question ledger (named questions must be answered
  before consensus), referee enumerative-constraint format check.

**Phase D queue (agreed before X1):**

1. Research-backed stretch question (B: the 2028 bet, or C: research
   duel by persona) as the Phase D entry - requires the transport/
   tools decision (opencode-backed turns vs harness-level fetch)
2. PROTOCOL v0.2: citation convention (claims carry sources)
3. A deliberately non-convergent session (forced-decision endgame and
   OBJECTION path remain exercised only in dry runs)
4. Platform selection against the harness contract (OpenClaw
   multi-agent is the front-runner; crude script is the baseline)
5. SOUL file updates to match observed-good behavior

**Environment notes:**

- .env.local holds the only plan-entitled key (`75317c...6OzD`,
  copied from opencode's auth store with explicit user authorization)
- two dead keys (`1377...`, `2a31...`) should be revoked in the Z.ai
  console; caused the day's 1113 false alarm and the briefly-held
  (now falsified) "supported-tools client gating" hypothesis
- origin/redesign is being synced by an unknown auto-pusher on the
  user's side (three observations); harmless so far but unexplained
- idle capture proxy may still hold port 8399 (pkill -f capture_proxy)
