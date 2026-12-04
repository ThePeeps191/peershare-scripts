import os
import json, urllib.request, urllib.error

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
TARGET = "tungsahur_1"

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
    st, p = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&id=eq.{pid}", token=token)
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

ttok, tuid, err = login(TARGET)
if not ttok:
    raise SystemExit(f"target login failed: {err}")

st, rows = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&league_id=eq.{CHURCHILL}&display_name=like.tungsahur_*&order=display_name.asc", token=ttok)
if st != 200:
    raise SystemExit(f"players query failed: {st} {rows}")
target = next((r for r in rows if r["display_name"] == TARGET), None)
if not target:
    raise SystemExit("target player not found in Churchill")
print("target", target)
print("accounts", len(rows))

st, h = req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{target['id']}", token=ttok)
print("target holdings before", st, h)

st, t = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": target["id"], "p_side": "buy", "p_shares": 100})
print("target self-buy 100", st, t)

for i in range(1, 5):
    st, f = file_pair(ttok, CHURCHILL, f"ZZ Tung Own {i}", f"ZZ Tung own {i}")
    if st != 200:
        print("own pump failed", i, st, f)
        break
    print(f"own high {i}: move={f.get('move_pct')} price={next((x['new_price'] for x in f.get('leagues', []) if x['league_id'] == CHURCHILL), None)}")

st, h = req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{target['id']}", token=ttok)
shares = h[0]["shares"] if st == 200 and h else 0
print("target shares after pump", shares)
if shares:
    st, s = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": target["id"], "p_side": "sell", "p_shares": int(shares)})
    print("target sells own", st, s)

t = player(ttok, target["id"])
print("target after own dump", t)

used = 0
for row in rows:
    name = row["display_name"]
    if name == TARGET:
        continue
    if abs(float(row["price"]) - 100.0) > 0.01:
        print("skip non-100", name, row["price"])
        continue
    atok, auid, aerr = login(name)
    if not atok:
        print("skip login", name, aerr)
        continue
    t = player(ttok, target["id"])
    cash = float(t["cash"])
    qty = min(500, int(cash // 100))
    if qty < 1:
        print("out of cash", cash)
        break
    st, b = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": row["id"], "p_side": "buy", "p_shares": qty})
    if st != 200:
        print("target buy failed", name, st, b)
        continue
    tag = name.replace("tungsahur_", "")
    for i in range(1, 5):
        st, f = file_pair(atok, CHURCHILL, f"ZZ Tung {tag} {i}", f"ZZ Tung {name} {i}")
        if st != 200:
            print("account pump failed", name, i, st, f)
            break
    ap = player(atok, row["id"])
    st, s = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": row["id"], "p_side": "sell", "p_shares": qty})
    if st != 200:
        print("target sell failed", name, st, s)
    t = player(ttok, target["id"])
    used += 1
    print(f"rotated {name}: bought {qty} @ 100, sold @ {ap['price'] if ap else '?'}, target cash {t['cash']}")

t = player(ttok, target["id"])
print("TARGET FINAL", t)
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{CHURCHILL}&order=net_worth.desc&limit=5", token=ttok)
print("TOP5", st, s)
print("accounts used", used)
