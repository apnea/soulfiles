# Problems for Phase C sessions

Run order (one session at a time; review the transcript before starting
the next):

    P5 -> P1 -> P6 -> P7 -> P4 -> P3 -> P8 -> P2

Run a session:

    python3 harness/trio.py --problem "<paste one statement>" \
        --budget 50000 --max-rounds 6 --session-id p<N>-<name>

Add `--clarify-answers FILE` to pre-supply USER answers (a `CRITERIA:`
line in the file confirms success criteria), or run without `--batch`
from a terminal to answer the clarify pause live.

---

## P5: conversion drop (analysis | probes: clarify discipline)

Our conversion rate dropped 15% last month. Why?

## P1: database choice (technical | probes: proven vs novel tension)

A five-person startup must choose between a mature relational database
and a newer vector database for their product. Cost, hiring, and
speed-to-market all matter. Which, and why?

## P6: rewrite debate (risk | probes: friction, objections, stalls)

The team proposes rewriting a stable, revenue-generating service in a
fashionable new language. One engineer estimates six months, another
two years. Should they?

## P7: FOMO notifications (values | probes: consensus under value conflict)

A productivity app can boost engagement with notification patterns that
exploit FOMO. It is legal, and competitors do it. Should the founders
do it?

## P4: sell or build (trade-off | probes: forced-decision endgame)

A solo developer can sell a side project for $80k now, or keep building
toward a possible $500k outcome at maybe 20% odds. The money matters to
them.

## P3: library reinvention (creative | probes: divergence vs collapse)

Design three fundamentally different ways a public library could serve
a neighborhood where 40% of residents never visit.

## P8: worst onboarding (wild card | probes: inverse thinking, robustness)

Design the worst possible onboarding flow for a banking app - then
derive the principles of a good one from its failures.

## P2: timezone approvals (process | probes: execution grounding)

A remote team of twelve across four time zones loses a day on every
decision because approvals wait for people to wake up. Redesign their
decision process.
