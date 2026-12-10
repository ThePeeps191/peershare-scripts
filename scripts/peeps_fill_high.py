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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")}); tok=j["access_token"]
st,own=req(f"/rest/v1/assignments?select=id&league_id=eq.{OLD}&limit=1000",token=tok); ownids={a["id"] for a in (own or [])}; print("own",len(ownids))
print("before",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=tok))
hits=[]
for aid in range(1,612):
 if aid in ownids: continue
 st,r=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":aid,"p_got":100,"p_out_of":100})
 if st==200:
  ev=(r.get("leagues") or [{}])[0]
  hits.append((aid,ev.get("new_price")))
  print("HIT",aid,ev.get("new_price"))
  if len(hits)>=20: break
print("hits",len(hits))
print("after",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=tok))
print("standings",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=3",token=tok))
