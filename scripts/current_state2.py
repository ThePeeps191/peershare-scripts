import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
def req(path,token=None,method="GET",body=None):
 data=json.dumps(body).encode() if body is not None else None
 r=urllib.request.Request(BASE+path,data=data,method=method); r.add_header("apikey",KEY); r.add_header("Content-Type","application/json")
 if token: r.add_header("Authorization","Bearer "+token)
 try:
  with urllib.request.urlopen(r,timeout=30) as x:
   raw=x.read().decode(); return x.status,(json.loads(raw) if raw else None)
 except urllib.error.HTTPError as e:
  raw=e.read().decode()
  try: return e.code,json.loads(raw)
  except: return e.code,raw
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")}); print("login",st); tok=j["access_token"]
print("player",req(f"/rest/v1/players?select=id,league_id,display_name,cash,price,created_at&id=eq.{PEEPS}",token=tok))
print("standings",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=8",token=tok))
print("league",req(f"/rest/v1/leagues?select=*&id=eq.{OLD}",token=tok))
print("funds",req(f"/rest/v1/lev_funds?select=*&league_id=eq.{OLD}",token=tok))
print("levpos",req(f"/rest/v1/lev_positions?select=*&owner_id=eq.{PEEPS}",token=tok))
print("indexpos",req(f"/rest/v1/index_holdings?select=*&owner_id=eq.{PEEPS}",token=tok))
print("holdings",req(f"/rest/v1/holdings?select=stock_id,shares,cost&owner_id=eq.{PEEPS}",token=tok))
