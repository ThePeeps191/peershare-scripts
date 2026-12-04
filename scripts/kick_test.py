import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")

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
        raise SystemExit(f"login {username} failed: {st} {j}")
    return j["access_token"], j["user"]["id"]

def player(token, pid):
    st, p = req(f"/rest/v1/players?select=id,league_id,display_name,ticker,cash,price&id=eq.{pid}", token=token)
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

btok, buid = login("tungsahur_2")
atok, auid = login("tungsahur_3")

st, lg = req("/rest/v1/rpc/create_league", token=btok, method="POST", body={
    "p_name": "ZZ Kick Lab",
    "p_description": "kick bypass test",
    "p_hue": 215,
    "p_is_public": False,
    "p_start_cash": 10000,
    "p_display_name": "tungsahur_2",
    "p_ticker": "JAAK",
    "p_player_hue": 215,
    "p_icon": "star",
    "p_motto": "kick test",
})
print("create_league", st, lg)
if st != 200:
    raise SystemExit("league create failed")
L = lg["league_id"]; boss = lg["player_id"]; code = lg["code"]

st, j = req("/rest/v1/rpc/join_league", token=atok, method="POST", body={
    "p_code": code, "p_league_id": None, "p_display_name": "tungsahur_3",
    "p_ticker": "JAAQ", "p_motto": "kick target", "p_player_hue": 215, "p_icon": "star"})
print("account join", st, j)
if st != 200:
    raise SystemExit("join failed")
target = j["player_id"]

st, buy = req("/rest/v1/rpc/trade", token=btok, method="POST", body={
    "p_stock": target, "p_side": "buy", "p_shares": 100})
print("boss buys 100 target", st, buy)

st, selfbuy = req("/rest/v1/rpc/trade", token=atok, method="POST", body={
    "p_stock": target, "p_side": "buy", "p_shares": 100})
print("target self-buys 100", st, selfbuy)

for i in range(1, 5):
    st, f = file_pair(atok, L, f"ZZ Kick {i}", f"ZZ Kick {i}")
    if st != 200:
        print("pump failed", i, st, f)
        break
    print(f"high {i}: move={f.get('move_pct')} price={next((x['new_price'] for x in f.get('leagues', []) if x['league_id'] == L), None)}")

print("boss before kick", player(btok, boss))
print("target before kick", player(atok, target))
st, k = req("/rest/v1/rpc/kick_player", token=btok, method="POST", body={"p_player": target})
print("KICK", st, k)
print("boss after kick", player(btok, boss))
st, gone = req(f"/rest/v1/players?select=id,display_name,cash,price&id=eq.{target}", token=btok)
print("target after kick", st, gone)
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{L}&order=net_worth.desc&limit=5", token=btok)
print("standings", st, s)
