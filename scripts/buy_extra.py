import json, os, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")})
tok=j["access_token"]
targets=[("peepbot_2",1000),("jaydenlam_5",800)]
for name,qty in targets:
 st,p=req(f"/rest/v1/players?select=id,price&league_id=eq.{CH}&display_name=eq.{name}",token=tok)
 if st!=200 or not p: print(name,"missing",st,p); continue
 pid=p[0]["id"]
 while qty>0:
  n=min(1000,qty); st,b=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":pid,"p_side":"buy","p_shares":n})
  print(name,"buy",n,st,b if st!=200 else "")
  if st!=200: break
  qty-=n
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=tok)
print("TOP5",json.dumps(s))
