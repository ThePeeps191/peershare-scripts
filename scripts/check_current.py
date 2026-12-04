import os
import json, urllib.request, urllib.error, os
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
USER="thepeeps191"
PW=os.environ.get("PEERSHARES_PASSWORD", "")
LEAGUE="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{USER}@players.peershares.local","password":PW})
print("login",st)
tok=j["access_token"]; uid=j["user"]["id"]
st,rows=req(f"/rest/v1/players?select=id,display_name,ticker,cash,price,user_id&league_id=eq.{LEAGUE}",token=tok)
print("members",st,len(rows) if isinstance(rows,list) else rows)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{LEAGUE}&order=net_worth.desc&limit=20",token=tok)
print("top",st,s)
st,p=req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{uid}",token=tok)
print("thepeeps players",st,p)
st,h=req(f"/rest/v1/holdings?select=stock_id,shares,cost&owner_id=eq.9f2e5fe1-97a5-4921-abdf-6329c9da5ee9",token=tok)
print("holdings",st,h)
st,g=req("/rest/v1/grade_entries?select=id,subject,score&order=created_at.desc&limit=10",token=tok)
print("grades",st,g)
st,l=req(f"/rest/v1/leagues?select=id,name,code,created_by,is_public,require_approval,start_cash&id=eq.{LEAGUE}",token=tok)
print("league",st,l)
st,jp=req(f"/rest/v1/players?select=id,display_name&league_id=eq.{LEAGUE}&display_name=like.jaydenlam_*",token=tok)
print("jaydenlam members",st,jp)
