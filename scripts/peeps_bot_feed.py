import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
BOTS=[f"peepbot_{i}" for i in range(1,8)]+[f"tungsahur_{i}" for i in range(1,5)]+[f"jaydenlam_{i}" for i in range(1,13)]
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
print("before",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=ptok))
hits=0
for name in BOTS:
 if hits>=20: break
 btok=login(name,os.environ.get("PEERSHARES_TEST_PASSWORD",""))
 if not btok: print("login fail",name); continue
 made=[]
 for i in range(10):
  st,a=req("/rest/v1/rpc/create_assignment",token=btok,method="POST",body={"p_league":OLD,"p_name":f"{name} feed {i}","p_subject":SUBJECTS[i%8],"p_kind":"assignment","p_out_of":100})
  if st!=200: break
  made.append(a["id"])
 print(name,"made",len(made))
 for aid in made:
  st,r=req("/rest/v1/rpc/file_assignment",token=ptok,method="POST",body={"p_assignment":aid,"p_got":100,"p_out_of":100})
  if st==200:
   hits+=1; ev=(r.get("leagues") or [{}])[0]
   print("HIT",aid,"price",ev.get("new_price"),"hits",hits)
  else:
   print("miss",aid,st,json.dumps(r,ensure_ascii=True)[:120])
  if hits>=20: break
print("hits",hits)
print("after",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=ptok))
print("standings",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=3",token=ptok))
