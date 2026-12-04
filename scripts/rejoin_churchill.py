import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
NAMES = [f"jaydenlam_{i}" for i in range(1, 13)]
TICKERS = {
    "jaydenlam_1": "JYLA", "jaydenlam_2": "JYAA", "jaydenlam_3": "JYAB",
    "jaydenlam_4": "JYAC", "jaydenlam_5": "JYAD", "jaydenlam_6": "JYAE",
    "jaydenlam_7": "JYAF", "jaydenlam_8": "JYAG", "jaydenlam_9": "JYAH",
    "jaydenlam_10": "JYAI", "jaydenlam_11": "JYAJ", "jaydenlam_12": "JYAK",
}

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

def login(name):
    st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
        "email": f"{name}@players.peershares.local", "password": PASSWORD})
    return (j["access_token"], j["user"]["id"]) if st == 200 else (None, j)

ok = 0
for name in NAMES:
    tok, uid = login(name)
    if not tok:
        print("login failed", name, uid)
        continue
    st, r = req("/rest/v1/rpc/join_league", token=tok, method="POST", body={
        "p_code": None, "p_league_id": CHURCHILL, "p_display_name": name,
        "p_ticker": TICKERS[name], "p_motto": "Churchill test",
        "p_player_hue": 215, "p_icon": "star"})
    print(name, st, r if st != 200 else "joined")
    if st == 200 or (isinstance(r, dict) and "already" in str(r).lower()):
        ok += 1

st, rows = req(f"/rest/v1/players?select=id,display_name,ticker&league_id=eq.{CHURCHILL}&display_name=like.jaydenlam_*", token=login(NAMES[0])[0])
print("jaydenlam in Churchill:", st, len(rows) if isinstance(rows, list) else rows)
print("joined/confirmed", ok)
