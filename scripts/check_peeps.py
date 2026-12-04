import os
import json, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
def req(path, token=None, method="GET", body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request(BASE+path, data=data, method=method)
    r.add_header("apikey",KEY); r.add_header("Content-Type","application/json")
    if token: r.add_header("Authorization","Bearer "+token)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw=resp.read().decode(); return resp.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw=e.read().decode()
        try: return e.code, json.loads(raw)
        except Exception: return e.code, raw
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD", "")})
tok=j["access_token"]; uid=j["user"]["id"]
st,p=req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{uid}",token=tok)
print("players",st,p)
for code,ticker in [("VBKF2G","PPBA"),("GF2Z5P","PPBB")]:
    st,r=req("/rest/v1/rpc/join_league",token=tok,method="POST",body={"p_code":code,"p_league_id":None,"p_display_name":"thepeeps191","p_ticker":ticker,"p_motto":"peeps","p_player_hue":215,"p_icon":"star"})
    print("join",code,st,r)
st,p=req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{uid}",token=tok)
print("after",st,p)
total=0
for x in p:
    st,row=req(f"/rest/v1/league_standings?select=*&id=eq.{x['id']}",token=tok)
    if st==200 and row:
        total+=float(row[0]["net_worth"])
        print(row[0])
print("total",total)
