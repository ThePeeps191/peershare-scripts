import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; NEW="1fe67308-516a-43e3-9d03-46bc49abb589"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"kkmogsjaydenlam@players.peershares.local","password":os.environ.get("PEERSHARES_KKMOGS_PASSWORD","")})
print("login",st)
if st==200:
 tok=j["access_token"]; uid=j["user"]["id"]; print("uid",uid)
 print("players",req(f"/rest/v1/players?select=id,league_id,display_name,cash,price&user_id=eq.{uid}",token=tok))
 print("new standings",req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc",token=tok))
 print("new players",req(f"/rest/v1/players?select=id,display_name,user_id,cash,price&league_id=eq.{NEW}",token=tok))
 print("assignments",req(f"/rest/v1/assignments?select=id,player_id,name,created_at&league_id=eq.{NEW}&order=created_at.desc",token=tok))
 print("bans",req(f"/rest/v1/league_bans?select=*&league_id=eq.{NEW}",token=tok))
