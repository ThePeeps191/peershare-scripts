import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS = "9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
BOTS = [f"peepbot_{i}" for i in range(1, 8)]
SUBJECTS = ["Math", "English", "Science", "Social Studies", "Physics", "Chemistry", "Biology", "Computer Science"]

def req(path, token=None, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header("apikey", KEY)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw

def login(name, pw):
    st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
        "email": f"{name}@players.peershares.local", "password": pw})
    if st != 200:
        raise SystemExit(f"login {name}: {st} {j}")
    return j["access_token"]

def player(tok, pid):
    st, p = req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}", token=tok)
    return p[0] if st == 200 and p else None

ptok = login("thepeeps191", os.environ.get("PEERSHARES_PASSWORD",""))
for name in BOTS:
    btok = login(name, os.environ.get("PEERSHARES_TEST_PASSWORD",""))
    st, p = req(f"/rest/v1/players?select=id,cash,price&display_name=eq.{name}&league_id=eq.{CH}", token=btok)
    if st != 200 or not p:
        print("bot not found", name, st, p); continue
    bot = p[0]["id"]
    st, sub = req("/rest/v1/rpc/set_subjects", token=btok, method="POST", body={
        "p_subjects": SUBJECTS, "p_averages": [50] * len(SUBJECTS)})
    print(name, "subjects", st, sub if st != 200 else "ok")
    ids = []
    for i, subj in enumerate(SUBJECTS, 1):
        st, a = req("/rest/v1/rpc/create_assignment", token=btok, method="POST", body={
            "p_league": CH, "p_name": f"{name} crash {i}", "p_subject": subj,
            "p_kind": "assignment", "p_out_of": 100})
        if st != 200:
            print("create failed", name, i, st, a); break
        st, f = req("/rest/v1/rpc/file_assignment", token=btok, method="POST", body={
            "p_assignment": a["id"], "p_got": 0, "p_out_of": 100})
        if st != 200:
            print("file failed", name, i, st, f); break
    st, g = req("/rest/v1/grade_entries?select=id,subject,score&order=created_at.desc&limit=8", token=btok)
    ids = [x["id"] for x in g] if st == 200 and isinstance(g, list) else []
    bp = player(btok, bot)
    st, ph = req(f"/rest/v1/holdings?select=shares&owner_id=eq.{PEEPS}&stock_id=eq.{bot}", token=ptok)
    held = ph[0]["shares"] if st == 200 and ph else 0
    pp = player(ptok, PEEPS)
    qty = min(500 - held, int(float(pp["cash"]) // float(bp["price"])))
    if qty > 0:
        st, buy = req("/rest/v1/rpc/trade", token=ptok, method="POST", body={"p_stock": bot, "p_side": "buy", "p_shares": qty})
        print(f"{name}: low {bp['price']}, held {held}, peeps buy {qty}", st, buy)
    else:
        print(f"{name}: no buy, held {held}, cash {pp['cash']}")
    for gid in ids:
        st, f = req("/rest/v1/rpc/fix_filing", token=btok, method="POST", body={"p_entry": gid, "p_got": 100, "p_out_of": 100})
        if st != 200:
            print("fix failed", name, gid, st, f)
    bp2 = player(btok, bot)
    print(f"{name}: final price {bp2['price']}")

print("PEEPS FINAL", player(ptok, PEEPS))
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5", token=ptok)
print("top5", st, s)
