# AGENTS.md

## Repository Overview

This repository designs and runs an experiment in multi-agent collaboration:
three agents with orthogonal personas (ARIA, NOVA, SOL) discuss problems on a
shared message board and converge on consensus answers. It is documentation
plus a small amount of harness code. The project is experiment-first: a crude
running system comes before polished protocol documents.

## Cold Start

When starting with an empty context window, read in this order:

1. `AGENTS.md` (this file)
2. `README.md`
3. `ARCHITECTURE.md` - requirements and system shape
4. `PROTOCOL.md` - current collaboration protocol (evolving)
5. `PLAN.md` - current phase and next actions
6. `WORKLOG.md` and the last 3 files in `worklog/`

`scratchpad/` is user-managed temporary content. Do not read or write it.

## Document Roles

- `ARCHITECTURE.md` - what the system must do (stable requirements) and what it may run on (open platform decision)
- `PROTOCOL.md` - how a session works; expected to change as experiments teach us what breaks
- `PLAN.md` - phases and current status
- `README.md` - project overview for humans
- `<NAME>_SOUL.md` - agent persona definitions
- `harness/trio.py` - Phase B session runner (see `python3 harness/trio.py --help`)
- `PROBLEMS.md` - user-supplied problems for experiment sessions

## SOUL File Contract

Each SOUL file must contain these sections, in order:

1. IDENTITY
2. CORE PERSONALITY FRAMEWORK
3. OBJECTIVE
4. WHEN TO LEAD
5. CONSTRAINTS
6. DECISION FRAMEWORK
7. COLLABORATION PROTOCOLS
8. OUTPUT FORMAT
9. SELF-MONITORING CHECKS
10. EXAMPLE RESPONSES

Protocols referencing siblings must be bidirectional (if ARIA references
NOVA, NOVA references ARIA). Keep personas distinct; do not duplicate
content across SOUL files.

## Conventions

- Worklogs: `worklog/YYYY-MM-DD-HH-MM-SS-kebab-title.md`, then add an index
  entry to `WORKLOG.md`. Write a worklog entry for structural changes and
  for every experiment run (what was run, what broke, what we learned).
- Markdown: ATX headers, hyphen bullets, bold for emphasis, no emojis.
  Line length ~80-100 characters (soft limit).
- Commits: short lowercase messages, e.g. `reframe plan around experiments`.
- No build/lint/test pipeline. Validate doc edits by checking cross-references
  resolve and SOUL files stay mutually consistent.
