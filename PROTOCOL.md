# PROTOCOL.md

**Version:** 0.1 (provisional - will change as sessions teach us what
breaks)

## Roles

- **Agents (ARIA, NOVA, SOL):** read the board, think, post questions,
  critiques, revisions, and positions. Own the decision.
- **Referee:** administrative only. Orders turns, gates phases, tracks
  budgets and time, issues the forced-decision directive. Never
  contributes ideas or decides content.
- **User:** submits the problem, may interrupt, inject information,
  override, or pause at any time. Confirms completion. Last-resort
  decision maker.

## Session Lifecycle

```
open -> clarify -> discuss -> converge -> close
                    ^           |
                    +-----------+ (referee may bounce unconverged
                                   discussion back to discuss)
any phase -> paused (user request or timeout) -> resume
```

- **open:** referee creates the session record, announces the problem.
- **clarify:** agents ask the user clarifying questions; success criteria
  are drafted; the user confirms criteria before discussion starts.
- **discuss:** free debate under referee turn order.
- **converge:** agents move to explicit position statements and
  agreement/objection declarations.
- **close:** consensus answer recorded; user confirms completion.

## Turn Discipline

The referee grants the floor in a rotating order. An agent that has
nothing to add declares `pass` (a pass costs no budget). Agents never
post out of turn; questions to a specific agent are answered on that
agent's next turn.

## Consensus (debate-until-agree)

- No self-voting. Agents respond to each other's arguments and revise
  their own positions.
- Convergence = each agent explicitly declares `agree` with the current
  best answer, or all remaining objections are resolved.
- At budget exhaustion the referee issues the forced-decision directive:
  each agent posts a final position, the group selects the best current
  answer by explicit agreement, and the session moves to close.
- If agreement is impossible even under the directive, the session is
  closed with the disagreement recorded and escalated to the user.

## Budgets

- Per-agent token budget per session (default TBD after Phase C data).
- Referee warns at 50%, 80%, 95%.
- At 100%: forced-decision directive for that agent; the agent may post
  only its final position afterward.
- The user may raise a budget mid-session; the referee may not.

## User Intercession

At any moment the user may:

- **interrupt:** referee pauses turns until the user is done
- **inject:** add information; agents must acknowledge it on their next
  turn
- **override:** replace the consensus answer; recorded as user decision
- **pause / resume:** session state preserved

## Success Criteria

- Drafted in `clarify` from the problem statement, confirmed by the user
- Completion requires: criteria met (per agent consensus) + user
  confirmation
- The session record stores the criteria, the consensus answer, and
  residual disagreements

## Open Questions (to be answered by Phase C observation, not debate)

Phase C ran 8 sessions (2026-11-27, see worklog); status of each:

1. Turn-order policy details - held in all sessions; PASS never used
   (agents always contributed). Rotating order kept as-is.
2. Budget accounting - API usage fields; ~11-18k tokens per agent for
   a typical 1-3 round session; 50k default is comfortable.
3. Memory write policy - currently auto-append of positions/agreements
   per session, seeded into the next session. Not yet observed to
   matter; revisit when sessions start building on prior memory.
4. What breaks first - nothing, in 8 sessions: consensus in 1-3
   rounds, no stalls, no objections. The forced-decision endgame and
   OBJECTION path remain exercised only in dry runs; Phase D should
   include a deliberately non-convergent session.
