import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"; LOG="105ed439-f79a-4676-9bf5-f7074768a6de"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")}); tok=j["access_token"]
print("admin",req("/rest/v1/rpc/am_i_admin",token=tok,method="POST",body={}))
print("index_holdings",req(f"/rest/v1/index_holdings?select=*&league_id=eq.{OLD}",token=tok))
print("lev_funds",req(f"/rest/v1/lev_funds?select=*&league_id=eq.{OLD}",token=tok))
print("index_trades",req(f"/rest/v1/index_trades?select=*&league_id=eq.{OLD}&order=created_at.desc&limit=5",token=tok))
print("lev_pos",req(f"/rest/v1/lev_positions?select=*&league_id=eq.{OLD}",token=tok))
print("bears",req(f"/rest/v1/bear_positions?select=*&league_id=eq.{OLD}&limit=5",token=tok))
print("logical player",req(f"/rest/v1/players?select=id,display_name,cash,price&id=eq.{LOG}",token=tok))
print("logical holdings",req(f"/rest/v1/holdings?select=*&owner_id=eq.{LOG}",token=tok))
print("peeps index",req(f"/rest/v1/index_holdings?select=*&owner_id=eq.{PEEPS}",token=tok))
