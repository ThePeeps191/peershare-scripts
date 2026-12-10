import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; NEW="1fe67308-516a-43e3-9d03-46bc49abb589"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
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
tok=j["access_token"]
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc",token=tok); print("BEFORE",json.dumps(s))
hits=[]
for aid in range(1,612):
 st,r=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":aid,"p_got":0,"p_out_of":100})
 if st==200:
  ev=(r.get("leagues") or [{}])[0]
  hits.append((aid,r.get("assignment"),ev.get("league_id"),ev.get("new_price")))
  print("HIT",aid,r.get("assignment"),"league",ev.get("league_id"),"new",ev.get("new_price"))
print("hits",len(hits))
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc",token=tok); print("NEW AFTER",json.dumps(s))
st,s2=req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=10",token=tok); print("OLD TOP",json.dumps(s2))
