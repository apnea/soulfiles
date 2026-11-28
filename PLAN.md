# Experiment-First Redesign Plan

## Overview

Reframe of the March 2026 plan. The original plan was design-first: resolve
every protocol unknown in documents (DT1-DT5), then update docs (ET1-ET5),
then build (IT1-IT4). It produced nine months of documents and zero running
sessions. The hard unknowns here (do the personas behave differently, does
debate converge, does one agent stall the session) are empirical and cannot
be resolved by thinking.

New principle: a crude running system comes before polished protocol
documents. Protocol revisions come from observed sessions, not speculation.

---

## Phase A: Reframe (docs, lean)

- **A1:** Rewrite `PLAN.md` (this file); supersede Discord/Picoclaw assumptions
- **A2:** `ARCHITECTURE.md` - the 8 requirements, referee model, and a
  platform-agnostic harness contract; platform candidates recorded as an
  open decision, not chosen
- **A3:** `PROTOCOL.md` v0.1 - one short evolving protocol, budgets and
  forced-decision rules included from day one
- **A4:** Lean `AGENTS.md` replaces `NOT_AGENTS.md`

## Phase B: Crudest runnable system

- **B1:** Single-script harness: 3 agent loops sharing a markdown board,
  same model, a small referee enforcing turns and budgets
- **B2:** Ugly, disposable, running in days. Generates sessions, not a
  final system. Becomes the baseline any platform candidate must beat.

## Phase C: Run and observe

- **C1:** Run 5-10 sessions on canned problems
- **C2:** Log what breaks: stalls, self-preference, persona collapse,
  loops. Revise `PROTOCOL.md` from evidence; document in worklogs.
  This replaces the old DT1-DT5 as the mechanism for resolving unknowns.

## Phase D: Commit

- **D1:** Platform selection against the harness contract, with the crude
  system as baseline
- **D2:** SOUL file updates to match the observed-good protocol
- **D3:** Differentiation test and evaluation rubric (DT5-R successor)

---

## Explicitly deferred

Referee implementation beyond B1, Discord or any specific platform setup,
persona polish, talkativeness/downtime behavior (roadmap items from the
original README - revisit after Phase C).

## Carried-over decisions

- Referee is administrative only: budgets, phase gates, timeouts, turn
  order. It never contributes ideas and never decides content. Its one
  intervention is the forced-decision directive at budget exhaustion.
- Consensus: debate-until-agree (replaces the self-vote scheme; fixes the
  ARIA-votes-ARIA bias). User escalation remains the last resort.
- All three agents run the same underlying model; differentiation comes
  from SOUL files only.

**Status:** Phase C complete - 8/8 sessions consensus; X1 stretch test
found constraint evasion (hybrid answer despite VOID rule) - findings
and the pending re-run-vs-protocol-fixes decision in
worklog/2026-11-28-13-11-50. Phase D queued: research-backed question,
PROTOCOL v0.2 citation convention, non-convergent session, platform
selection, SOUL updates.
