import os
import json, urllib.request, urllib.error, time

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PW = os.environ.get("PEERSHARES_PASSWORD","")
LEAGUE = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
KEVIN = "4077557a-a237-4b8e-a532-fce1afd4ebc8"
LEO = "196a4754-92ac-42be-9c02-8449d63fe83f"
PEEPS = "9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
AYUSH = "54e1a8ab-a594-42e8-a0c1-3d1f52567efc"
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

def login(name, pw=PW):
    st, j = req("/auth/v1/token?grant_type=password", method="POST", body={
        "email": f"{name}@players.peershares.local", "password": pw})
    if st != 200:
        raise SystemExit(f"login {name}: {st} {j}")
    return j["access_token"]

def player(tok, pid):
    st, p = req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}", token=tok)
    return p[0] if st == 200 and p else None

ktok = login("kevincui")
ltok = login("leo")
ptok = login("thepeeps191")

# Free thepeeps Churchill cash.
st, ph = req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{PEEPS}", token=ptok)
shares = next((h["shares"] for h in ph if h["stock_id"] == AYUSH), 0) if st == 200 else 0
if shares:
    st, r = req("/rest/v1/rpc/trade", token=ptok, method="POST", body={"p_stock": AYUSH, "p_side": "sell", "p_shares": shares})
    print("peeps sell aayush", st, r)

entries = []
for i, subj in enumerate(SUBJECTS, 1):
    st, a = req("/rest/v1/rpc/create_assignment", token=ktok, method="POST", body={
        "p_league": LEAGUE, "p_name": f"Kev crash {i}", "p_subject": subj,
        "p_kind": "assignment", "p_out_of": 100})
    if st != 200:
        print("create failed", i, st, a); continue
    st, f = req("/rest/v1/rpc/file_assignment", token=ktok, method="POST", body={
        "p_assignment": a["id"], "p_got": 0, "p_out_of": 100})
    if st != 200:
        print("file failed", i, st, f); continue
    kp = player(ktok, KEVIN)
    print(f"crash {i} {subj}: {f.get('move_pct') if isinstance(f,dict) else f} price={kp['price'] if kp else '?'}")

st, grades = req("/rest/v1/grade_entries?select=id,subject,score&order=created_at.desc&limit=8", token=ktok)
entries = [(g["id"], g["subject"]) for g in grades] if st == 200 and isinstance(grades, list) else []
print("entries", entries)

# Buy low.
kb = player(ktok, KEVIN)
qty = min(500, int(float(kb["cash"]) // float(kb["price"])))
for name, tok in (("kevincui", ktok), ("leo", ltok), ("thepeeps", ptok)):
    st, r = req("/rest/v1/rpc/trade", token=tok, method="POST", body={"p_stock": KEVIN, "p_side": "buy", "p_shares": qty})
    print("buy", name, qty, st, r)

# Fix the lows to 100.
for gid, subj in entries:
    if gid is None:
        continue
    st, r = req("/rest/v1/rpc/fix_filing", token=ktok, method="POST", body={"p_entry": gid, "p_got": 100, "p_out_of": 100})
    kp = player(ktok, KEVIN)
    print("fix", subj, st, r, "price", kp["price"] if kp else "?")

print("KEVIN FINAL", player(ktok, KEVIN))
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{LEAGUE}&order=net_worth.desc&limit=5", token=ptok)
print("top5", st, s)
