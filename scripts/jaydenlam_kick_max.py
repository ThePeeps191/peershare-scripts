import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
BOSS = "jaydenlam_1"
ACCOUNTS = [f"jaydenlam_{i}" for i in range(2, 13)]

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

def login(username):
    st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
        "email": f"{username}@players.peershares.local", "password": PASSWORD})
    if st != 200:
        raise SystemExit(f"login {username}: {st} {j}")
    return j["access_token"], j["user"]["id"]

def player(token, pid):
    st, p = req(f"/rest/v1/players?select=id,league_id,cash,price&id=eq.{pid}", token=token)
    return p[0] if st == 200 and p else None

def join(token, name, code, ticker):
    return req("/rest/v1/rpc/join_league", token=token, method="POST", body={
        "p_code": code, "p_league_id": None, "p_display_name": name,
        "p_ticker": ticker, "p_motto": "kick max", "p_player_hue": 215, "p_icon": "star"})

def file_pair(tok, league, subject, tag):
    st, a1 = req("/rest/v1/rpc/create_assignment", token=tok, method="POST", body={
        "p_league": league, "p_name": f"{tag} low", "p_subject": subject,
        "p_kind": "assignment", "p_out_of": 100})
    if st != 200:
        return st, a1
    st, f1 = req("/rest/v1/rpc/file_assignment", token=tok, method="POST", body={
        "p_assignment": a1["id"], "p_got": 1, "p_out_of": 100})
    if st != 200:
        return st, f1
    st, a2 = req("/rest/v1/rpc/create_assignment", token=tok, method="POST", body={
        "p_league": league, "p_name": f"{tag} high", "p_subject": subject,
        "p_kind": "assignment", "p_out_of": 100})
    if st != 200:
        return st, a2
    return req("/rest/v1/rpc/file_assignment", token=tok, method="POST", body={
        "p_assignment": a2["id"], "p_got": 100, "p_out_of": 100})

btok, buid = login(BOSS)
toks = {name: login(name)[0] for name in ACCOUNTS}
print("logged in", len(toks), "accounts")

leagues = []
for i in range(1, 5):
    st, lg = req("/rest/v1/rpc/create_league", token=btok, method="POST", body={
        "p_name": f"ZZ Jayden {i}", "p_description": "kick max league",
        "p_hue": 215, "p_is_public": False, "p_start_cash": 10000,
        "p_display_name": BOSS, "p_ticker": "JYL" + "ABCDE"[i-1],
        "p_player_hue": 215, "p_icon": "star", "p_motto": "boss",
    })
    if st != 200:
        print("league create failed", i, st, lg)
        continue
    L = lg["league_id"]; code = lg["code"]; boss = lg["player_id"]
    members = {}
    for idx, (name, tok) in enumerate(toks.items(), start=2):
        ticker = "JYA" + "ABCDEFGHIJK"[idx-2]
        st, j = join(tok, name, code, ticker)
        if st == 200:
            members[name] = j["player_id"]
        else:
            print("join failed", i, name, st, j)
    leagues.append((L, code, boss, members))
    print("league", i, "members", len(members), "boss", boss)

for L, code, boss, members in leagues:
    print("=== league", code, "===")
    for name, target in members.items():
        tok = toks[name]
        b = player(btok, boss)
        qty = min(500, int(float(b["cash"]) // 100))
        if qty < 1:
            break
        st, buy = req("/rest/v1/rpc/trade", token=btok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": qty})
        if st != 200:
            print("boss buy failed", name, st, buy)
            continue
        st, sb = req("/rest/v1/rpc/trade", token=tok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": 100})
        if st != 200:
            print("target self-buy failed", name, st, sb)
        st, f = file_pair(tok, L, f"ZZ Jayden {name} {code}", f"ZZ Jayden {name} {code}")
        if st != 200:
            print("pump failed", name, st, f)
        st, k = req("/rest/v1/rpc/kick_player", token=btok, method="POST", body={"p_player": target})
        b = player(btok, boss)
        print(f"kick {name}: qty {qty}, kick {st}, boss cash {b['cash']}")
    b = player(btok, boss)
    print("league final", code, b)

print("=== totals ===")
total = 0
for L, code, boss, members in leagues:
    b = player(btok, boss)
    total += float(b["cash"]) if b else 0
    st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{L}&order=net_worth.desc&limit=3", token=btok)
    print(code, b, s)
print("cash total across leagues", total)
