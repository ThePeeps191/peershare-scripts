import json, os, time, datetime, urllib.request, urllib.error
BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
OLD = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS = "9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW = os.environ.get("PEERSHARES_PASSWORD", "")
LOG = r"C:\Users\thepe\AppData\Local\Temp\opencode\prep_funds.log"
FUNDS_FILE = r"C:\Users\thepe\AppData\Local\Temp\opencode\prep_funds.json"

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")

def req(path, token=None, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method)
    r.add_header("apikey", KEY)
    r.add_header("Content-Type", "application/json")
    if token:
        r.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(r, timeout=30) as x:
            raw = x.read().decode()
            return x.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw

def login(n, p):
    st, j = req("/auth/v1/token?grant_type=password", method="POST",
                body={"email": f"{n}@players.peershares.local", "password": p})
    return j.get("access_token")

def run():
    open(LOG, "w", encoding="utf-8").close()
    ptok = login("thepeeps191", PW)
    if not ptok:
        log("PEEPS LOGIN FAIL")
        return
    log("START", datetime.datetime.now().isoformat())
    funds = []
    i = 0
    end = datetime.datetime.now().replace(hour=19, minute=5, second=0, microsecond=0)
    if end < datetime.datetime.now():
        end = datetime.datetime.now() + datetime.timedelta(minutes=1)
    while datetime.datetime.now() < end:
        i += 1
        st, r = req("/rest/v1/rpc/create_lev_fund", token=ptok, method="POST",
                    body={"p_league": OLD, "p_name": f"PREP STACK {i}",
                          "p_kind": "stock", "p_stock": PEEPS, "p_mult": 999999})
        if st != 200:
            log("fund create fail", i, st, json.dumps(r, ensure_ascii=True)[:160])
            time.sleep(5)
            continue
        fid = r.get("id")
        st, b = req("/rest/v1/rpc/trade_lev", token=ptok, method="POST",
                    body={"p_fund": fid, "p_side": "buy", "p_shares": 1000})
        if st != 200:
            log("fund buy fail", fid, st, json.dumps(b, ensure_ascii=True)[:160])
            time.sleep(31)
            continue
        funds.append(fid)
        log("fund", fid, "count", len(funds), "now", datetime.datetime.now().strftime("%H:%M:%S"))
        time.sleep(31)
    open(FUNDS_FILE, "w", encoding="utf-8").write(json.dumps(funds))
    log("funds total", len(funds))
    log("DONE", datetime.datetime.now().isoformat())

run()
