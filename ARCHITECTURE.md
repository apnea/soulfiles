# ARCHITECTURE.md

## Objective

Three agents with orthogonal personalities provide three different
perspectives on a given problem or situation, and converge on a consensus
answer through structured discussion.

## Requirements

1. **Three perspectives.** ARIA (analytical, risk-averse), NOVA (creative,
   risk-tolerant), SOL (pragmatic, execution-focused). Orthogonality comes
   from the SOUL files; all three run the same underlying model.
2. **Group submission.** A user can submit a question or statement to the
   group as a whole.
3. **Independent agents.** Each agent has its own compute, its own context
   window, and its own memory store.
4. **Message exchange.** Agents exchange messages with each other to share
   information and ideas and to work the problem. The user can intercede
   and pass messages at any time.
5. **Discussion forum.** The user posts a question to the board; all three
   agents read it and process it. They draw on their memory and post
   questions, results, and answers back to the board. The hoped-for
   outcome is a discussion addressing the problem from three orthogonal
   viewpoints determined by the SOUL files.
6. **Consensus drive.** Workflow logic drives the agents toward a consensus
   solution. Agents own the decision; the referee owns only the clock and
   the rules.
7. **Resource bounds.** Token budgets per agent per session, so sessions
   cannot run forever.
8. **Success criteria.** Criteria are derived from the problem statement
   during the session (see PROTOCOL.md); completion requires agent
   consensus plus user confirmation.

## Referee Model

A fourth process, administrative only:

- Enforces budgets, phase gates, timeouts, and turn order
- Never contributes ideas, never decides content
- One intervention: the forced-decision directive when a budget is
  exhausted ("decide now, your resource constraint is spent")
- Single writer of shared session state; agents request state changes by
  posting to the board

## Harness Contract (platform-agnostic)

The minimum capabilities any runtime must provide:

- **H1 - Isolation:** each agent is a separate process with its own
  context window
- **H2 - Private memory:** each agent has persistent file storage no
  other agent or the referee writes to
- **H3 - Shared board:** one message board; all agents read it; agents
  and the user post to it
- **H4 - Referee access:** the referee observes all board messages and
  can read/write session state files
- **H5 - Model access:** per-agent model configuration (same model for
  all three initially)

## Platform Decision (open)

Candidates, to be evaluated against the harness contract in Phase D,
with the Phase B crude script as the baseline:

- OpenClaw gateway (native multi-agent routing, per-agent workspace,
  Discord/Slack/Matrix channels)
- PicoClaw x3 (lighter, pre-v1.0, more manual wiring)
- Code framework (LangGraph / MS Agent Framework / CrewAI) plus a custom
  chat surface
- Keep the crude script itself, hardened

Platform choice is deliberately deferred until sessions have been run.
