#!/usr/bin/env python3
"""Astra 6.3 Fleet team roster manager (stdlib only).

Source of truth for team membership: ~/.astra-6-3-fleet/team.json (override with ASTRA_FLEET_HOME).
Model ids are "<providerInstanceId>/<model>"; the model part may itself contain slashes.

Usage:
  team.py list [--json]
  team.py menu                     # print a checkable roster selection panel
  team.py init                       # create the default Astra team if missing
  team.py add <provider/model> [tier=heavy,mid,light] [cost=free|open-weight|subscription|paid]
              [tags=design,backend] [roles=any|implement,review,research,design,test]
              [effort=<value>] [maxEffort=<value>] [opt.<key>=<value> ...] [notes="..."]
  team.py set <match> key=value ...  # same keys as add, plus status=active|probation|benched
              # identity can be changed with id=<provider/model>, or provider=<id> model=<name>
  team.py remove <match> [<match> ...]
  team.py bench <match> / unbench <match>
  team.py leader <provider/model>@<effort>
  team.py policy [budget=quality-first|balanced|economy] [prs=leader-merges|user-merges|no-prs]
                 [data=any|non-sensitive|never] [offlimits=path1,path2]
  team.py record <match> pass|fail|escalated     # track record after a reviewed task
  team.py reset                      # back to the default team (keeps a .bak)
  team.py check                      # validate the roster and print actionable issues
<match> = exact id, or a unique substring of an id (e.g. "kimi").
"""
import json, os, sys, shutil, datetime

HOME = os.environ.get("ASTRA_FLEET_HOME") or os.path.join(os.path.expanduser("~"), ".astra-6-3-fleet")
PATH = os.path.join(HOME, "team.json")
TIERS = ("heavy", "mid", "light")
COSTS = ("free", "open-weight", "subscription", "paid")
STATUSES = ("active", "probation", "benched")
ROLES = ("any", "implement", "review", "research", "design", "test")
OPEN_WEIGHT_HINTS = ("kimi", "moonshot", "glm", "qwen", "deepseek", "llama", "gemma", "devstral",
                     "codestral", "mixtral", "step-", "stepfun", "hy3", "hy4", "minimax", "gpt-oss",
                     "nemotron", "phi-", "olmo")


def today():
    return datetime.date.today().isoformat()


def default_team():
    astra = lambda prov, tiers, notes: {
        "id": f"{prov}/gpt-6.3-astra", "provider": prov, "model": "gpt-6.3-astra",
        "tiers": tiers, "cost": "subscription", "tags": ["coding", "reasoning", "backend", "frontend-logic"],
        "roles": ["any"], "effort": None, "maxEffort": "max",
        "options": {"serviceTier": "default"}, "status": "active", "notes": notes,
        "record": {"pass": 0, "fail": 0, "escalated": 0}}
    return {
        "version": 1, "updated": today(),
        "leader": {"provider": "codex", "model": "gpt-6.3-astra", "effort": "xhigh"},
        "policy": {"budget": "balanced", "prs": "user-merges", "data": "non-sensitive", "offlimits": []},
        "members": [astra("codex", list(TIERS), "default team"),
                    astra("codex_hub", list(TIERS), "failover seat; keep serviceTier=default")],
    }


def load():
    if not os.path.exists(PATH):
        return None
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)


def save(team):
    os.makedirs(HOME, exist_ok=True)
    team["updated"] = today()
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(team, f, indent=2)
    os.replace(tmp, PATH)


def need():
    team = load()
    if team is None:
        team = default_team()
        save(team)
        print(f"(created default team at {PATH})")
    return team


def split_id(mid):
    if "/" not in mid:
        die(f"'{mid}' must be <providerInstanceId>/<model>, e.g. opencode/nvidia-kimi/kimi-k3.1-pro")
    prov, model = mid.split("/", 1)
    return prov, model


def die(msg, code=2):
    print("error: " + msg, file=sys.stderr)
    sys.exit(code)


def find(team, match):
    exact = [m for m in team["members"] if m["id"] == match]
    if exact:
        return exact[0]
    hits = [m for m in team["members"] if match.lower() in m["id"].lower()]
    if not hits:
        die(f"no member matches '{match}'")
    if len(hits) > 1:
        die(f"'{match}' is ambiguous: " + ", ".join(m["id"] for m in hits))
    return hits[0]


def parse_kv(args):
    out = {}
    for a in args:
        if "=" not in a:
            die(f"expected key=value, got '{a}'")
        k, v = a.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def apply_kv(m, kv):
    for k, v in kv.items():
        if k == "tier" or k == "tiers":
            tiers = [t.strip().lower() for t in v.split(",") if t.strip()]
            bad = [t for t in tiers if t not in TIERS]
            if bad:
                die(f"unknown tier(s) {bad}; use {TIERS}")
            m["tiers"] = tiers
        elif k == "cost":
            if v not in COSTS:
                die(f"cost must be one of {COSTS}")
            m["cost"] = v
        elif k == "tags":
            m["tags"] = [t.strip() for t in v.split(",") if t.strip()]
        elif k == "roles":
            roles = [t.strip() for t in v.split(",") if t.strip()]
            bad = [r for r in roles if r not in ROLES]
            if bad:
                die(f"unknown role(s) {bad}; use {ROLES}")
            m["roles"] = roles or ["any"]
        elif k == "effort":
            m["effort"] = v or None
        elif k == "maxEffort":
            m["maxEffort"] = v or None
        elif k == "status":
            if v not in STATUSES:
                die(f"status must be one of {STATUSES}")
            m["status"] = v
        elif k == "notes":
            m["notes"] = v
        elif k.startswith("opt."):
            key = k[4:]
            if v == "":
                m["options"].pop(key, None)
            else:
                m["options"][key] = True if v == "true" else False if v == "false" else v
        else:
            die(f"unknown key '{k}'")
    if m["cost"] in ("free", "open-weight"):
        m["effort"] = "MAX"  # rule: free/open-weight always run at maximum available effort


def guess_cost(model):
    low = model.lower()
    if "free" in low:
        return "free"
    if any(h in low for h in OPEN_WEIGHT_HINTS):
        return "open-weight"
    return "paid"


def set_identity(member, mid):
    provider, model = split_id(mid)
    member["id"] = mid
    member["provider"] = provider
    member["model"] = model


def validate(team):
    issues = []
    leader_id = f"{team.get('leader', {}).get('provider', '')}/{team.get('leader', {}).get('model', '')}"
    if not team.get("members"):
        issues.append("team has no members; the leader will work alone")
    ids = set()
    for m in team.get("members", []):
        mid = m.get("id", "")
        if not mid:
            issues.append("member has no id")
        if mid in ids:
            issues.append(f"duplicate member: {mid}")
        ids.add(mid)
        if not m.get("provider") or not m.get("model"):
            issues.append(f"{mid}: provider and model are required")
        elif mid != f"{m['provider']}/{m['model']}":
            issues.append(f"{mid}: id must equal provider/model")
        if m.get("status") not in STATUSES:
            issues.append(f"{mid}: invalid status")
        if not m.get("tiers") or not set(m.get("tiers", [])) <= set(TIERS):
            issues.append(f"{mid}: invalid tier")
        if m.get("cost") not in COSTS:
            issues.append(f"{mid}: invalid cost")
        if not m.get("roles") or not set(m.get("roles", [])) <= set(ROLES):
            issues.append(f"{mid}: at least one role is required")
        if m.get("cost") in ("free", "open-weight") and m.get("effort") != "MAX":
            issues.append(f"{mid}: free/open-weight member must use effort=MAX")
    if leader_id and not any(m.get("id") == leader_id for m in team.get("members", [])):
        issues.append(f"leader {leader_id} is not in the member list")
    policy = team.get("policy", {})
    if policy.get("budget") not in ("quality-first", "balanced", "economy"):
        issues.append("policy.budget must be quality-first, balanced, or economy")
    if policy.get("prs") not in ("leader-merges", "user-merges", "no-prs"):
        issues.append("policy.prs must be leader-merges, user-merges, or no-prs")
    if policy.get("data") not in ("any", "non-sensitive", "never"):
        issues.append("policy.data must be any, non-sensitive, or never")
    if team.get("leader", {}).get("effort") not in ("low", "medium", "high", "xhigh", "max", "ultra", "persistent"):
        issues.append("leader.effort is invalid")
    return issues


def fmt_effort(m):
    if m.get("effort") == "MAX":
        return f"MAX({m.get('maxEffort') or '?'})"
    return m.get("effort") or "by-tier"


def show(team):
    L = team["leader"]
    P = team["policy"]
    print(f"Leader: {L['provider']}/{L['model']} @ {L['effort']}")
    print(f"Policy: budget={P['budget']} prs={P['prs']} data={P['data']} "
          f"offlimits={','.join(P['offlimits']) or '-'}   (updated {team['updated']})")
    rows = [("#", "id", "tiers", "cost", "effort", "status", "roles", "tags", "record p/f/e")]
    for i, m in enumerate(team["members"], 1):
        r = m.get("record", {})
        rows.append((str(i), m["id"], ",".join(m["tiers"]), m["cost"], fmt_effort(m), m["status"],
                     ",".join(m["roles"]), ",".join(m["tags"]) or "-",
                     f"{r.get('pass',0)}/{r.get('fail',0)}/{r.get('escalated',0)}"))
    w = [max(len(row[c]) for row in rows) for c in range(len(rows[0]))]
    for row in rows:
        print("  ".join(cell.ljust(w[c]) for c, cell in enumerate(row)))
    unresolved = [m["id"] for m in team["members"] if m.get("effort") == "MAX" and not m.get("maxEffort")]
    if unresolved:
        print("\nACTION: resolve maxEffort from orchestrator_capabilities for: " + ", ".join(unresolved))


def menu(team):
    """Print a copy/paste-friendly selection panel for the saved roster."""
    print("# Astra 6.3 Fleet team selection")
    print("# Keep [x] to include a model. Change tier, cost, or role fields before invoking the skill.")
    for provider in sorted({m["provider"] for m in team["members"]}):
        print(f"\n## {provider}")
        for m in sorted((m for m in team["members"] if m["provider"] == provider), key=lambda x: x["id"]):
            mark = "x" if m.get("status") != "benched" else " "
            print(f"- [{mark}] {m['id']} | tier={','.join(m['tiers'])} | cost={m['cost']} | roles={','.join(m['roles'])}")
    print("\n# Add a catalog entry: [ ] provider=<providerInstanceId> model=<model> tier=<heavy|mid|light>")
    print("# Remove an entry: /astra-6-3-fleet team remove <unique-name>")


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    # Accept both `team.py list` and the natural invocation `team.py team list`.
    if argv[0] == "team":
        argv = argv[1:]
        if not argv:
            print(__doc__)
            return
    cmd, rest = argv[0], argv[1:]
    if cmd == "init":
        if load() is None:
            save(default_team())
        show(load())
    elif cmd in ("list", "show"):
        team = need()
        if "--json" in rest:
            print(json.dumps(team, indent=2))
        else:
            show(team)
    elif cmd == "menu":
        menu(need())
    elif cmd == "add":
        if not rest:
            die("add needs <provider/model> or provider=<id> model=<name>")
        team = need()
        if "=" in rest[0]:
            initial = parse_kv(rest)
            provider = initial.pop("provider", None)
            model = initial.pop("model", None)
            if not provider or not model:
                die("provider=<id> and model=<name> are both required when using key=value form")
            mid = f"{provider}/{model}"
            options = initial
        else:
            mid = rest[0]
            options = parse_kv(rest[1:])
        prov, model = split_id(mid)
        if any(m["id"] == mid for m in team["members"]):
            die(f"'{mid}' is already on the team; use set")
        m = {"id": mid, "provider": prov, "model": model, "tiers": ["light"], "cost": guess_cost(model),
             "tags": [], "roles": ["any"], "effort": None, "maxEffort": None, "options": {},
             "status": "probation", "notes": "", "record": {"pass": 0, "fail": 0, "escalated": 0}}
        apply_kv(m, options)
        team["members"].append(m)
        save(team)
        print(f"added {mid} (cost={m['cost']}, tiers={','.join(m['tiers'])}, status={m['status']})")
        show(team)
    elif cmd == "set":
        if len(rest) < 2:
            die("set needs <match> key=value ...")
        team = need()
        m = find(team, rest[0])
        changes = parse_kv(rest[1:])
        identity = changes.pop("id", None)
        provider = changes.pop("provider", None)
        model = changes.pop("model", None)
        if identity and (provider or model):
            die("use id=provider/model, or provider=... model=..., not both")
        if provider or model:
            if not provider or not model:
                die("provider=<id> and model=<name> must be supplied together")
            identity = f"{provider}/{model}"
        if identity:
            if any(other is not m and other["id"] == identity for other in team["members"]):
                die(f"'{identity}' is already on the team")
            set_identity(m, identity)
        apply_kv(m, changes)
        save(team)
        print(f"updated {m['id']}")
        show(team)
    elif cmd == "remove":
        if not rest:
            die("remove needs <match>")
        team = need()
        for match in rest:
            m = find(team, match)
            leader_id = f"{team['leader'].get('provider', '')}/{team['leader'].get('model', '')}"
            if m["id"] == leader_id:
                die("cannot remove the active leader; set a new leader first")
            team["members"].remove(m)
            print(f"removed {m['id']}")
        if not team["members"]:
            print("warning: team is empty; the leader will work alone until you add members")
        save(team)
        show(team)
    elif cmd in ("bench", "unbench"):
        team = need()
        m = find(team, rest[0] if rest else die("needs <match>"))
        m["status"] = "benched" if cmd == "bench" else "active"
        save(team)
        show(team)
    elif cmd == "leader":
        if not rest or "@" not in rest[0]:
            die("leader needs <provider/model>@<effort>")
        team = need()
        mid, effort = rest[0].rsplit("@", 1)
        prov, model = split_id(mid)
        if not any(m["id"] == mid for m in team["members"]):
            die(f"leader must already be a team member: '{mid}'")
        if effort not in ("low", "medium", "high", "xhigh", "max", "ultra", "persistent"):
            die("leader effort must be low, medium, high, xhigh, max, ultra, or persistent")
        team["leader"] = {"provider": prov, "model": model, "effort": effort}
        save(team)
        show(team)
    elif cmd == "policy":
        team = need()
        for k, v in parse_kv(rest).items():
            if k == "offlimits":
                team["policy"]["offlimits"] = [p.strip() for p in v.split(",") if p.strip()]
            elif k in ("budget", "prs", "data"):
                team["policy"][k] = v
            else:
                die(f"unknown policy key '{k}'")
        save(team)
        show(team)
    elif cmd == "record":
        if len(rest) != 2 or rest[1] not in ("pass", "fail", "escalated"):
            die("record needs <match> pass|fail|escalated")
        team = need()
        m = find(team, rest[0])
        rec = m.setdefault("record", {"pass": 0, "fail": 0, "escalated": 0})
        rec[rest[1]] = rec.get(rest[1], 0) + 1
        if m["status"] == "probation" and rec.get("pass", 0) >= 2:
            m["status"] = "active"
            print(f"{m['id']} passed probation -> active")
        if rest[1] == "fail" and rec.get("fail", 0) >= 2 and m["tiers"] == ["light"]:
            m["status"] = "benched"
            print(f"{m['id']} failed twice at light -> benched (research-only)")
        save(team)
        print(f"{m['id']}: {rec}")
    elif cmd == "reset":
        if os.path.exists(PATH):
            shutil.copyfile(PATH, PATH + ".bak")
        save(default_team())
        print(f"reset to default (backup: {PATH}.bak)")
        show(load())
    elif cmd in ("check", "doctor"):
        team = need()
        issues = validate(team)
        if issues:
            print("Roster needs attention:")
            for issue in issues:
                print(f"- {issue}")
            sys.exit(1)
        print("Roster is valid.")
    else:
        die(f"unknown command '{cmd}'. Run: team.py help")


if __name__ == "__main__":
    main(sys.argv[1:])
