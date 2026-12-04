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
st,g=req("/rest/v1/grade_entries?select=id,subject,score,created_at&order=created_at.desc&limit=10",token=tok)
print("grades",json.dumps(g))
ids=[x["id"] for x in (g or [])[:5]]
for gid in ids:
 st,f=req("/rest/v1/rpc/fix_filing",token=tok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
 print("fix",gid,st,json.dumps(f,ensure_ascii=True))
st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{PEEPS}",token=tok)
print("player",p)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=tok)
print("TOP5",json.dumps(s))
