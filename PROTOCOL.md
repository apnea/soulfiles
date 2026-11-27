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

1. Turn-order policy details (skip rules, priority for direct questions)
2. Budget accounting (tokens per post vs. per agent total)
3. Memory write policy (what agents persist, and when)
4. What actually breaks first when three agents debate on a board
