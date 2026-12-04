import os
import json, urllib.request, urllib.error, math, time

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
CHURCHILL = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
TARGET = "justin67_1"
TARGET_STOCK = "a4366e39-7c7e-47d2-82b1-8790ee1562b6"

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

ttok, tuid, err = login(TARGET)
if not ttok:
    raise SystemExit(f"target login failed: {err}")

t = player(ttok, TARGET_STOCK)
print("TARGET BEFORE", t)
st, h = req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{TARGET_STOCK}", token=ttok)
print("target holdings", st, h)
shares = h[0]["shares"] if st == 200 and h else 0
if shares:
    st, r = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": TARGET_STOCK, "p_side": "sell", "p_shares": int(shares)})
    print("target sells own stock", st, r)
t = player(ttok, TARGET_STOCK)
print("TARGET AFTER SELL", t)

st, rows = req(f"/rest/v1/players?select=id,display_name,ticker,cash,price&league_id=eq.{CHURCHILL}&display_name=like.justin67_*&order=display_name.asc", token=ttok)
if st != 200:
    raise SystemExit(f"players query failed: {st} {rows}")
print("accounts found", len(rows))

used = 0
for row in rows:
    name = row["display_name"]
    if name == TARGET or name == "justin67_5":
        continue
    if abs(float(row["price"]) - 100.0) > 0.01:
        print("skip non-100 price", name, row["price"])
        continue
    atok, auid, aerr = login(name)
    if not atok:
        print("skip login", name, aerr)
        continue
    t = player(ttok, TARGET_STOCK)
    cash = float(t["cash"])
    price = float(row["price"])
    qty = min(500, int(cash // price))
    if qty < 1:
        print("no cash left", cash)
        break
    st, b = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": row["id"], "p_side": "buy", "p_shares": qty})
    if st != 200:
        print("target buy failed", name, st, b)
        continue
    tag = name.replace("justin67_", "")
    for i in range(1, 5):
        subj = f"ZZRot{tag}_{i}"
        st, a1 = req("/rest/v1/rpc/create_assignment", token=atok, method="POST", body={
            "p_league": CHURCHILL, "p_name": f"ZZ {name} low {i}", "p_subject": subj,
            "p_kind": "assignment", "p_out_of": 100})
        if st != 200:
            print("low create failed", name, i, st, a1); break
        st, f1 = req("/rest/v1/rpc/file_assignment", token=atok, method="POST", body={
            "p_assignment": a1["id"], "p_got": 1, "p_out_of": 100})
        if st != 200:
            print("low file failed", name, i, st, f1); break
        st, a2 = req("/rest/v1/rpc/create_assignment", token=atok, method="POST", body={
            "p_league": CHURCHILL, "p_name": f"ZZ {name} high {i}", "p_subject": subj,
            "p_kind": "assignment", "p_out_of": 100})
        if st != 200:
            print("high create failed", name, i, st, a2); break
        st, f2 = req("/rest/v1/rpc/file_assignment", token=atok, method="POST", body={
            "p_assignment": a2["id"], "p_got": 100, "p_out_of": 100})
        if st != 200:
            print("high file failed", name, i, st, f2); break
    ap = player(atok, row["id"])
    st, s = req("/rest/v1/rpc/trade", token=ttok, method="POST", body={"p_stock": row["id"], "p_side": "sell", "p_shares": qty})
    if st != 200:
        print("target sell failed", name, st, s)
    t = player(ttok, TARGET_STOCK)
    used += 1
    print(f"rotated {name}: bought {qty} @ {price}, sold @ {ap['price'] if ap else '?'}, target cash {t['cash']}")

t = player(ttok, TARGET_STOCK)
print("TARGET FINAL", t)
st, s = req(f"/rest/v1/league_standings?select=*&league_id=eq.{CHURCHILL}&order=net_worth.desc&limit=5", token=ttok)
print("TOP5", st, s)
print("accounts used", used)
