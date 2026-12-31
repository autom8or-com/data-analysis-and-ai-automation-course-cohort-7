"""Build session slide decks into the week folders, and the Setup deck into resources/setup.

Usage:  python3 build.py            # every session in SESSIONS
        python3 build.py w01_wed    # one session (or: setup)
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "content"))
from deck import render  # noqa: E402

PHASE = os.path.abspath(os.path.join(HERE, "..", ".."))
WEEKS = os.path.join(PHASE, "weeks-01-08-teaching")

DAYS = {"wed": "01-wednesday", "thu": "02-thursday"}


def discover():
    """session module → (week folder, day folder), from content/wNN_{wed,thu}.py and the week folders on disk."""
    found = {}
    for f in sorted(os.listdir(os.path.join(HERE, "content"))):
        m = __import__("re").match(r"w(\d{2})_(wed|thu)\.py$", f)
        if not m:
            continue
        weeks = [d for d in os.listdir(WEEKS) if d.startswith(f"week-{m.group(1)}-")] if os.path.isdir(WEEKS) else []
        if weeks:
            found[f[:-3]] = (sorted(weeks)[0], DAYS[m.group(2)])
    return found


# session module → (week folder, day folder)
SESSIONS = discover()
# the Setup deck belongs to no lesson, so it sits beside the setup guides (resources/ is in the app's image)
SETUP_DECK = os.path.join(PHASE, "resources", "setup", "slides", "deck.html")


def deck_path(name):
    return SETUP_DECK if name == "setup" else os.path.join(WEEKS, *SESSIONS[name], "slides", "deck.html")


def build(name):
    mod = importlib.import_module(name)
    out = deck_path(name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(render(mod.META, mod.SLIDES))
    print(f"{name}: {len(mod.SLIDES)} slides → {os.path.relpath(out, PHASE)}")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["setup", *SESSIONS]:
        build(n)
