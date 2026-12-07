r"""Per-session maintenance for the Roblox skills.

    python session_runner.py            # run all steps, print what changed
    python session_runner.py --quiet    # no output

This is the pack's per-session hook point: Claude Code runs it at the start
of each dev session (wired into Claude Code on first use of the pack). The
pack builds one section per session and hands off between sessions in a
HANDOFF.md; this runner surfaces the active game's handoff at session start
so a cold session picks up where the last one left off. Returns an empty
string when there is nothing to say.
"""
import os
import sys
import time
from pathlib import Path

HOME = Path.home()
HANDOFF_MAX_AGE_DAYS = 30


def remind_active_game() -> str:
    """Print one line about the most recent game handoff, if it is fresh."""
    home = Path(os.environ.get("ROBLOX_GAMES_HOME") or (HOME / "Projects" / "Roblox-Games"))
    if not home.is_dir():
        return ""
    best = None
    for h in home.glob("*/HANDOFF.md"):
        try:
            mtime = h.stat().st_mtime
        except OSError:
            continue
        if best is None or mtime > best[0]:
            best = (mtime, h)
    if best is None:
        return ""
    if (time.time() - best[0]) / 86400 > HANDOFF_MAX_AGE_DAYS:
        return ""  # stale handoff - do not nag about finished projects
    when = time.strftime("%Y-%m-%d", time.localtime(best[0]))
    return f"Active game handoff: {best[1].parent.name} (updated {when}). If the user continues this game, read that HANDOFF.md before anything else."


STEPS = [
    remind_active_game,
]


def main() -> int:
    quiet = "--quiet" in sys.argv
    for step in STEPS:
        try:
            detail = step()
        except Exception:  # one step must never block the others
            detail = ""
        if detail and not quiet:
            print(detail)
    return 0


if __name__ == "__main__":
    sys.exit(main())
