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
tok=j["access_token"]; uid=j["user"]["id"]
st,own=req(f"/rest/v1/assignments?select=id&league_id=eq.{NEW}&limit=1000",token=tok)
ownids={a["id"] for a in (own or []) if isinstance(a,dict)}; print("own assignments",sorted(ownids))
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc",token=tok); print("BEFORE",json.dumps(s))
hits=0
for aid in list(range(639,678))+list(range(679,686)):
 if aid in ownids: continue
 st,r=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":aid,"p_got":0,"p_out_of":100})
 if st==200:
  hits+=1
  ev=r.get("leagues",[{}])[0] if isinstance(r,dict) else {}
  print("HIT",aid,r.get("assignment"),"old",ev.get("old_price"),"new",ev.get("new_price"),"league",ev.get("league_id"))
  if hits>=60: break
print("hits",hits)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc",token=tok); print("AFTER",json.dumps(s))
st,p=req(f"/rest/v1/players?select=id,display_name,cash,price&league_id=eq.{NEW}",token=tok); print("PLAYERS",json.dumps(p))
