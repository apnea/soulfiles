# 2026-11-27: Phase B Built and Smoke Tested

**What was run:**

- Built `harness/trio.py` (Phase B crude session runner per PLAN.md):
  referee-driven clarify/discuss/converge/close lifecycle, round-robin
  turns, per-agent token budgets with warnings and forced-decision
  directive, markdown board, per-agent cross-session memory, user
  intercession (clarify pause; `--interactive` between rounds), dry-run
  mode, and a `--selftest` (15 checks).
- Real smoke session `sessions/smoke-1/` against the Z.ai coding
  endpoint (`glm-5.3-flash`, same model x3): outcome **consensus** in
  round 2 on the meeting-overrun problem. Budgets: 10.5-12.6k of 50k
  tokens per agent (real API usage accounting).

**What broke (the point of Phase B):**

1. **HTTP 429 code 1113 on every call.** Diagnosis path: endpoint
   probes (coding/anthropic/general, both auth headers, both models)
   all returned 1113; isolation test inside a supported tool (opencode,
   on the supported list) with two different keys settled it: the plan
   was fine, but `.env.local` held a *different, unentitled key* from
   the account (head `1377...` vs the working credential `7531...`).
   Lesson: Z.ai standard API keys and coding-plan keys are visually
   identical (49 chars) and non-interchangeable; verify by running the
   key in a supported tool. Harness now fails fast on 1113.
2. **Empty discuss/endgame posts.** GLM thinking mode spent the entire
   `max_tokens` budget on reasoning (finish_reason=length, content
   empty) once the prompt grew to harness size (SOUL file + board).
   Fix: `thinking: disabled` by default (`--thinking` to re-enable),
   blank content treated as failure, default post tokens 700 -> 800.
   Note: `completion_tokens` includes reasoning tokens - budget
   accounting is correct under either mode.
3. **Semantic consensus vs string equality.** All three agents posted
   own-line AGREE declarations with *substantively identical but
   differently worded* answers; exact-match consensus never fired and
   the first live session recorded a false "disagreement". Fix:
   consensus = unanimous AGREE presence + zero OBJECTION, canonical
   answer = most recent AGREE text. A formal ratification round
   ("reply RATIFY against a canonical text") is the candidate protocol
   revision if Phase C shows misaligned agreement.

**Learnings:**

- The strict declaration format (own line starting AGREE:/OBJECTION:)
  worked live - agents complied without prompting beyond the rules
  block.
- Personas differentiated visibly in the transcript: ARIA structured
  and integrated, NOVA challenged framing and added a self-diagnosing
  test, SOL stress-tested executability. Differentiation test is
  promising but still anecdotal (one session).
- API economics: a 2-round session costs ~35k tokens total (~10-13k
  per agent), far under the 100k/agent default budget - that default
  leaves headroom for ~8 rounds without forcing decisions.

**Next steps (Phase C):**

1. User supplies problems in PROBLEMS.md (mix of technical, creative,
   analytical types)
2. Run 5-10 sessions, semi-interactive; log what breaks per session
3. Revisit PROTOCOL.md open questions against observations (turn
   order, budget accounting, memory write policy, ratification round)

**Reference files:**

- `harness/trio.py`, `sessions/smoke-1/`, `PROBLEMS.md`
- commits: cec8e26, 71893bc, 36d1276, 544a660
