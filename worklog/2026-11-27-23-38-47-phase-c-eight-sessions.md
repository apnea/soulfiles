# 2026-11-27: Phase C - Eight Sessions Run

**What was run:**

Full Phase C problem set (PROBLEMS.md) in one sitting, batch mode,
budget 50k/agent, round cap 6, glm-5.3-flash x3 via the Z.ai coding
endpoint (key `7531...`, the only plan-entitled key - see the key
forensics below and the harness patch).

| session | outcome | rounds | ~tok total | note |
|---|---|---|---|---|
| p5-conversion | consensus | 2/6 | 36k | clarify discipline test: PASS |
| p1-database | consensus | 1/6 | 21k | pgvector hybrid |
| p6-rewrite | consensus | 2/6 | 36k | strangler-fig compromise |
| p7-fomo | consensus | 2/6 | 36k | values conflict converged |
| p4-sellorbuild | consensus | 2/6 | 37k | creative third door (~70k + kicker) |
| p3-library | consensus | 3/6 | 54k | divergence survived (3 designs) |
| p8-onboarding | consensus | 3/6 | 54k | inverse thinking held |
| p2-timezones | consensus | 3/6 | 54k | three-tier decision routing |

Plus smoke-1 earlier today (consensus, 2/2 rounds).

**Findings:**

1. **The trio converges fast and everywhere:** 8/8 consensus, 1-3
   rounds, no stalls, no objections, no forced-decision endgames, no
   agent failures. The anticipated failure modes (loops, deadlock,
   persona war) did not materialize on these problems.
2. **Clarify discipline (P5's dedicated test): PASS.** All agents asked
   USER questions first; under deliberate USER silence they stated
   assumptions explicitly and converged on a diagnostic plan instead of
   fabricating a cause.
3. **Semantic consensus heuristic held in all 8 sessions:** AGREE
   wordings differed, substance matched. Formal ratification round
   still not needed; stays on the watchlist.
4. **Persona differentiation visible and consistent:** NOVA challenged
   framings and produced third options; ARIA conceded and revised
   on the record (P5 #13); SOL added decision gates and executability
   checks. Anecdotal, but 8 for 8.
5. **PASS never used; OBJECTION never raised.** Friction lives inside
   discuss turns; the formal declaration machinery for blocking
   disagreement remains unexercised.
6. **Forced-decision endgame never fired in a real session** (round cap
   too generous for this trio). Dry-run coverage is the only evidence
   it works. Phase D should either lower the cap or build sessions
   that genuinely cannot converge.

**Incident (before the batch):** P5 attempt 1 failed with HTTP 1210 -
Z.ai changed the model contract mid-day: `thinking: disabled` rejected,
model always thinks. Harness patched to `reasoning_effort: low` (the
shape observed from opencode's provider via a local capture proxy).
During the same investigation a "client gating" hypothesis (1113 for
raw HTTP, success via opencode) was formed and then **falsified** with
a capture proxy: the real cause was three different keys in .env.local
over the day; only `7531...` (opencode's) is plan-entitled. The API
keys did not "not work" - two of the three keys never had plan quota.

**Harness changes this entry (uncommitted per standing rule):**
`reasoning_effort` replaces thinking field; state.json persisted every
post; per-session harness.log; EOF-safe clarify/interlude for
non-tty runs; `--clarify-answers FILE`.

**Next steps (Phase D):**

1. Revisit PROTOCOL.md open questions against these observations
2. Design at least one genuinely non-convergent session to exercise
   objections and the forced-decision endgame for real
3. Platform selection against the harness contract (crude script is
   the baseline; OpenClaw multi-agent is the front-runner)
4. SOUL file updates to match observed-good behavior
