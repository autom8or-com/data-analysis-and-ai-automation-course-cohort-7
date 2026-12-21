"""Mechanical steps of the Phase 3 (n8n) content pipeline.

Every judgement call — what a workflow should do, what a slide should say — is the
skill's job. Everything that can be done the same way every time lives here, so the
skills call tested code instead of re-deriving it.

  python pipeline.py next-week                      lowest week without both decks built
  python pipeline.py context N                      week N curriculum → .pipeline-cache JSON + week extract
  python pipeline.py scaffold N                     create the week folder tree (.gitkeep in empty leaves)
  python pipeline.py checkpoint init|show N         create / print the generation state
  python pipeline.py checkpoint set N KEY VALUE     KEY is a dotted path, VALUE is JSON (or a bare string)
  python pipeline.py pin TAB [--limit K]            reference-workbook rows as n8n pin data
  python pipeline.py export RAW OUT [--name NAME]   clean an n8n workflow for the repo (no credentials, no pins)
  python pipeline.py scan PATH...                   fail if a workflow JSON carries a credential or secret
  python pipeline.py check EXECUTION SPEC           assert a test run's node outputs against a spec

Run from anywhere; paths resolve from the repository root.
"""
import argparse
import copy
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PHASE = os.path.join(ROOT, "curriculum", "phase-3-ai-automation")
CURRICULUM = os.path.join(PHASE, "teaching-curriculum.md")
WEEKS_DIR = os.path.join(PHASE, "weeks-01-08-teaching")
SLIDES = os.path.join(PHASE, "tools", "slides")
CACHE = os.path.join(ROOT, ".pipeline-cache")
DAYS = {"wed": "01-wednesday", "thu": "02-thursday"}

# Week folder slugs — the single source of truth for Phase 3 folder and branch names.
SLUGS = {
    1: "week-01-credentials-and-first-workflows",
    2: "week-02-workflow-essentials-and-ai-content",
    3: "week-03-marketing-leads-and-follow-up",
    4: "week-04-revenue-orders-and-invoices",
    5: "week-05-operations-inventory-and-delivery",
    6: "week-06-ai-agents",
    7: "week-07-integration-and-capstone-kickoff",
    8: "week-08-capstone-build-and-presentations",
}

SECRET_PATTERNS = {  # kept in step with .github/workflows/phase3-slides-qa.yml
    "OpenRouter key": r"sk-or-[A-Za-z0-9-]{20,}",
    "OpenAI-style key": r"sk-[A-Za-z0-9]{32,}",
    "Telegram bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "Google client secret": r"GOCSPX-[A-Za-z0-9_-]{20,}",
    "Google OAuth token": r"ya29\.[A-Za-z0-9_-]{20,}",
}


def week_path(n):
    return os.path.join(WEEKS_DIR, SLUGS[n])


def rel(p):
    return os.path.relpath(p, ROOT)


# ── next-week ──────────────────────────────────────────────────────────────
def next_week():
    for n in sorted(SLUGS):
        built = all(os.path.exists(os.path.join(week_path(n), d, "slides", "deck.html")) for d in DAYS.values())
        if not built:
            return n
    return None


# ── context ────────────────────────────────────────────────────────────────
SECTION_RE = re.compile(r"^\*\*(Learning Objectives|Content|Live Demo|Student Practice|Wednesday Practice Questions|"
                        r"Homework[^*]*|Format|Checkpoint[^*]*|Presentations[^*]*|Course Close[^*]*)[:]?\*\*:?\s*(.*)$")


def split_sessions(week_md):
    """Return {'wed': {...}, 'thu': {...}} parsed from one '# Week N' block."""
    out = {}
    parts = re.split(r"^### Session \d+ \((Wed|Thu)\): (.+)$", week_md, flags=re.M)
    # parts = [preamble, day, title, body, day, title, body, ...]
    for i in range(1, len(parts), 3):
        day, title, body = parts[i].lower(), parts[i + 1].strip(), parts[i + 2]
        sections, current = {}, None
        for line in body.splitlines():
            m = SECTION_RE.match(line.strip())
            if m:
                current = m.group(1).strip()
                sections[current] = (m.group(2) + "\n") if m.group(2) else ""
            elif current:
                sections[current] += line + "\n"
        sections = {k: v.strip().rstrip("-").strip() for k, v in sections.items()}
        bullets = lambda s: [re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", l).strip() for l in s.splitlines()
                             if re.match(r"^\s*(?:[-*]|\d+\.)\s+", l)]
        out[day] = {
            "title": title,
            "objectives": bullets(sections.get("Learning Objectives", "")),
            "sections": sections,
            "homework": next((v for k, v in sections.items() if k.startswith("Homework")), ""),
        }
    return out


def context(n):
    md = open(CURRICULUM, encoding="utf-8").read()
    m = re.search(rf"^# Week {n}: (.+?)$(.*?)(?=^# Week {n + 1}:|^# ASSESSMENT|\Z)", md, flags=re.M | re.S)
    if not m:
        sys.exit(f"Week {n} not found in {rel(CURRICULUM)}")
    title, body = m.group(1).strip(), m.group(2)
    sys.path.insert(0, SLIDES)
    import data  # reference workbook figures
    bundle = {
        "schema_version": "1.0",
        "week_number": n,
        "week_slug": SLUGS[n],
        "topic_name": title,
        "branch_name": f"content/n8n-{SLUGS[n]}",
        "week_path": rel(week_path(n)),
        "sessions": split_sessions(body),
        "workbook": {
            "tabs": {t: {"rows": len(r), "columns": data.COLUMNS[t]} for t, r in data.ROWS.items()},
            "low_stock": [{k: p[k] for k in ("product_id", "name", "stock_on_hand", "reorder_level")} for p in data.LOW],
            "total_stock_value": data.TOTAL_STOCK_VALUE,
            "note": "Every figure on a slide or in a validation spec must be computed from resources/ready-delight-workbook via tools/slides/data.py.",
        },
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    os.makedirs(CACHE, exist_ok=True)
    out = os.path.join(CACHE, f"n8n-week-{n:02d}-context.json")
    json.dump(bundle, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.makedirs(week_path(n), exist_ok=True)
    extract = os.path.join(week_path(n), "teaching-curriculum.md")
    open(extract, "w", encoding="utf-8").write(f"# Week {n}: {title}\n{body.rstrip()}\n")
    print(f"context → {rel(out)}\nweek extract → {rel(extract)}")
    for d, s in bundle["sessions"].items():
        print(f"  {d}: {s['title']} · {len(s['objectives'])} objectives · sections: {', '.join(s['sections'])}")


# ── scaffold ───────────────────────────────────────────────────────────────
def scaffold(n):
    leaves = ["lecture-materials/workflows", "exercises", "solutions", "slides"]
    for d in DAYS.values():
        for leaf in leaves:
            p = os.path.join(week_path(n), d, leaf)
            os.makedirs(p, exist_ok=True)
            if not os.listdir(p):
                open(os.path.join(p, ".gitkeep"), "w").close()
    print(f"scaffolded {rel(week_path(n))}")


# ── checkpoint ─────────────────────────────────────────────────────────────
def state_path(n):
    return os.path.join(CACHE, f"n8n-week-{n:02d}-generation-state.json")


def checkpoint_init(n):
    p = state_path(n)
    if os.path.exists(p):
        print(f"exists: {rel(p)}")
        return
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    state = {
        "schema_version": "1.0", "week_number": n, "week_slug": SLUGS[n],
        "branch_name": f"content/n8n-{SLUGS[n]}", "started_at": now, "last_updated": now,
        "pipeline_status": "in_progress",
        "context": False,
        "workflows": {},   # key → {status, n8n_id, kind, day, attempts, export, validation}
        "slides": {"wed": {"status": "pending", "attempts": 0}, "thu": {"status": "pending", "attempts": 0}},
        "live_run": {"status": "skipped_until_enabled"},
        "lesson_plans_written": False,
        "publishing": {"gitignore_updated": False, "gitkeep_removed": False, "drive_uploaded": False,
                       "drive_url_written": False, "git_committed": False, "git_pushed": False,
                       "pr_created": False, "telegram_sent": False},
    }
    os.makedirs(CACHE, exist_ok=True)
    json.dump(state, open(p, "w"), indent=2)
    print(f"created {rel(p)}")


def checkpoint_set(n, key, value):
    p = state_path(n)
    state = json.load(open(p))
    try:
        value = json.loads(value)
    except json.JSONDecodeError:
        pass
    node = state
    parts = key.split(".")
    for k in parts[:-1]:
        node = node.setdefault(k, {})
    node[parts[-1]] = value
    state["last_updated"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    json.dump(state, open(p, "w"), indent=2)
    print(f"{key} = {json.dumps(value)}")


# ── pin data ───────────────────────────────────────────────────────────────
def pin(tab, limit=None):
    sys.path.insert(0, SLIDES)
    import data
    rows = data.ROWS[tab][:limit] if limit else data.ROWS[tab]
    items = [{"json": {"row_number": i + 2, **{k: v for k, v in r.items() if k not in ("stock_value", "low")}}}
             for i, r in enumerate(rows)]
    print(json.dumps(items, ensure_ascii=False))


# ── export + scan ──────────────────────────────────────────────────────────
def secrets_in(text, wf):
    found = []
    if any("credentials" in n for n in wf.get("nodes", [])):
        found.append("a node still carries a credentials block")
    for name, pat in SECRET_PATTERNS.items():
        if re.search(pat, text):
            found.append(f"looks like it contains a {name}")
    return found


def export(raw, out, name=None):
    doc = json.load(open(raw, encoding="utf-8"))
    wf = doc.get("workflow", doc)  # accepts get_workflow_details output or a bare workflow
    settings = {k: v for k, v in wf.get("settings", {}).items() if k in ("executionOrder", "timezone")}
    clean = {"name": name or wf["name"], "nodes": [], "connections": wf["connections"], "pinData": {},
             "settings": settings, "meta": {"templateCredsSetupCompleted": False}}
    for node in wf["nodes"]:
        node = copy.deepcopy(node)
        node.pop("credentials", None)
        clean["nodes"].append(node)
    text = json.dumps(clean, ensure_ascii=False, indent=2) + "\n"
    problems = secrets_in(text, clean)
    if problems:
        sys.exit(f"refusing to write {out}: " + "; ".join(problems))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write(text)
    print(f"exported {len(clean['nodes'])} nodes → {rel(os.path.abspath(out))}")


def scan(paths):
    files = []
    for p in paths:
        files += glob.glob(os.path.join(p, "**", "*.json"), recursive=True) if os.path.isdir(p) else [p]
    bad = []
    for f in files:
        text = open(f, encoding="utf-8").read()
        bad += [f"{rel(os.path.abspath(f))}: {m}" for m in secrets_in(text, json.loads(text))]
    print(f"scanned {len(files)} files")
    for b in bad:
        print("SECRET:", b)
    sys.exit(1 if bad else 0)


# ── check a test run against a spec ────────────────────────────────────────
def node_items(run_data, node, output=0):
    runs = run_data.get(node)
    if not runs:
        return None
    main = runs[0].get("data", {}).get("main", [])
    return [i.get("json", {}) for i in (main[output] if len(main) > output and main[output] else [])]


def check(execution, spec_path):
    ex = json.load(open(execution, encoding="utf-8"))
    run_data = (ex.get("data") or ex).get("resultData", {}).get("runData", {})
    status = (ex.get("execution") or {}).get("status")
    spec = json.load(open(spec_path, encoding="utf-8"))
    fails, passes = [], 0
    if status and status != "success" and spec.get("expect_status", "success") == "success":
        fails.append(f"execution status is {status}")
    for c in spec["checks"]:
        node, out = c["node"], c.get("output", 0)
        items = node_items(run_data, node, out)
        label = f"{node}[{out}]"
        if "ran" in c:
            ran = node in run_data
            (passes := passes + 1) if ran == c["ran"] else fails.append(f"{node}: expected ran={c['ran']}, got {ran}")
            if not c["ran"]:
                continue
        if items is None:
            fails.append(f"{label}: node did not run")
            continue
        if "items" in c:
            if len(items) == c["items"]:
                passes += 1
            else:
                fails.append(f"{label}: expected {c['items']} items, got {len(items)}")
        if "field" in c:
            vals = [i.get(c["field"]) for i in items]
            first = vals[0] if vals else None
            if "equals" in c:
                ok = first == c["equals"]
                passes += ok
                ok or fails.append(f"{label}.{c['field']}: expected {c['equals']!r}, got {first!r}")
            if "length" in c:
                ok = isinstance(first, list) and len(first) == c["length"]
                passes += ok
                ok or fails.append(f"{label}.{c['field']}: expected a list of {c['length']}, got {first!r:.120}")
            for want in c.get("contains", []):
                ok = want in json.dumps(vals, ensure_ascii=False)
                passes += ok
                ok or fails.append(f"{label}.{c['field']}: missing {want!r}")
            for avoid in c.get("excludes", []):
                ok = avoid not in json.dumps(vals, ensure_ascii=False)
                passes += ok
                ok or fails.append(f"{label}.{c['field']}: must not contain {avoid!r}")
    print(f"{passes} checks passed, {len(fails)} failed")
    for f in fails:
        print("FAIL:", f)
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("next-week")
    for c in ("context", "scaffold"):
        sub.add_parser(c).add_argument("week", type=int)
    cp = sub.add_parser("checkpoint")
    cp.add_argument("action", choices=["init", "show", "set"])
    cp.add_argument("week", type=int)
    cp.add_argument("key", nargs="?")
    cp.add_argument("value", nargs="?")
    p = sub.add_parser("pin")
    p.add_argument("tab")
    p.add_argument("--limit", type=int)
    e = sub.add_parser("export")
    e.add_argument("raw")
    e.add_argument("out")
    e.add_argument("--name")
    s = sub.add_parser("scan")
    s.add_argument("paths", nargs="+")
    k = sub.add_parser("check")
    k.add_argument("execution")
    k.add_argument("spec")
    a = ap.parse_args()

    if a.cmd == "next-week":
        n = next_week()
        print(n if n else "all weeks built")
    elif a.cmd == "context":
        context(a.week)
    elif a.cmd == "scaffold":
        scaffold(a.week)
    elif a.cmd == "checkpoint":
        if a.action == "init":
            checkpoint_init(a.week)
        elif a.action == "show":
            print(open(state_path(a.week)).read())
        else:
            checkpoint_set(a.week, a.key, a.value)
    elif a.cmd == "pin":
        pin(a.tab, a.limit)
    elif a.cmd == "export":
        export(a.raw, a.out, a.name)
    elif a.cmd == "scan":
        scan(a.paths)
    elif a.cmd == "check":
        check(a.execution, a.spec)


if __name__ == "__main__":
    main()
