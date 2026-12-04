import os
import json, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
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
def login(name):
    st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{name}@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")})
    return (st,j)
st,pt=login("thepeeps191"); ptok=pt["access_token"]
def standings(tok):
    st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=tok)
    return s
print("before", standings(ptok))
for name in ("kevincui","leo"):
    st,j=login(name)
    if st!=200:
        print(name,"login failed",st,j); continue
    st,r=req("/rest/v1/rpc/leave_league",token=j["access_token"],method="POST",body={"p_league":CH})
    print(name,"leave",st,r)
print("after", standings(ptok))
st,h=req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{PEEPS}",token=ptok)
print("thepeeps holdings",st,h)
