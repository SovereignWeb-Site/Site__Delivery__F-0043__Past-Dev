#!/usr/bin/env python3
"""vault2past: turn an sgit vault's history into past.dev ingests, then score recalls.

The vault stays the record; past.dev is an index built from it, and can be rebuilt.

  python3 vault2past.py plan   <vault_dir> <label> [--mode append|replace] [--identity ID] [--audience SLUG]
  python3 vault2past.py ingest <vault_dir> <label> [same options]      # needs PAST_API_KEY
  python3 vault2past.py ask    <questions.json> [--identity ID]         # needs PAST_API_KEY
  python3 vault2past.py forget <source_id>                              # needs PAST_API_KEY

mode append:  one data point per file per commit (id = label__path__commit): history kept in past.dev
mode replace: one data point per file (id = label__path): a new revision replaces the old one
Event time comes from an `occurred:` line in the file's front matter, else the commit time.
"""
import json, os, re, subprocess, sys, urllib.request

API = "https://api.past.dev/api/v1"

def sh(args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout

def revisions(vault):
    """Yield (commit, path, text-or-None) for every file a commit added, changed or deleted.
    File content at each commit is read by reverting a throwaway copy of the vault."""
    import shutil, tempfile
    log = json.loads(sh(["sgit", "history", "log", "--json"], vault))
    tmp = tempfile.mkdtemp(prefix="v2p-"); work = os.path.join(tmp, "v")
    shutil.copytree(vault, work)
    try:
        for c in log["commits"]:
            changed = c["files_added"] + c["files_modified"]
            if changed:
                sh(["sgit", "history", "revert", "--commit", c["commit_id"], "--force", ".", *changed], work)
            for p in changed:
                yield c, p, open(os.path.join(work, p), encoding="utf-8").read()
            for p in c["files_deleted"]:
                yield c, p, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def payloads(vault, label, mode, identity, audience):
    for c, path, text in revisions(vault):
        slug = path.replace("/", "__")
        sid = f"{label}__{slug}" + (f"__{c['commit_id'][-12:]}" if mode == "append" else "")
        if text is None:
            yield {"delete": sid, "path": path, "commit": c["commit_id"]}; continue
        m = re.search(r"^occurred:\s*(\S+)", text, re.M)
        body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S).strip()
        p = {"id": sid, "content": body, "label": path,
             "timestamp": m.group(1) if m else c["timestamp_iso"], "identity": identity,
             "metadata": {"vault": label, "path": path, "commit": c["commit_id"], "mode": mode}}
        if audience: p["audience"] = audience
        yield p

def credits(p):
    return max(1, -(-len(p["content"].encode()) // 350))

def call(method, route, body=None):
    key = os.environ.get("PAST_API_KEY") or sys.exit("PAST_API_KEY is not set")
    req = urllib.request.Request(API + route, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")

def opt(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in ("plan", "ingest"):
        vault, label = sys.argv[2], sys.argv[3]
        ps = list(payloads(vault, label, opt("--mode", "append"), opt("--identity", "newsroom-poc"), opt("--audience")))
        total = 0
        for p in ps:
            if "delete" in p:
                print(f"DELETE {p['delete']}")
                if cmd == "ingest": call("DELETE", f"/data-points/{p['delete']}")
                continue
            total += credits(p)
            print(f"{p['timestamp']}  {p['id']}  ({credits(p)} cr)  {p['content'][:70]}")
            if cmd == "ingest":
                r = call("POST", "/ingest", p); print("   ->", r.get("status"), r.get("ingestionId"))
        print(f"{len(ps)} data points, about {total} credits to ingest")
    elif cmd == "ask":
        qs = json.load(open(sys.argv[2])); ident = opt("--identity", "newsroom-poc"); score = []
        for q in qs:
            body = {"query": q["query"], "identity": q.get("identity", ident), "level": "low", "limit": 10}
            if q.get("as_of"): body["queryTimestamp"] = q["as_of"]
            r = call("POST", "/recall", body)
            top = " ".join(x.get("content", "") for x in r.get("results", [])[:3])
            ok = all(e.lower() in top.lower() for e in q.get("expect", []))
            bad = any(e.lower() in top.lower() for e in q.get("expect_not", []))
            score.append({"id": q["id"], "pass": ok and not bad, "top": top[:300],
                          "superseded": [x["artifact"].get("supersededAt") for x in r.get("results", [])[:3] if x.get("artifact")],
                          "sources": [s["sourceId"] for x in r.get("results", [])[:3] for s in x.get("sources", [])]})
            print(("PASS " if score[-1]["pass"] else "FAIL ") + q["id"])
        json.dump(score, open(sys.argv[2].replace(".json", ".results.json"), "w"), indent=1)
        print(f"{sum(s['pass'] for s in score)}/{len(score)} passed")
    elif cmd == "forget":
        print(call("DELETE", f"/data-points/{sys.argv[2]}"))
