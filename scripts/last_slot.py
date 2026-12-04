import json,os,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW_MAIN=os.environ.get("PEERSHARES_PASSWORD",""); PW_TEST=os.environ.get("PEERSHARES_TEST_PASSWORD","")
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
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
 return j["access_token"],j["user"]["id"]
ptok,pu=login("thepeeps191",PW_MAIN); name="tungsahur_5"
# sell 350 jaydenlam_5
st,r=req(f"/rest/v1/players?select=id&league_id=eq.{CH}&display_name=eq.jaydenlam_5",token=ptok)
if st==200 and r:
 sid=r[0]["id"]; st,s=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":sid,"p_side":"sell","p_shares":350}); print("sell",st,s)
btok,uid=login(name,PW_TEST); print("unban",req("/rest/v1/rpc/unban_player",token=ptok,method="POST",body={"p_league":CH,"p_user":uid}))
st,r=req("/rest/v1/rpc/join_league",token=btok,method="POST",body={"p_code":None,"p_league_id":CH,"p_display_name":name,"p_ticker":"TUNGE","p_motto":"last slot","p_player_hue":210,"p_icon":"star"}); print("join",st,json.dumps(r))
if st==200:
 pid=r["player_id"]
 st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=10",token=btok); count=len(g) if st==200 and isinstance(g,list) else 0; avail=max(0,10-count); print("grades",count,"avail",avail)
 if avail>0:
  req("/rest/v1/rpc/set_subjects",token=btok,method="POST",body={"p_subjects":SUBJECTS,"p_averages":[50]*8})
  for i in range(avail):
   st,a=req("/rest/v1/rpc/create_assignment",token=btok,method="POST",body={"p_league":CH,"p_name":f"{name} last {i}","p_subject":SUBJECTS[i%8],"p_kind":"assignment","p_out_of":100})
   if st!=200: print("create",st,a); break
   req("/rest/v1/rpc/file_assignment",token=btok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
  st,bp=req(f"/rest/v1/players?select=id,price&id=eq.{pid}",token=btok); low=float(bp[0]["price"]); qty=5000
  while qty>0:
   n=min(1000,qty); st,b=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":pid,"p_side":"buy","p_shares":n}); print("buy",n,st,b if st!=200 else "")
   if st!=200: break
   qty-=n
  st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit={avail}",token=btok)
  for gid in [x["id"] for x in (g or [])]:
   st,f=req("/rest/v1/rpc/fix_filing",token=btok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
   if st!=200: print("fix",st,f)
  st,bp2=req(f"/rest/v1/players?select=price&id=eq.{pid}",token=btok); print("final",bp2[0]["price"])
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=ptok); print("TOP5",json.dumps(s))
