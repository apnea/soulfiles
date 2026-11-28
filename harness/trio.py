#!/usr/bin/env python3
"""trio.py - Phase B crude session runner for the ARIA-NOVA-SOL experiment.

One process plays referee and drives three agent turns sequentially against
a shared markdown board. Per PLAN.md this is deliberately the crudest
runnable system: its job is to generate sessions and expose what breaks in
PROTOCOL.md, not to be the final platform.

Usage:
    export ZAI_API_KEY=...            # Z.ai coding plan key
    python3 harness/trio.py --problem "Should we X or Y?" --batch

Offline testing (no API key, deterministic scripted responses):
    python3 harness/trio.py --problem "test" --batch --dry-run

Documentation: ARCHITECTURE.md (requirements H1-H5), PROTOCOL.md (v0.1).
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

AGENTS = ["ARIA", "NOVA", "SOL"]
SOUL_FILES = {
    "ARIA": "ARIA_SOUL.md",
    "NOVA": "NOVA_SOUL.md",
    "SOL": "SOL_SOUL.md",
}
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE_URL = "https://api.z.ai/api/coding/paas/v4"
DEFAULT_MODEL = "glm-5.3-flash"
WARN_LEVELS = [0.5, 0.8, 0.95]
FORCED_LEVEL = 1.0

# --------------------------------------------------------------------------
# Board
# --------------------------------------------------------------------------


def now_ts():
    return datetime.now().strftime("%H:%M:%S")


def render_board(session_id, problem, posts):
    lines = [f"# Board: {session_id}", "", f"**Problem:** {problem}", "", "---", ""]
    for p in posts:
        lines.append(f"### #{p['id']} {p['author']} ({p['ts']})")
        lines.append(p["text"])
        lines.append("")
    return "\n".join(lines)


POST_RE = re.compile(r"^### #(\d+) (\w+) \(([\d:]+)\)$", re.MULTILINE)


def parse_board(text):
    """Parse board.md back into a list of posts (for --selftest roundtrip)."""
    posts = []
    marks = list(POST_RE.finditer(text))
    for i, m in enumerate(marks):
        start = m.end()
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[start:end].strip("\n")
        posts.append(
            {
                "id": int(m.group(1)),
                "author": m.group(2),
                "ts": m.group(3),
                "text": body.rstrip(),
            }
        )
    return posts


# --------------------------------------------------------------------------
# Session state (referee-owned; only this script writes state.json)
# --------------------------------------------------------------------------


def new_state(args, session_id, problem):
    return {
        "session_id": session_id,
        "problem": problem,
        "phase": "open",
        "round": 0,
        "max_rounds": args.max_rounds,
        "budgets": {a: {"limit": args.budget, "used": 0} for a in AGENTS},
        "warned": {a: [] for a in AGENTS},
        "forced": {a: False for a in AGENTS},
        "done": [],           # agents finished (forced or agreed)
        "unavailable": [],    # agents removed by repeated API failure
        "criteria": None,
        "criteria_confirmed": False,
        "consensus": None,
        "objections": [],
        "final_positions": {},
        "outcome": None,      # consensus | disagreement | aborted
        "usage_source": [],
    }


def load_state(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(path, state):
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def est_tokens(text):
    return max(1, (len(text) + 3) // 4)


# --------------------------------------------------------------------------
# Consensus helpers
# --------------------------------------------------------------------------


AGREE_RE = re.compile(
    r"^\s*(?:[-*]\s*)?\**(AGREE)\**\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE
)
OBJECTION_RE = re.compile(
    r"^\s*(?:[-*]\s*)?\**(OBJECTION)\**\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE
)
PASS_RE = re.compile(r"^\s*PASS\s*$", re.IGNORECASE)


def norm_answer(s):
    return " ".join(s.lower().split())


def extract_declaration(text):
    """Return ('agree'|'objection', answer) or (None, None) from a post.

    Declarations must sit at the start of their own line (optional bullet
    or bold markers tolerated). Mid-sentence mentions of AGREE: do not
    count - that is deliberate, to avoid false positives.
    """
    m = AGREE_RE.search(text)
    if m:
        return "agree", m.group(2).strip()
    m = OBJECTION_RE.search(text)
    if m:
        return "objection", m.group(2).strip()
    return None, None


def check_consensus(active, agrees):
    """Semantic consensus (finding from session smoke-1).

    Agents restate a shared answer in their own words, so requiring
    identical strings never fires. Instead: consensus when every active
    agent has an AGREE declaration and nobody is objecting. The
    canonical answer is the most recent AGREE text (insertion order).
    A formal ratification round is a candidate protocol revision if
    Phase C shows misaligned agreement.
    """
    if set(agrees.keys()) < set(active):
        return None
    return list(agrees.values())[-1]


# --------------------------------------------------------------------------
# LLM call (OpenAI chat-completions compatible; Z.ai coding endpoint)
# --------------------------------------------------------------------------


def call_model(system, user, args, api_key):
    url = args.base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": args.model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": args.temperature,
        "max_tokens": args.max_post_tokens,
        # GLM models always think now (HTTP 1210 on thinking "disabled",
        # observed 2026-11-27). Mimic opencode's proven shape: no thinking
        # field, reasoning_effort low; high needs larger max_tokens.
        "reasoning_effort": "high" if args.thinking else "low",
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    body = json.dumps(payload).encode("utf-8")
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            content = (data["choices"][0]["message"].get("content") or "").strip()
            if not content:
                last_err = "empty content (thinking consumed max_tokens; disable thinking or raise --max-post-tokens)"
                time.sleep(2 ** (attempt + 1))
                continue
            usage = data.get("usage", {})
            pt = usage.get("prompt_tokens")
            ct = usage.get("completion_tokens")
            source = "api"
            if pt is None or ct is None:
                pt, ct, source = est_tokens(system) + est_tokens(user), est_tokens(content), "estimate"
            return content, int(pt), int(ct), source
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:300]
            last_err = f"HTTP {e.code}: {detail}"
            if e.code in (401, 403, 404):
                raise RuntimeError(f"fatal API error ({last_err})") from e
            if e.code == 429 and "1113" in detail:
                raise RuntimeError(f"fatal API error (quota/balance exhausted: {last_err})") from e
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as e:
            last_err = str(e)
        time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f"API failed after retries: {last_err}")


# --------------------------------------------------------------------------
# Dry-run: deterministic scripted responses (offline testing)
# --------------------------------------------------------------------------

DRY_CONSENSUS = "Adopt SOL's pragmatic approach with ARIA's safeguards."
DRY = {
    "ARIA": {
        "clarify": "USER: What constraints bind this decision? My success criterion: the chosen answer must hold under stated constraints with risks named.",
        "discuss1": "NOVA's wildcard ignores second-order effects. SOL's plan is workable but needs explicit risk gates before I can support it.",
        "discuss2": "With SOL's safeguards and named risks, I can support it.\nAGREE: " + DRY_CONSENSUS,
        "endgame": f"Final position: SOL's approach with my safeguards.\nAGREE: {DRY_CONSENSUS}",
    },
    "NOVA": {
        "clarify": "USER: Why does the obvious approach fail? Wild-card: what if we inverted the core assumption entirely?",
        "discuss1": "Everyone is converging too fast. Wild idea: flip the assumption and test the cheapest inversion before committing.",
        "discuss2": "Fair points; my inversion folds into SOL's plan as a cheap test.\nAGREE: " + DRY_CONSENSUS,
        "endgame": f"Final position: pragmatic path with one cheap inversion test.\nAGREE: {DRY_CONSENSUS}",
    },
    "SOL": {
        "clarify": "USER: What's the deadline and budget? My success criterion: a testable answer this week, not a perfect one next month.",
        "discuss1": "NOVA's inversion is a one-day experiment - I can slot it before rollout. ARIA's gates add a day. Feasible.",
        "discuss2": "Plan is executable as revised.\nAGREE: " + DRY_CONSENSUS,
        "endgame": f"Final position: ship the pragmatic plan this week.\nAGREE: {DRY_CONSENSUS}",
    },
}


def dry_call(agent, phase, state):
    if phase == "clarify":
        return DRY[agent]["clarify"], est_tokens("x" * 300), est_tokens("y" * 80), "dry"
    if state["forced"][agent] or state["phase"] == "converge":
        return DRY[agent]["endgame"], est_tokens("x" * 300), est_tokens("y" * 60), "dry"
    r = state["round"]
    return DRY[agent][f"discuss{min(r, 2)}"], est_tokens("x" * 300), est_tokens("y" * 60), "dry"


# --------------------------------------------------------------------------
# Prompts
# --------------------------------------------------------------------------

SHARED_RULES = """

## BOARD PROTOCOL (all agents)
- You are one of three agents (ARIA, NOVA, SOL) discussing a problem on a
  shared message board. Stay strictly within your persona as defined above.
- Address other agents by name when responding to them. Keep posts under
  250 words. One point per post.
- If you have nothing to add this turn, reply with exactly: PASS
- When convinced, end your post with its OWN LINE starting exactly:
  AGREE: <the answer in one sentence>
- If you cannot accept any answer, add an OWN LINE starting exactly:
  OBJECTION: <reason>
- Do not agree just to converge. Agree only when the answer meets your
  persona's standards.
- REFEREE posts are administrative only and never contain ideas.
- You see only the board; other agents' private notes are invisible to you.
"""


def build_prompt(agent, soul, phase, state, posts, memory_text, args):
    b = state["budgets"][agent]
    status = f"Phase: {phase} (round {state['round']}/{state['max_rounds']})"
    if state["forced"][agent]:
        status += " | REFEREE DIRECTIVE: your budget is exhausted - this turn must be your final position."
    warn = ""
    if state["warned"][agent]:
        warn = f"\nBudget warnings issued: {', '.join(state['warned'][agent])}"
    memory = memory_text.strip() or "(empty - this is your first session)"
    tail = posts[-args.board_tail:]
    board_txt = "\n\n".join(
        f"[#{p['id']} {p['author']} {p['ts']}]\n{p['text'][:1200]}" for p in tail
    )
    instructions = {
        "clarify": (
            "PHASE: CLARIFY. The user posted a problem. Address up to 2 clarifying "
            "questions to USER, and state one success criterion you would apply. "
            "Do not propose solutions yet."
        ),
        "discuss": (
            "PHASE: DISCUSS. Contribute your perspective: critique, ask, revise, or "
            "declare AGREE when convinced. Refer to agents by name."
        ),
        "converge": (
            "PHASE: ENDGAME. Post your FINAL POSITION (one-sentence answer, "
            "one-sentence rationale), then a final own line starting exactly "
            "AGREE: <answer> or OBJECTION: <reason>. Choose among the "
            "positions on the board."
        ),
    }
    instr = instructions["converge"] if (state["forced"][agent] or phase == "converge") else instructions[phase]
    user = f"""== SESSION ==
{status}
Your token budget: {b['used']}/{b['limit']} used.{warn}

== YOUR PRIVATE MEMORY ==
{memory}

== BOARD (oldest first, most recent last) ==
{board_txt}

== YOUR TASK THIS TURN ==
{instr}
"""
    return soul + SHARED_RULES, user


# --------------------------------------------------------------------------
# Harness core
# --------------------------------------------------------------------------


class Session:
    def __init__(self, args):
        self.args = args
        self.session_id = args.session_id or datetime.now().strftime("%Y%m%d-%H%M%S")
        self.dir = REPO_ROOT / "sessions" / self.session_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.board_path = self.dir / "board.md"
        self.state_path = self.dir / "state.json"
        self.posts = []
        self.state = new_state(args, self.session_id, self.problem_text())
        self.souls = {a: (REPO_ROOT / SOUL_FILES[a]).read_text(encoding="utf-8") for a in AGENTS}
        self.memories = {a: self.seed_memory(a) for a in AGENTS}
        self.api_key = args.api_key or ""
        self.fail_counts = {a: 0 for a in AGENTS}

    def problem_text(self):
        if self.args.problem_file:
            return Path(self.args.problem_file).read_text(encoding="utf-8").strip()
        return (self.args.problem or "").strip()

    def seed_memory(self, agent):
        """Carry the agent's memory from its most recent previous session."""
        root = REPO_ROOT / "sessions"
        prior = sorted(root.glob(f"*/memory-{agent}.md"))
        prior = [p for p in prior if p.parent != self.dir]
        if not prior:
            return ""
        lines = prior[-1].read_text(encoding="utf-8").splitlines()
        return "\n".join(lines[-100:])

    # -- board operations --------------------------------------------------

    def post(self, author, text, quiet=False):
        # Agents sometimes echo the board's "[#N AUTHOR]" header format;
        # strip a leading echo so posts start with their actual content.
        text = re.sub(r"^\s*\[#\d+\s+\w+\]\s*", "", text)
        p = {
            "id": (self.posts[-1]["id"] + 1) if self.posts else 1,
            "author": author,
            "ts": now_ts(),
            "text": text.strip(),
        }
        self.posts.append(p)
        self.board_path.write_text(
            render_board(self.session_id, self.state["problem"], self.posts), encoding="utf-8"
        )
        # persist state after every post so aborted runs stay resumable
        save_state(self.state_path, self.state)
        if not quiet:
            print(f"[#{p['id']} {author}] {p['text'][:160]}{'...' if len(p['text']) > 160 else ''}")
        return p

    # -- referee operations ------------------------------------------------

    def log(self, msg):
        line = f"[{now_ts()}] {msg}"
        with open(self.dir / "harness.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def announce(self, msg):
        self.log(f"REFEREE: {msg[:200]}")
        self.post("REFEREE", msg)

    def active_agents(self):
        return [a for a in AGENTS if a not in self.state["unavailable"]]

    def check_budget(self, agent):
        b = self.state["budgets"][agent]
        frac = b["used"] / b["limit"]
        for lvl in WARN_LEVELS:
            key = f"{int(lvl * 100)}%"
            if frac >= lvl and key not in self.state["warned"][agent]:
                self.state["warned"][agent].append(key)
                self.announce(f"BUDGET WARNING {key}: {agent} has used {b['used']}/{b['limit']} tokens.")
        if frac >= FORCED_LEVEL and not self.state["forced"][agent]:
            self.state["forced"][agent] = True
            self.announce(
                f"FORCED DECISION: {agent} budget exhausted ({b['used']}/{b['limit']}). "
                "Your next post must be your final position with an AGREE/OBJECTION line."
            )

    def charge(self, agent, pt, ct, source):
        b = self.state["budgets"][agent]
        b["used"] += pt + ct
        self.state["usage_source"].append(source)

    # -- agent turn --------------------------------------------------------

    def agent_turn(self, agent):
        if agent in self.state["done"] or agent in self.state["unavailable"]:
            return
        phase = self.state["phase"]
        system, user = build_prompt(
            agent, self.souls[agent], phase, self.state, self.posts, self.memories[agent], self.args
        )
        try:
            if self.args.dry_run:
                text, pt, ct, src = dry_call(agent, phase, self.state)
            else:
                text, pt, ct, src = call_model(system, user, self.args, self.api_key)
            self.fail_counts[agent] = 0
        except RuntimeError as e:
            self.fail_counts[agent] += 1
            self.log(f"TURN FAIL {agent} ({self.fail_counts[agent]}x): {e}")
            print(f"!! {agent} turn failed ({self.fail_counts[agent]}x): {e}", file=sys.stderr)
            if self.fail_counts[agent] >= 3:
                self.state["unavailable"].append(agent)
                self.announce(f"{agent} is unavailable after repeated failures; session continues with quorum.")
            return
        self.charge(agent, pt, ct, src)
        self.post(agent, text)
        self.check_budget(agent)
        self.record_declarations(agent, text)

    def record_declarations(self, agent, text):
        kind, answer = extract_declaration(text)
        st = self.state
        if PASS_RE.match(text):
            return
        endgame = st["forced"][agent] or st["phase"] == "converge"
        if kind == "objection":
            st["objections"] = [o for o in st["objections"] if o[0] != agent]
            st["objections"].append((agent, answer))
            if endgame:
                st["final_positions"][agent] = text
                st["done"].append(agent)
        elif kind == "agree":
            # discuss-phase agrees are provisional; consensus checked per round
            st.setdefault("agree", {})[agent] = answer
            if endgame:
                st["final_positions"][agent] = text
                st["done"].append(agent)

    # -- phase machine -----------------------------------------------------

    def run(self):
        st = self.state
        st["phase"] = "clarify"
        self.announce(
            f"Session opened. Problem: {st['problem'][:300]}"
        )
        self.clarify_phase()
        self.discuss_phase()
        if st["outcome"] is None:
            self.converge_phase()
        self.close_phase()

    def clarify_phase(self):
        st = self.state
        self.announce("Phase: CLARIFY. Agents ask USER clarifying questions and propose criteria.")
        for a in self.active_agents():
            self.agent_turn(a)
        if self.args.batch:
            st["criteria"] = "(batch mode: none confirmed)"
            self.announce("USER did not answer (batch mode); proceed with the problem as stated.")
        elif self.args.clarify_answers:
            text = Path(self.args.clarify_answers).read_text(encoding="utf-8").strip()
            criteria = None
            answer_lines = []
            for line in text.splitlines():
                if line.upper().startswith("CRITERIA:"):
                    criteria = line.split(":", 1)[1].strip()
                else:
                    answer_lines.append(line)
            answers = "\n".join(answer_lines).strip()
            if answers:
                self.post("USER", answers)
            if criteria:
                st["criteria"] = criteria
                st["criteria_confirmed"] = True
                self.post("USER", f"CRITERIA CONFIRMED: {criteria}")
            else:
                st["criteria"] = "(none confirmed)"
                self.announce("No criteria confirmed; proceed with the problem as stated.")
        else:
            print("\n--- CLARIFY PAUSE ---")
            print("Type your answers to the agents (multi-line, end with empty line).")
            answers = read_multiline()
            crit = ""
            try:
                crit = input("Success criteria (or press Enter to skip): ").strip()
            except EOFError:
                pass
            if answers.strip():
                self.post("USER", answers)
            if crit:
                st["criteria"] = crit
                st["criteria_confirmed"] = True
                self.post("USER", f"CRITERIA CONFIRMED: {crit}")
            elif not answers.strip():
                st["criteria"] = "(none confirmed)"
                self.announce("USER unavailable (no tty input); proceed with the problem as stated.")
            else:
                st["criteria"] = "(skipped by user)"
                self.announce("USER skipped criteria confirmation.")
        st["phase"] = "discuss"

    def discuss_phase(self):
        st = self.state
        self.announce("Phase: DISCUSS. Debate until all agents AGREE on one answer, or the round cap.")
        while st["round"] < st["max_rounds"]:
            st["round"] += 1
            self.announce(f"Round {st['round']}/{st['max_rounds']}.")
            for a in self.active_agents():
                self.agent_turn(a)
                if st["outcome"]:
                    return
            self.interlude()
            if st["outcome"]:
                return
            agrees = {a: v for a, v in st.get("agree", {}).items() if a in self.active_agents()}
            if not st["objections"]:
                consensus = check_consensus(self.active_agents(), agrees)
                if consensus:
                    st["consensus"] = consensus
                    st["outcome"] = "consensus"
                    self.announce("Consensus reached in discussion.")
                    return
            st["agree"] = {  # expire provisional agrees; keep forced/kept ones
                a: v for a, v in st.get("agree", {}).items() if a in st["done"]
            }
        st["phase"] = "converge"

    def converge_phase(self):
        st = self.state
        st["phase"] = "converge"
        self.announce(
            "Phase: ENDGAME (round cap reached). All agents state final positions "
            "with AGREE/OBJECTION lines."
        )
        for a in self.active_agents():
            if a not in st["done"]:
                self.agent_turn(a)
        agrees = {a: v for a, v in st.get("agree", {}).items() if a in self.active_agents()}
        consensus = check_consensus(self.active_agents(), agrees)
        if consensus and not st["objections"]:
            st["consensus"] = consensus
            st["outcome"] = "consensus"
        else:
            st["outcome"] = "disagreement"

    def close_phase(self):
        st = self.state
        st["phase"] = "close"
        if st["outcome"] == "consensus":
            self.announce(f"CLOSE. Consensus answer: {st['consensus']}")
        elif st["outcome"] == "disagreement":
            self.announce(
                "CLOSE. No consensus. Disagreement recorded and escalated to USER. "
                f"Objections: {st['objections']}"
            )
        else:
            st["outcome"] = "aborted"
            self.announce("CLOSE. Session aborted.")
        self.write_summary()

    def write_summary(self):
        st = self.state
        lines = [
            f"# Session {st['session_id']}",
            "",
            f"**Problem:** {st['problem']}",
            f"**Outcome:** {st['outcome']}",
            f"**Consensus:** {st['consensus']}",
            f"**Criteria:** {st['criteria']} (confirmed: {st['criteria_confirmed']})",
            f"**Objections:** {st['objections']}",
            f"**Unavailable agents:** {st['unavailable']}",
            "",
            "## Budgets",
        ]
        for a in AGENTS:
            b = st["budgets"][a]
            forced = " (forced)" if st["forced"][a] else ""
            lines.append(f"- {a}: {b['used']}/{b['limit']} tokens{forced}")
        lines += ["", "## Final positions", ""]
        for a, t in st["final_positions"].items():
            lines.append(f"### {a}\n{t}\n")
        (self.dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")
        for a in AGENTS:
            mem = self.dir / f"memory-{a}.md"
            prior = self.memories[a]
            entry = (
                f"\n## Session {st['session_id']} ({datetime.now().isoformat(timespec='seconds')})\n"
                f"Problem: {st['problem'][:200]}\n"
                f"Outcome: {st['outcome']}; consensus: {st['consensus']}\n"
                f"My final position: {st['final_positions'].get(a, '(none)')[:400]}\n"
            )
            mem.write_text(prior + entry, encoding="utf-8")
        save_state(self.state_path, st)

    # -- user intercession -------------------------------------------------

    def interlude(self):
        """Between-round user intercession (only with --interactive)."""
        if not self.args.interactive:
            return
        print("\n--- INTERLUDE --- [text]=inject | budget +N | override <text> | quit")
        while True:
            try:
                cmd = input("[you] ").strip()
            except EOFError:
                return
            if not cmd:
                return
            if cmd == "quit":
                self.state["outcome"] = self.state["outcome"] or "aborted"
                self.close_phase()
                sys.exit(0)
            if cmd.startswith("budget +"):
                amount = int(cmd.split("+")[1])
                for a in self.active_agents():
                    self.state["budgets"][a]["limit"] += amount
                self.announce(f"USER raised budgets by {amount} tokens each.")
                return
            if cmd.startswith("override "):
                self.post("USER", f"OVERRIDE: {cmd[len('override '):]}")
                self.state["consensus"] = cmd[len("override "):]
                self.state["outcome"] = "consensus"
                return
            self.post("USER", cmd)


def read_multiline():
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if not line.strip():
            break
        lines.append(line)
    return "\n".join(lines)


# --------------------------------------------------------------------------
# Selftest (offline checks: board roundtrip, declarations, consensus, budget)
# --------------------------------------------------------------------------


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(f"  {'PASS' if cond else 'FAIL'} {name}")
        ok = ok and cond

    posts = [
        {"id": 1, "author": "USER", "ts": "10:00:00", "text": "line1\nline2"},
        {"id": 2, "author": "REFEREE", "ts": "10:00:01", "text": "announce"},
        {"id": 3, "author": "ARIA", "ts": "10:00:02", "text": "AGREE: do X"},
    ]
    rnd = parse_board(render_board("s1", "problem text", posts))
    check("board roundtrip count", len(rnd) == 3)
    check("board roundtrip fields", rnd[0]["author"] == "USER" and rnd[2]["id"] == 3)
    check("board roundtrip multiline", rnd[0]["text"] == "line1\nline2")

    check("agree extract", extract_declaration("blah\nAGREE: do X") == ("agree", "do X"))
    check("objection extract", extract_declaration("OBJECTION: too risky") == ("objection", "too risky"))
    check("pass detect", bool(PASS_RE.match("pass")))
    check("no false agree", extract_declaration("I disagree with AGREE: as a concept") == (None, None))

    a1 = {"ARIA": "Do X with safeguards", "NOVA": "do x, but wilder", "SOL": "  DO X  "}
    check("consensus all agree (any wording, canonical=last)", check_consensus(AGENTS, a1) == "  DO X  ")
    check("consensus missing when one absent", check_consensus(AGENTS, {"ARIA": "x"}) is None)
    check("consensus missing when partial", check_consensus(AGENTS, {"ARIA": "x", "NOVA": "y"}) is None)

    fake_args = argparse.Namespace(budget=1000, max_rounds=3)
    st = new_state(fake_args, "s", "p")
    st["budgets"]["ARIA"]["used"] = 999
    check("estimate tokens", est_tokens("abcd" * 10) == 10)

    class FakeSess:
        state = st
        posts = []
        announcements = []

        def post(self, author, text, quiet=False):
            self.announcements.append((author, text))

        def announce(self, msg):
            self.post("REFEREE", msg)

    fs = FakeSess()
    Session.check_budget(fs, "ARIA")   # 99.9% -> 95% warning, not forced
    check("warning at 95%", any("95%" in t for _, t in fs.announcements))
    check("not forced below 100%", not st["forced"]["ARIA"])
    st["budgets"]["ARIA"]["used"] = 1000
    fs.announcements.clear()
    Session.check_budget(fs, "ARIA")
    check("forced at 100%", st["forced"]["ARIA"])
    check("forced directive posted", any("FORCED DECISION" in t for _, t in fs.announcements))

    print("SELFTEST:", "OK" if ok else "FAILED")
    return 0 if ok else 1


# --------------------------------------------------------------------------


def parse_args(argv):
    ap = argparse.ArgumentParser(description="ARIA-NOVA-SOL crude session runner (Phase B)")
    ap.add_argument("--problem", help="problem statement text")
    ap.add_argument("--problem-file", help="file containing the problem statement")
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"default {DEFAULT_MODEL}")
    ap.add_argument("--budget", type=int, default=100000, help="per-agent token budget (default 100000)")
    ap.add_argument("--max-rounds", type=int, default=8, help="discuss round cap (default 8)")
    ap.add_argument("--max-post-tokens", type=int, default=800, help="max_tokens per LLM call")
    ap.add_argument("--thinking", action="store_true", help="reasoning_effort high (default low; needs larger --max-post-tokens)")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--board-tail", type=int, default=40, help="board posts included in each prompt")
    ap.add_argument("--batch", action="store_true", help="skip clarify pause; fully automated")
    ap.add_argument("--clarify-answers", metavar="FILE", help="pre-supplied USER answers; a 'CRITERIA:' line confirms criteria")
    ap.add_argument("--interactive", action="store_true", help="pause between rounds for user input")
    ap.add_argument("--dry-run", action="store_true", help="scripted responses, no API key needed")
    ap.add_argument("--selftest", action="store_true", help="run offline unit checks and exit")
    ap.add_argument("--session-id", help="session directory name (default timestamp)")
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"default {DEFAULT_BASE_URL}")
    ap.add_argument("--api-key", default=None, help="default: ZAI_API_KEY env var, then .env.local file")
    ap.add_argument(
        "--api-key-file",
        default=str(REPO_ROOT / ".env.local"),
        help="fallback file whose first line is the API key (default .env.local, gitignored)",
    )
    args = ap.parse_args(argv)
    if args.selftest:
        return args
    if not args.problem and not args.problem_file:
        ap.error("either --problem or --problem-file is required")
    if not args.dry_run:
        args.api_key = args.api_key or os.environ.get("ZAI_API_KEY")
        if not args.api_key:
            kf = Path(args.api_key_file)
            if kf.exists():
                args.api_key = kf.read_text(encoding="utf-8").strip().splitlines()[0]
        if not args.api_key:
            ap.error(
                "no API key: set ZAI_API_KEY, use --api-key, or put the key "
                "in .env.local (gitignored)"
            )
    return args


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.selftest:
        return selftest()
    sess = Session(args)
    try:
        sess.run()
    except KeyboardInterrupt:
        sess.announce("Interrupted by user (KeyboardInterrupt).")
        sess.state["outcome"] = sess.state["outcome"] or "aborted"
        sess.write_summary()
        return 130
    print(f"\nSession complete: {sess.dir}/ (outcome: {sess.state['outcome']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
