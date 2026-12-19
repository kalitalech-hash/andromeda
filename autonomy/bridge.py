#!/usr/bin/env python3
"""Private GitHub issue inbox and durable research journal. No public writes."""
import json
import os
from pathlib import Path
import re
import sys
import urllib.parse
from unittest.mock import Mock
import tempfile

import agent

PREFIX = "[ANDROMEDA]"
ROOT = agent.ROOT

def select_task(issues, owner, state):
    answered = state.get("answered_assignments", {})
    for issue in sorted(issues, key=lambda x: x.get("number", 0)):
        number = issue.get("number")
        title = issue.get("title", "")
        if (issue.get("state") != "open" or "pull_request" in issue
                or issue.get("user", {}).get("login", "").casefold() != owner.casefold()
                or not isinstance(number, int) or number < 1
                or str(number) in answered or not title.startswith(PREFIX)):
            continue
        failures = sum(1 for c in state["cycles"] if c.get("assignment", {}).get("number") == number
                       and c.get("status") in ("failed", "reserved", "rest"))
        if failures >= 3:
            continue
        return {"number": number, "title": title[len(PREFIX):].strip()[:200],
                "body": (issue.get("body") or "")[:4000]}
    return None

def github_get(repo, token, suffix=""):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository")
    return agent.request_json("https://api.github.com/repos/" + repo + suffix,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "AndromedaPrivateBridge/0.6"})

def inbox(repo, token):
    meta = github_get(repo, token)
    if meta.get("private") is not True:
        raise RuntimeError("Private repository required")
    owner = meta["owner"]["login"]
    issues = []
    for page in range(1, 6):
        params = urllib.parse.urlencode({"state":"open", "sort":"created", "direction":"asc",
                                         "per_page":100, "page":page})
        items = github_get(repo, token, "/issues?" + params)
        issues.extend(items)
        if len(items) < 100:
            break
    return owner, issues

def write_outbox(state, runtime):
    if not state["cycles"]:
        return
    run = state["cycles"][-1]
    agent.save_state(runtime / "outbox" / "latest.json", run)
    if run.get("assignment") and run.get("status") == "complete":
        number = run["assignment"]["number"]
        agent.save_state(runtime / "outbox" / ("issue-" + str(number) + ".json"), run)
    recent = [c for c in state["cycles"] if c.get("status") == "complete" and c.get("note")]
    agenda = [{"cycle_id": c["id"], "timestamp": c["timestamp"],
               "question": c["note"]["next_question"], "hypothesis": c["note"]["hypothesis"]}
              for c in recent[-10:]]
    agent.save_state(runtime / "agenda.json", {"provisional": True, "recent_questions": agenda})

def main():
    if "--self-test" in sys.argv:
        return self_test()
    repo, token = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("GH_TOKEN")
    model, key = os.environ.get("OPENAI_MODEL"), os.environ.get("OPENAI_API_KEY")
    if not all((repo, token, model, key)):
        print("Missing configuration; no model requests made.")
        return 2
    owner, issues = inbox(repo, token)
    runtime = ROOT / "runtime"
    path = runtime / "state.json"
    state = agent.load_state(path)
    if not path.exists() and os.environ.get("ANDROMEDA_ALLOW_FRESH_STATE") != "true":
        print("First state initialization requires explicit opt-in.")
        return 2
    task = select_task(issues, owner, state)
    result = agent.cycle(path, model, key, os.environ.get("CROSSREF_CONTACT", ""),
                         os.environ.get("GITHUB_SHA", "unknown"), assignment=task)
    if result != "limit":
        write_outbox(agent.load_state(path), runtime)
    print("Private cycle status:", result)
    return 1 if result == "failed" else 0

def self_test():
    def issue(n, login="owner", title="[ANDROMEDA] Test"):
        return {"number":n,"state":"open","user":{"login":login},"title":title,"body":"Synthetic task"}
    state = {"cycles": [], "answered_assignments": {"2":"previous"}}
    assert select_task([issue(4),issue(2),issue(1,"stranger"),issue(3,title="Other")], "owner", state)["number"] == 4
    assert select_task([issue(2)], "owner", state) is None
    state["cycles"] = [{"assignment":{"number":4},"status":"failed"}] * 3
    assert select_task([issue(4)], "owner", state) is None
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.json"
        plan = {"action":"review","reason":"test","query":""}
        note = {"hypothesis":"test","assessment":"test","limitations":"test","next_question":"test",
                "message_to_controller":"test response","source_ids":[]}
        caller = Mock(side_effect=[(plan,{}),(note,{})])
        task = select_task([issue(5)], "owner", {"cycles":[]})
        assert agent.cycle(path,"mock","dummy","",model_call=caller,assignment=task) == "complete"
        assert caller.call_args_list[0].args[4]["controller_assignment"] == task
        state = agent.load_state(path)
        assert "5" in state["answered_assignments"]
        assert select_task([issue(5)],"owner",state) is None
        write_outbox(state,Path(tmp))
        assert json.loads((Path(tmp)/"outbox"/"issue-5.json").read_text())["note"] == note
    print("Private bridge offline tests passed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
