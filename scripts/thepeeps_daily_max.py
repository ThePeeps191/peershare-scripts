#!/usr/bin/env python3
"""Next-day thepeeps191 max run.

Phase 1 (tomorrow): leave the two 12k private leagues, create two 25k-start
leagues, have jaydenlam_1 pump its stock once in each, kick it, and use
thepeeps191's refreshed grades on its own Churchill stock.
Phase 2 (the day after): leave the two original 10k leagues and repeat.

Set PEERSHARES_PASSWORD and PEERSHARES_TEST_PASSWORD before running.
"""
import json, os, sys, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
THEPEOPLE = os.environ.get("PEERSHARES_USER", "thepeeps191")
THEPEOPLE_STOCK = "9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW_MAIN = os.environ.get("PEERSHARES_PASSWORD", "")
PW_TEST = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
J1 = "jaydenlam_1"
PHASE = int(os.environ.get("PHASE", "1"))

if not PW_MAIN or not PW_TEST:
    sys.exit("Set PEERSHARES_PASSWORD and PEERSHARES_TEST_PASSWORD")

OLD = {
    1: ["bbc1237a-ff05-4ae0-b9f0-ca61c7137c38", "67ea001b-339b-4276-9fcd-09cd9a16613d"],
    2: ["99589e3e-8fee-4cc9-a294-b0208e1547f0", "474641e9-bc2f-43fa-a2ef-e172b10dc423"],
}[PHASE]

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
        raise SystemExit(f"login {username} failed: {st} {j}")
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

ptok, puid = login(THEPEOPLE, PW_MAIN)
jtok, juid = login(J1, PW_TEST)
print("thepeeps players", req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{puid}", token=ptok))
print("j1 players", req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{juid}", token=jtok))

for L in OLD:
    st, r = req("/rest/v1/rpc/leave_league", token=ptok, method="POST", body={"p_league": L})
    print("leave", L, st, r if st != 204 else "")

new = []
for i in range(1, 3):
    st, lg = req("/rest/v1/rpc/create_league", token=ptok, method="POST", body={
        "p_name": f"ZZ Peeps 25k {PHASE}-{i}", "p_description": "thepeeps max",
        "p_hue": 215, "p_is_public": False, "p_start_cash": 25000,
        "p_display_name": THEPEOPLE, "p_ticker": "PP" + "ABCDEFGH"[PHASE * 2 + i],
        "p_player_hue": 215, "p_icon": "star", "p_motto": "max",
    })
    print("create 25k", i, st, lg)
    if st != 200:
        continue
    L = lg["league_id"]
    code = lg["code"]
    boss = lg["player_id"]
    st, j = req("/rest/v1/rpc/join_league", token=jtok, method="POST", body={
        "p_code": code, "p_league_id": None, "p_display_name": J1,
        "p_ticker": "JB" + "ABCDEFGH"[PHASE * 2 + i], "p_motto": "target",
        "p_player_hue": 215, "p_icon": "star"})
    if st != 200:
        print("j1 join failed", i, st, j)
        continue
    target = j["player_id"]
    bp = player(ptok, boss)
    qty = min(500, int(float(bp["cash"]) // 100))
    st, buy = req("/rest/v1/rpc/trade", token=ptok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": qty})
    st2, sb = req("/rest/v1/rpc/trade", token=jtok, method="POST", body={"p_stock": target, "p_side": "buy", "p_shares": 100})
    st3, f = file_pair(jtok, L, f"ZZ Peeps 25k {PHASE}-{i}", f"ZZ Peeps 25k {PHASE}-{i}")
    st4, k = req("/rest/v1/rpc/kick_player", token=ptok, method="POST", body={"p_player": target})
    new.append((L, code, boss, st, st2, st3, st4, f))
    print("pump/kick", i, st, st2, st3, st4, f)

# Use thepeeps191's refreshed grades on its own Churchill stock (one +15% move).
st, f = file_pair(ptok, CHURCHILL, f"ZZ Peeps own {PHASE}", f"ZZ Peeps own {PHASE}")
print("own Churchill pump", st, f)
print("thepeeps players final", req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{puid}", token=ptok))
