import os
import json, urllib.request, urllib.error, time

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
    st, j = req("/auth/v1/token?grant_type=password", method="POST",
                body={"email": f"{username}@players.peershares.local", "password": PASSWORD})
    if st != 200:
        raise SystemExit(f"login {username}: {st} {j}")
    return j["access_token"], j["user"]["id"]

tok, uid = login("justin67_1")
st, lg = req("/rest/v1/rpc/create_league", token=tok, method="POST", body={
    "p_name": "ZZ Pump Lab",
    "p_description": "cap bypass probe",
    "p_hue": 215,
    "p_is_public": False,
    "p_start_cash": 10000,
    "p_display_name": "justin67_1",
    "p_ticker": "JAAA",
    "p_player_hue": 215,
    "p_icon": "star",
    "p_motto": "pump",
})
print("create_league", st, lg)
if st != 200:
    raise SystemExit("league create failed")
L = lg["league_id"]; stock = lg["player_id"]; code = lg.get("code")
print("league", L, "player", stock, "code", code)

st, t = req("/rest/v1/rpc/trade", token=tok, method="POST", body={"p_stock": stock, "p_side": "buy", "p_shares": 100})
print("self buy", st, t)

st, a1 = req("/rest/v1/rpc/create_assignment", token=tok, method="POST", body={
    "p_league": L, "p_name": "ZZ low A", "p_subject": "ZZDelA", "p_kind": "assignment", "p_out_of": 100})
print("low assignment", st, a1)
st, f1 = req("/rest/v1/rpc/file_assignment", token=tok, method="POST", body={"p_assignment": a1["id"], "p_got": 1, "p_out_of": 100})
print("low file", st, f1)

st, a2 = req("/rest/v1/rpc/create_assignment", token=tok, method="POST", body={
    "p_league": L, "p_name": "ZZ high A", "p_subject": "ZZDelA", "p_kind": "assignment", "p_out_of": 100})
print("high assignment", st, a2)
st, f2 = req("/rest/v1/rpc/file_assignment", token=tok, method="POST", body={"p_assignment": a2["id"], "p_got": 100, "p_out_of": 100})
print("high file", st, f2)

st, grades = req("/rest/v1/grade_entries?select=id,assignment_id,subject,score,own_out_of", token=tok)
print("grades before delete", st, grades)
st, bases = req("/rest/v1/subject_baselines?select=*", token=tok)
print("baselines", st, bases)

st, d2 = req("/rest/v1/rpc/delete_assignment", token=tok, method="POST", body={"p_assignment": a2["id"]})
print("delete high (filed)", st, d2)
st, grades = req("/rest/v1/grade_entries?select=id,assignment_id,subject,score,own_out_of", token=tok)
print("grades after high delete", st, grades)

st, d1 = req("/rest/v1/rpc/delete_assignment", token=tok, method="POST", body={"p_assignment": a1["id"]})
print("delete low (filed)", st, d1)
st, grades = req("/rest/v1/grade_entries?select=id,assignment_id,subject,score,own_out_of", token=tok)
print("grades after low delete", st, grades)

st, p = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&id=eq.{stock}", token=tok)
print("player", st, p)
