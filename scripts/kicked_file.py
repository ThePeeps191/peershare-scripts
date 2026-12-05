import json,os,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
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
def login(n,p):
 st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{n}@players.peershares.local","password":p})
 return j.get("access_token")
ptok=login("thepeeps191",os.environ.get("PEERSHARES_PASSWORD",""))
btok=login("peepbot_1",os.environ.get("PEERSHARES_TEST_PASSWORD",""))
print("kicked owner attempts")
for aid in range(678,686):
 st,r=req("/rest/v1/rpc/file_assignment",token=ptok,method="POST",body={"p_assignment":aid,"p_got":0,"p_out_of":100})
 print(aid,st,json.dumps(r,ensure_ascii=True)[:200])
print("nonmember attempts")
for aid in range(678,686):
 st,r=req("/rest/v1/rpc/file_assignment",token=btok,method="POST",body={"p_assignment":aid,"p_got":0,"p_out_of":100})
 print(aid,st,json.dumps(r,ensure_ascii=True)[:200])
