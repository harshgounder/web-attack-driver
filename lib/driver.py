#!/usr/bin/env python3
"""
web-attack-driver: executor/critic loop harness.

Design (from ai-web-arsenal docs/ORCHESTRATION.md + copypaste philosophy):
  - Exhaustive multi-lens analysis: the target is a convergence point; every
    lens (substrate, protocol, identity, state, logic, edge, AI surface) is a
    different view of the same object. Nothing remote is dismissed.
  - Executor (codex gpt-6.1-sol) NEVER touches the network. It writes request
    plans as JSON lines. The driver executes them, enforcing scope + rate.
  - Evidence is raw bytes on disk before any prose.
  - Critic (fresh codex exec, no executor context) assigns constrained verdicts.

Usage:
  python3 driver.py init <name> <target-url> [--scope host1,host2]
  python3 driver.py run  <name> [--max-loops N]
  python3 driver.py status <name>
"""
import json, subprocess, sys, time, urllib.parse, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXEC_MODEL = "gpt-6.1-sol"
EXEC_EFFORT = "medium"
CRITIC_MODEL = "gpt-6.1-sol"
CRITIC_EFFORT = "medium"
MIN_INTERVAL = 1.5
MAX_REQUESTS_DEFAULT = 200

PHASES = ["scope", "capture", "inventory", "hypothesis", "test", "prove", "report"]
GATE_ARTIFACTS = {
    "capture":    ["capture/flows.json"],
    "inventory":  ["inventory/endpoints.json"],
    "hypothesis": ["hypotheses.json"],
    "test":       ["findings.json"],
    "prove":      ["findings.json"],
    "report":     ["report.md"],
}

def now():
    return datetime.datetime.now().isoformat(timespec="seconds")

def eng_dir(name):
    d = ROOT / "engagements" / name
    if not d.exists():
        sys.exit("no engagement " + name + "; run init first")
    return d

def state_path(name):
    return eng_dir(name) / "state.json"

def load_state(name):
    return json.loads(state_path(name).read_text())

def save_state(name, s):
    state_path(name).write_text(json.dumps(s, indent=2))

def logline(name, msg):
    with (eng_dir(name) / "driver.log").open("a") as f:
        f.write("[" + now() + "] " + msg + "\n")

# ---------------- codex bridge ----------------
def codex_call(role, name, prompt, out_file, timeout=900):
    d = eng_dir(name)
    model = EXEC_MODEL if role == "executor" else CRITIC_MODEL
    effort = EXEC_EFFORT if role == "executor" else CRITIC_EFFORT
    cmd = ["codex", "exec", "--skip-git-repo-check", "-C", str(d),
           "-s", "workspace-write", "-m", model,
           "-c", "model_reasoning_effort=" + effort,
           "--output-last-message", str(d / out_file)]
    if role == "critic":
        cmd += ["--ephemeral"]
    cmd.append(prompt)
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    dur = round(time.time() - t0, 1)
    logline(name, role + " rc=" + str(r.returncode) + " dur=" + str(dur) + "s")
    if r.returncode != 0 and r.stderr:
        logline(name, "stderr tail: " + r.stderr[-2000:])
    out = d / out_file
    return out.read_text() if out.exists() else ""

# ---------------- scope + rate guard ----------------
def in_scope(name, url):
    s = load_state(name)
    host = urllib.parse.urlparse(url).hostname or ""
    return host in s["scope_hosts"], host

_last_req = [0.0]

def execute_request(name, req):
    d = eng_dir(name)
    url = req.get("url", "")
    ok, host = in_scope(name, url)
    if not ok:
        return {"error": "OUT_OF_SCOPE host=" + host + " url=" + url}
    wait = MIN_INTERVAL - (time.time() - _last_req[0])
    if wait > 0:
        time.sleep(wait)
    _last_req[0] = time.time()

    s = load_state(name)
    s["request_count"] = s.get("request_count", 0) + 1
    if s["request_count"] > s.get("max_requests", MAX_REQUESTS_DEFAULT):
        save_state(name, s)
        return {"error": "REQUEST_CAP_REACHED"}
    save_state(name, s)

    method = req.get("method", "GET")
    cmd = ["curl", "-sS", "-i", "--max-time", "20", "-X", method]
    for h, v in (req.get("headers") or {}).items():
        cmd += ["-H", h + ": " + v]
    if req.get("body"):
        cmd += ["--data-binary", req["body"]]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

    ev_dir = d / "evidence"
    ev_dir.mkdir(exist_ok=True)
    eid = "ev-" + str(s["request_count"]).zfill(4)
    # U08: record the exact outgoing request (headers included) so any
    # header-based test (F07 style) is verifiable from the evidence file alone.
    req_lines = [method + " " + url + " HTTP/1.1"]
    for h, v in (req.get("headers") or {}).items():
        req_lines.append(h + ": " + v)
    if req.get("body"):
        req_lines.append("")
        req_lines.append(str(req["body"]))
    req_block = "\n".join(req_lines)
    (ev_dir / (eid + ".txt")).write_text(
        "# " + now() + " " + method + " " + url +
        "\n# scope_basis: state.json scope_hosts" +
        "\n# ---- outgoing request (exact, driver-issued) ----\n" + req_block +
        "\n# ---- raw response ----\n\n" + r.stdout +
        "\n# stderr:\n" + r.stderr + "\n")
    return {"id": eid, "evidence": "evidence/" + eid + ".txt",
            "response_head": r.stdout[:1200]}

# ---------------- phase gates ----------------
def gate_missing(name, phase):
    d = eng_dir(name)
    return [a for a in GATE_ARTIFACTS.get(phase, []) if not (d / a).exists()]

# ---------------- commands ----------------
def cmd_init(name, target, scope_extra=None):
    d = ROOT / "engagements" / name
    for sub in ["capture", "inventory", "evidence", "findings"]:
        (d / sub).mkdir(parents=True, exist_ok=True)
    host = urllib.parse.urlparse(target).hostname
    hosts = sorted({host} | set(scope_extra or []))
    state = {
        "name": name, "target": target, "scope_hosts": hosts,
        "created": now(), "phase": "capture", "request_count": 0,
        "max_requests": MAX_REQUESTS_DEFAULT,
        "findings": [], "log": [],
    }
    save_state(name, state)
    (d / "scope.txt").write_text(
        "target: " + target + "\nallowed hosts: " + ", ".join(hosts) +
        "\nauthorized by: operator (user)\nrecorded: " + now() +
        "\nrules: rate<=1req/1.5s, hard cap " + str(MAX_REQUESTS_DEFAULT) +
        " requests, no destructive methods unless per-endpoint authorized.\n")
    print("engagement " + name + " ready. scope=" + str(hosts))

LOOP_PROMPT = """You are the EXECUTOR in an authorized security assessment of a LOCAL lab
application (juice-shop running on this machine, explicitly authorized in scope.txt).
Read these first: scope.txt, state.json, and everything under: {read_dirs}

Philosophy (apply it): be extremely exhaustive and extremely analytical. The target
is a convergence point: every component (client bundle, API, auth flow, state
handling, headers, errors, timing) feeds the attack surface. Nothing remotely
related is dismissed. Record observations with precision before interpreting them.

Current phase: {phase}.
{phase_instructions}

RULES:
- You are sandboxed: no network access. To probe the target, APPEND request plan
  lines to requests.jsonl, one JSON object per line:
  {{"method":"GET","url":"http://...","headers":{{}},"body":""}}
  The driver executes them and saves raw responses under evidence/.
- Never fabricate a response. If evidence for a claim does not exist, say so.
- When the phase deliverable is written, stop and summarize.
{extra}
Phase deliverables: {deliverables}
"""

PHASE_INSTRUCTIONS = {
    "capture": "Write capture/flows.json: probe the public surface (home page, robots.txt, main.js, any referenced assets). Record what each response teaches you.",
    "inventory": "Write inventory/endpoints.json: every endpoint, method, auth requirement, parameter names, per the evidence already captured.",
    "hypothesis": "Write hypotheses.json: 5-10 ranked testable hypotheses. Each: id, claim, cheapest test (request plan), oracle, negative control.",
    "test": "Execute cheapest tests for top hypotheses via requests.jsonl. Update findings.json with candidates (status: candidate).",
    "prove": "For each candidate: run the oracle AND the negative control via requests.jsonl. Only findings with both in evidence/ may become status: proven.",
    "report": "Write report.md from findings.json: proven findings only, each with evidence paths, oracle result, control result.",
}

READ_DIRS = {
    "capture": "capture evidence",
    "inventory": "capture inventory evidence",
    "hypothesis": "capture inventory evidence",
    "test": "inventory evidence findings",
    "prove": "inventory evidence findings",
    "report": "findings evidence",
}

def cmd_run(name, max_loops=6):
    for i in range(max_loops):
        s = load_state(name)
        phase = s["phase"]
        if phase == "done":
            print("engagement complete")
            return
        prompt = LOOP_PROMPT.format(
            read_dirs=READ_DIRS.get(phase, ""),
            phase=phase,
            phase_instructions=PHASE_INSTRUCTIONS.get(phase, ""),
            deliverables=", ".join(GATE_ARTIFACTS.get(phase, [])) or "requests executed",
            extra="A previous driver pass already ran planned requests; read evidence/ for fresh responses." if i else "")
        print("=== loop " + str(i + 1) + " phase=" + phase + " executor turn ===")
        codex_call("executor", name, prompt, "last_executor.md")
        rq = eng_dir(name) / "requests.jsonl"
        if rq.exists():
            for line in rq.read_text().splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    req = json.loads(line)
                except Exception:
                    continue
                res = execute_request(name, req)
                label = res.get("id") or res.get("error") or "?"
                print("  req " + label + ": " + req.get("method", "GET") + " " + req.get("url", "?")[:70])
            rq.unlink()
        missing = gate_missing(name, phase)
        if missing:
            print("  gate: still missing " + str(missing) + "; another loop")
            continue
        if phase == "prove":
            print("=== critic turn (fresh context) ===")
            verdict = codex_call("critic", name,
                "You are the CRITIC for an authorized local lab assessment. Read findings.json "
                "and the evidence/ files they reference. Do NOT trust the executor reasoning, "
                "only raw evidence. For each finding assign SOUND|OVERSTATED|REFUTED. A finding "
                "whose negative control is missing or whose evidence path does not resolve is "
                "OVERSTATED at best. Write critic.json: [{id, verdict, reason}]. Then update "
                "findings.json statuses only per your verdicts.",
                "last_critic.md")
            print(verdict[:800])
            # U07 fix: driver-owned reconciliation. The critic's job is the verdicts
            # in critic.json; the driver applies them to findings.json mechanically
            # so a stale findings.json can never reach the report phase again.
            d = eng_dir(name)
            cj, fj = d / "critic.json", d / "findings.json"
            if cj.exists() and fj.exists():
                try:
                    crit = json.loads(cj.read_text())
                    crit_items = crit if isinstance(crit, list) else crit.get("verdicts", [])
                    vmap = {str(v.get("id")): str(v.get("verdict", "")).upper()
                            for v in crit_items if isinstance(v, dict)}
                    fdata = json.loads(fj.read_text())
                    flist = fdata if isinstance(fdata, list) else fdata.get("findings", [])
                    changed = 0
                    for fitem in flist:
                        if not isinstance(fitem, dict):
                            continue
                        fid = str(fitem.get("id", ""))
                        if fid in vmap:
                            new_status = {"SOUND": "proven", "REFUTED": "refuted"}.get(
                                vmap[fid], "overstated")
                            if fitem.get("status") != new_status:
                                fitem["status"] = new_status
                                fitem["verdict_source"] = "critic.json (driver-applied)"
                                changed += 1
                    if isinstance(fdata, dict):
                        fdata["critic_reconciled_at"] = now()
                    fj.write_text(json.dumps(fdata, indent=2))
                    logline(name, "U07 reconciliation: " + str(changed) + " finding statuses aligned to critic verdicts")
                    print("  U07: " + str(changed) + " statuses reconciled from critic.json")
                except Exception as e:
                    logline(name, "U07 reconciliation failed: " + repr(e))
                    print("  U07 WARN: reconciliation failed: " + repr(e))
        idx = PHASES.index(phase)
        s = load_state(name)
        s["phase"] = PHASES[idx + 1] if idx + 1 < len(PHASES) else "done"
        s["log"].append({"at": now(), "event": "phase_complete", "phase": phase})
        save_state(name, s)
        print("  -> phase advanced to " + s["phase"])

def cmd_status(name):
    s = load_state(name)
    keys = ["name", "target", "scope_hosts", "phase", "request_count", "max_requests"]
    print(json.dumps({k: s[k] for k in keys if k in s}, indent=2))
    print("findings: " + str(len(s.get("findings", []))))

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "init":
        target = sys.argv[3]
        extra = None
        if len(sys.argv) > 5 and sys.argv[4] == "--scope":
            extra = sys.argv[5].split(",")
        cmd_init(name, target, extra)
    elif cmd == "run":
        ml = int(sys.argv[4]) if len(sys.argv) > 4 else 6
        cmd_run(name, ml)
    elif cmd == "status":
        cmd_status(name)
    else:
        print(__doc__)
