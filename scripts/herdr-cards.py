#!/usr/bin/env python3
"""Agent card tokens for the herdr sidebar.

Runs as a ui.tab_bar_right command entry (every 2s) and prints nothing, so the tab bar entry
stays hidden. Each tick it reads herdr's live snapshot and gives every agent pane:

  $badge      [WORK] 4m / [IDLE] 12m zᶻ / [DONE] 1m ✓ / [WAIT] 30s !  (time in that state)
  $desc       the agent's terminal title (Claude's session name), shortened
  $hr         a dim rule under the card

config.toml colors the badge by state. Only changed values are reported.
"""
import json
import os
import subprocess
import time

BADGES = {"working": ("[WORK]", ""), "blocked": ("[WAIT]", " !"), "done": ("[DONE]", " ✓"), "idle": ("[IDLE]", " zᶻ")}
HR = "┄" * 40
CACHE = os.path.expanduser("~/.cache/herdr-progress/cards.last")


def ago(seconds):
    s = int(max(0, seconds))
    if s < 60:
        return f"{s // 10 * 10}s"  # tens of seconds, so the badge changes at most every 10s
    if s < 3600:
        return f"{s // 60}m"
    if s < 86400:
        return f"{s // 3600}h"
    return f"{s // 86400}d"


def short(text, n=24):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def tokens_for(agent, since):
    status = agent.get("agent_status", "unknown")
    out = {}
    label, tail = BADGES.get(status, ("[ ?? ]", ""))
    out["badge"] = f"{label} {ago(time.time() - since)}{tail}"
    out["desc"] = short(agent.get("terminal_title_stripped", ""))
    out["hr"] = HR
    return out


def main():
    try:
        snap = json.loads(subprocess.run(["herdr", "api", "snapshot"], capture_output=True, text=True, timeout=2).stdout)["result"]["snapshot"]
    except Exception:
        return
    try:
        last = json.load(open(CACHE))
    except Exception:
        last = {}
    now = {}
    for agent in snap.get("agents", []):
        pane = agent.get("pane_id")
        if not pane:
            continue
        prev = last.get(pane, {})
        status = agent.get("agent_status", "unknown")
        since = prev.get("_since", time.time()) if prev.get("_status") == status else time.time()
        toks = tokens_for(agent, since)
        now[pane] = dict(toks, _status=status, _since=since)
        changed = {k: v for k, v in toks.items() if prev.get(k) != v}
        if not changed:
            continue
        items = list(changed.items())
        for start in range(0, len(items), 16):  # herdr takes at most 16 tokens per report
            cmd = ["herdr", "pane", "report-metadata", pane, "--source", "herdr-cards", "--seq", str(time.time_ns())]
            for k, v in items[start:start + 16]:
                cmd += ["--token", f"{k}={v}"] if v else ["--clear-token", k]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(now, open(CACHE, "w"))
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
