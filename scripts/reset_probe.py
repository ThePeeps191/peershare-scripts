import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
LEAGUE = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")

def req(path, token=None, method="GET", body=None, prefer=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header("apikey", KEY)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", "Bearer " + token)
    if prefer:
        r.add_header("Prefer", prefer)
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
        raise SystemExit(f"login {username} failed: {st} {j}")
    return j["access_token"], j["user"]["id"]

tok, uid = login("justin67_1")
print("user", uid)

st, grades = req("/rest/v1/grade_entries?select=*", token=tok)
print("grades before", st, len(grades) if isinstance(grades, list) else grades)
st, bases = req("/rest/v1/subject_baselines?select=*", token=tok)
print("baselines before", st, bases)

st, a = req("/rest/v1/rpc/create_assignment", token=tok, method="POST", body={
    "p_league": LEAGUE,
    "p_name": "ZZ Reset Probe",
    "p_subject": "ZZResetProbe",
    "p_kind": "assignment",
    "p_out_of": 100,
})
print("create_assignment", st, a)
if st != 200:
    raise SystemExit("create assignment failed")
aid = a["id"] if isinstance(a, dict) and "id" in a else a

st, f = req("/rest/v1/rpc/file_assignment", token=tok, method="POST", body={
    "p_assignment": aid, "p_got": 1, "p_out_of": 100,
})
print("file low", st, f)

st, grades = req("/rest/v1/grade_entries?select=*", token=tok)
print("grades after low", st, len(grades) if isinstance(grades, list) else grades, grades)
st, bases = req("/rest/v1/subject_baselines?select=*", token=tok)
print("baselines after low", st, bases)

st, r = req("/rest/v1/rpc/reset_baselines", token=tok, method="POST", body={})
print("reset_baselines", st, r)

st, grades = req("/rest/v1/grade_entries?select=*", token=tok)
print("grades after reset", st, len(grades) if isinstance(grades, list) else grades)
st, bases = req("/rest/v1/subject_baselines?select=*", token=tok)
print("baselines after reset", st, bases)

st, p = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&id=eq.{'a4366e39-7c7e-47d2-82b1-8790ee1562b6'}", token=tok)
print("player", st, p)
