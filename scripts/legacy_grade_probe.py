import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
ZZ = "98883efc-858c-4cf6-b29d-4865009061c6"
J1_STOCK = "a4366e39-7c7e-47d2-82b1-8790ee1562b6"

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

st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
    "email": "justin67_1@players.peershares.local", "password": PASSWORD})
tok = j["access_token"]

st, p = req(f"/rest/v1/players?select=id,league_id,ticker,cash,price&id=eq.{J1_STOCK}", token=tok)
print("j1 Churchill before buy", st, p)
st, t = req("/rest/v1/rpc/trade", token=tok, method="POST", body={"p_stock": J1_STOCK, "p_side": "buy", "p_shares": 87})
print("buy 87 Churchill", st, t)

st, p = req(f"/rest/v1/players?select=id,league_id,ticker,cash,price&id=eq.{J1_STOCK}", token=tok)
print("j1 Churchill after buy", st, p)
st, p2 = req("/rest/v1/players?select=id,league_id,ticker,cash,price&id=eq.83640562-e776-431d-adbd-29222f9ea44f", token=tok)
print("j1 ZZ after buy", st, p2)

candidates = [
    {"p_subject": "Zzdela", "p_score": 100, "p_out_of": 100},
    {"p_subject": "Zzdela", "p_score": 100, "p_total": 100},
    {"p_subject": "Zzdela", "p_got": 100, "p_max": 100},
    {"p_subject": "Zzdela", "p_earned": 100, "p_out_of": 100},
    {"p_subject": "Zzdela", "p_points": 100, "p_out_of": 100},
    {"p_subject": "Zzdela", "p_grade": 100, "p_out_of": 100},
    {"p_subject": "Zzdela", "p_value": 100, "p_out_of": 100},
    {"p_league": ZZ, "p_subject": "Zzdela", "p_score": 100, "p_out_of": 100},
    {"p_league": ZZ, "p_subject": "Zzdela", "p_score": 100, "p_total": 100, "p_note": "x"},
    {"p_league": ZZ, "p_subject": "Zzdela", "p_got": 100, "p_out_of": 100, "p_note": "x"},
    {"p_payload": {"subject": "Zzdela", "got": 100, "out_of": 100}},
    {"p_grade": {"subject": "Zzdela", "got": 100, "out_of": 100}},
]

for c in candidates:
    st, r = req("/rest/v1/rpc/file_grade", token=tok, method="POST", body=c)
    if st != 404:
        print("MATCH?", c, "->", st, r)
        break
    print("no", list(c.keys()), st)

st, p = req(f"/rest/v1/players?select=id,league_id,ticker,cash,price&id=eq.{J1_STOCK}", token=tok)
print("j1 Churchill final", st, p)
st, p2 = req("/rest/v1/players?select=id,league_id,ticker,cash,price&id=eq.83640562-e776-431d-adbd-29222f9ea44f", token=tok)
print("j1 ZZ final", st, p2)
st, g = req("/rest/v1/grade_entries?select=id,assignment_id,subject,score,own_out_of", token=tok)
print("grades", st, g)
st, b = req("/rest/v1/subject_baselines?select=*", token=tok)
print("baselines", st, b)
