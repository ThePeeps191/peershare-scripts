import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
THEPEOPLE = ("thepeeps191", os.environ.get("PEERSHARES_PASSWORD", ""))
J1 = ("jaydenlam_1", PASSWORD)
J1_PLAYERS = [
    ("bbc1237a-ff05-4ae0-b9f0-ca61c7137c38", "VBKF2G"),
    ("67ea001b-339b-4276-9fcd-09cd9a16613d", "GF2Z5P"),
]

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

def login(username, password):
    st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
        "email": f"{username}@players.peershares.local", "password": password})
    if st != 200:
        raise SystemExit(f"login {username}: {st} {j}")
    return j["access_token"], j["user"]["id"]

def player(token, pid):
    st, p = req(f"/rest/v1/players?select=id,league_id,cash,price&id=eq.{pid}", token=token)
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

ptok, puid = login(*THEPEOPLE)
jtok, juid = login(*J1)
print("thepeeps uid", puid)
print("j1 uid", juid)

st, p = req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{puid}", token=ptok)
print("thepeeps players", st, p)
churchill = next((x for x in p if x["league_id"] == "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"), None) if isinstance(p, list) else None
print("churchill player", churchill)

st, jp = req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{juid}", token=jtok)
print("j1 players", st, jp)
j1 = next((x for x in jp if x["league_id"] == "bbc1237a-ff05-4ae0-b9f0-ca61c7137c38"), None) if isinstance(jp, list) else None
print("j1 player", j1)

leagues = []
for i in range(1, 3):
    st, lg = req("/rest/v1/rpc/create_league", token=ptok, method="POST", body={
        "p_name": f"ZZ Peeps {i}", "p_description": "peeps pump",
        "p_hue": 215, "p_is_public": False, "p_start_cash": 10000,
        "p_display_name": "thepeeps191", "p_ticker": "PPA" + "AB"[i-1],
        "p_player_hue": 215, "p_icon": "star", "p_motto": "peeps",
    })
    print("create league", i, st, lg)
    if st == 200:
        L = lg["league_id"]; code = lg["code"]; boss = lg["player_id"]
        st, j = req("/rest/v1/rpc/join_league", token=jtok, method="POST", body={
            "p_code": code, "p_league_id": None, "p_display_name": "jaydenlam_1",
            "p_ticker": "JBA" + "AB"[i-1], "p_motto": "target", "p_player_hue": 215, "p_icon": "star"})
        if st == 200:
            leagues.append((L, code, boss, j["player_id"]))
        else:
            print("j1 join new failed", i, st, j)

for L, code in J1_PLAYERS:
    st, r = req("/rest/v1/rpc/join_league", token=ptok, method="POST", body={
        "p_code": code, "p_league_id": None, "p_display_name": "thepeeps191",
        "p_ticker": "PPB" + code[4], "p_motto": "peeps", "p_player_hue": 215, "p_icon": "star"})
    print("join existing", code, st, r)

print("new leagues", leagues)
for L, code, boss, target in leagues:
    bp = player(ptok, boss)
    qty = min(500, int(float(bp["cash"]) // 100))
    st, buy = req("/rest/v1/rpc/trade", token=ptok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": qty})
    st2, sb = req("/rest/v1/rpc/trade", token=jtok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": 100})
    st3, f = file_pair(jtok, L, f"ZZ Peeps {code}", f"ZZ Peeps {code}")
    st4, k = req("/rest/v1/rpc/kick_player", token=ptok, method="POST", body={"p_player": target})
    bp = player(ptok, boss)
    print(f"league {code}: buy {st} {qty}, selfbuy {st2}, file {st3} {f.get('move_pct') if isinstance(f, dict) else f}, kick {st4}, boss {bp}")

st, p = req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{puid}", token=ptok)
print("thepeeps players FINAL", st, p)
st, s = req("/rest/v1/league_standings?select=*&league_id=eq.ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a&order=net_worth.desc&limit=5", token=ptok)
print("Churchill top5", st, s)
