# 2026-11-27: Experiment-First Reframe

**Context:**
Continued from the March 2026 state: DT1 (shared memory schema) drafted
with open questions, DT2-DT5 untouched, no sessions ever run. The March
plan (Discord + Picoclaw, design tasks before any running system) was
challenged and replaced.

**What changed and why:**

1. **Diagnosis of the old plan:** it was waterfall for an empirical
   problem. The hard unknowns (persona differentiation, convergence,
   stalls) cannot be resolved by thinking. Nine months of docs, zero
   sessions. The plan's structure made stalling the equilibrium.
2. **New principle:** a crude running system comes before polished
   protocol documents. Protocol revisions come from observed sessions.
3. **Reframed requirements** (user-dictated, recorded in
   ARCHITECTURE.md): three orthogonal perspectives, group submission,
   independent compute/context/memory per agent, agent message exchange
   with user intercession, consensus drive, token bounds, success
   criteria.

**Key decisions recorded:**

- Referee is administrative only (budgets, gates, timeouts, turn order).
  Its one intervention is the forced-decision directive at budget
  exhaustion. It never decides content.
- Consensus by debate-until-agree, replacing the self-vote scheme
  (DT1's example had ARIA voting for ARIA and NOVA for NOVA).
- Same underlying model for all three agents; differentiation from SOUL
  files only.
- Platform choice (OpenClaw multi-agent / PicoClaw x3 / code framework /
  hardened crude script) deferred to Phase D. OpenClaw now has native
  multi-agent routing, which makes it the current front-runner, but no
  choice is made until sessions have been run.

**Files created/changed:**

- `AGENTS.md` (new, lean: conventions + cold-start) replaces
  `NOT_AGENTS.md` (deleted). The rename-then-delete history: the file
  was renamed in af7e5e2 to avoid agent auto-load, then properly
  replaced.
- `PLAN.md` rewritten: phases A-D, experiment-first.
- `ARCHITECTURE.md` (new): 8 requirements, referee model, harness
  contract, open platform decision.
- `PROTOCOL.md` (new): v0.1 provisional protocol with budgets and
  forced-decision rules from day one.
- `README.md`: status note + roadmap pointer updated.
- Work on branch `redesign`; `master` preserves the original repo.

**Next steps (Phase B):**

1. Build the crudest runnable harness: single script, 3 agent loops,
   markdown board, referee enforcing turns and budgets
2. Pick 5-10 canned problems for Phase C sessions
3. Run the first session; log what breaks

**Open questions:**

- Tracked in PROTOCOL.md (turn-order details, budget accounting, memory
  write policy, first-breakage point)
