import json,os,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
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
btok=login("peepbot_1",os.environ.get("PEERSHARES_TEST_PASSWORD",""))
atok=login("tungsahur_1",os.environ.get("PEERSHARES_TEST_PASSWORD",""))
st,p=req(f"/rest/v1/players?select=id,league_id,cash,price&display_name=eq.tungsahur_1&league_id=eq.{OLD}",token=atok); print("t1",st,p)
st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=10",token=atok); print("grades",len(g or []))
asg=[]
for i,subj in enumerate(["Math","English"]):
 st,a=req("/rest/v1/rpc/create_assignment",token=atok,method="POST",body={"p_league":OLD,"p_name":f"IDOR {i}","p_subject":subj,"p_kind":"assignment","p_out_of":100})
 print("create",i,st,a if st!=200 else a.get("id"))
 if st==200: asg.append(a["id"])
if asg:
 st,f=req("/rest/v1/rpc/file_assignment",token=atok,method="POST",body={"p_assignment":asg[0],"p_got":0,"p_out_of":100}); print("own file",st,f if st!=200 else "")
 st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=3",token=atok); print("new grades",g)
 if g:
  print("cross-fix",req("/rest/v1/rpc/fix_filing",token=btok,method="POST",body={"p_entry":g[0]["id"],"p_got":100,"p_out_of":100}))
 if len(asg)>1:
  print("cross-file",req("/rest/v1/rpc/file_assignment",token=btok,method="POST",body={"p_assignment":asg[1],"p_got":0,"p_out_of":100}))
  print("cross-delete",req("/rest/v1/rpc/delete_assignment",token=btok,method="POST",body={"p_assignment":asg[1]}))
