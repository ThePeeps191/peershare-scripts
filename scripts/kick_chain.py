import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
LEAGUE = "cc03ceb9-8a42-4358-b3fe-5e3fe023e836"
BOSS = "tungsahur_2"
BOSS_PLAYER = "2e452aa1-ca6f-4d41-9d14-8214bab7f9e7"
CODE = "M7YY2F"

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
        return None, None, j
    return j["access_token"], j["user"]["id"], None

def player(token, pid):
    st, p = req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}", token=token)
    return p[0] if st == 200 and p else None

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

btok, buid, err = login(BOSS)
if not btok:
    raise SystemExit(f"boss login failed: {err}")

st, rows = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&league_id=eq.ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a&display_name=like.tungsahur_*&order=display_name.asc", token=btok)
if st != 200:
    raise SystemExit(f"lookup failed: {st} {rows}")
rows = [r for r in rows if r["display_name"] not in (BOSS, "tungsahur_1", "tungsahur_3", "tungsahur_10")]
print("targets", [r["display_name"] for r in rows])

for row in rows:
    name = row["display_name"]
    atok, auid, aerr = login(name)
    if not atok:
        print("skip login", name, aerr)
        continue
    tickers = {
        "tungsahur_4": "JAAF", "tungsahur_5": "JAAG", "tungsahur_6": "JAAH",
        "tungsahur_7": "JAAI", "tungsahur_8": "JAAJ", "tungsahur_9": "JAAL",
        "tungsahur_11": "JAAM", "tungsahur_12": "JAAN",
    }
    ticker = tickers.get(name, "JAAZ")
    st, j = req("/rest/v1/rpc/join_league", token=atok, method="POST", body={
        "p_code": CODE, "p_league_id": None, "p_display_name": name,
        "p_ticker": ticker, "p_motto": "kick chain", "p_player_hue": 215, "p_icon": "star"})
    if st != 200:
        print("join failed", name, st, j)
        continue
    target = j["player_id"]
    boss = player(btok, BOSS_PLAYER)
    qty = min(500, int(float(boss["cash"]) // 100))
    if qty < 1:
        print("boss out of cash", boss["cash"])
        break
    st, b = req("/rest/v1/rpc/trade", token=btok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": qty})
    if st != 200:
        print("boss buy failed", name, st, b)
        continue
    st, sb = req("/rest/v1/rpc/trade", token=atok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": 100})
    if st != 200:
        print("target self-buy failed", name, st, sb)
    for i in range(1, 5):
        st, f = file_pair(atok, LEAGUE, f"ZZ Chain {name} {i}", f"ZZ Chain {name} {i}")
        if st != 200:
            print("pump failed", name, i, st, f)
            break
    tp = player(atok, target)
    st, k = req("/rest/v1/rpc/kick_player", token=btok, method="POST", body={"p_player": target})
    boss = player(btok, BOSS_PLAYER)
    print(f"kicked {name}: bought {qty} @ 100, target price {tp['price'] if tp else '?'}, kick {st}, boss cash {boss['cash']}")

boss = player(btok, BOSS_PLAYER)
print("BOSS FINAL", boss)
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{LEAGUE}&order=net_worth.desc&limit=5", token=btok)
print("STANDINGS", st, s)
