import json, os, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW=os.environ.get("PEERSHARES_PASSWORD","")
def req(path, token=None, method="GET", body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request(BASE+path, data=data, method=method)
    r.add_header("apikey",KEY); r.add_header("Content-Type","application/json")
    if token: r.add_header("Authorization","Bearer "+token)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw=resp.read().decode(); return resp.status,(json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw=e.read().decode()
        try: return e.code,json.loads(raw)
        except Exception: return e.code,raw
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":PW})
if st!=200: raise SystemExit(f"login {st} {j}")
tok=j["access_token"]
st,h=req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{PEEPS}",token=tok)
print("holdings",st,h)
for row in (h or []):
    sid=row["stock_id"]
    if sid==PEEPS:
        print("skip own",sid,row["shares"]); continue
    st,r=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":sid,"p_side":"sell","p_shares":row["shares"]})
    print("sell",sid,row["shares"],st,r)
st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{PEEPS}",token=tok)
print("player",st,p)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=tok)
print("top5",st,s)
