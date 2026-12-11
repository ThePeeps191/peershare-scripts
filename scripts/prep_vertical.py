import json,os,time,datetime,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW=os.environ.get("PEERSHARES_PASSWORD",""); TPW=os.environ.get("PEERSHARES_TEST_PASSWORD","")
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
BOTS=[f"peepbot_{i}" for i in range(1,8)]+[f"tungsahur_{i}" for i in range(1,5)]+[f"jaydenlam_{i}" for i in range(1,13)]
LOG=r"C:\Users\thepe\AppData\Local\Temp\opencode\prep_vertical.log"
def log(*a):
 s=" ".join(str(x) for x in a); print(s,flush=True); open(LOG,"a",encoding="utf-8").write(s+"\n")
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
def run():
 open(LOG,"w",encoding="utf-8").close(); log("START",datetime.datetime.now().isoformat())
 ptok=login("thepeeps191",PW)
 if not ptok: log("PEEPS LOGIN FAIL"); return
 prep=[]
 for name in BOTS:
  btok=login(name,TPW)
  if not btok: log("login fail",name); continue
  made=0
  for i in range(10):
   st,a=req("/rest/v1/rpc/create_assignment",token=btok,method="POST",body={"p_league":OLD,"p_name":f"PREP {name} {i}","p_subject":SUBJECTS[i%8],"p_kind":"assignment","p_out_of":100})
   if st!=200: break
   prep.append(a["id"]); made+=1
  log("assignments",name,made)
 open(r"C:\Users\thepe\AppData\Local\Temp\opencode\prep_assignments.json","w",encoding="utf-8").write(json.dumps(prep))
 log("assignments total",len(prep))
 end=datetime.datetime.now().replace(hour=19,minute=5,second=0,microsecond=0)
 if end<datetime.datetime.now(): end=datetime.datetime.now()+datetime.timedelta(minutes=1)
 funds=[]; i=0
 while datetime.datetime.now()<end:
  i+=1
  st,r=req("/rest/v1/rpc/create_lev_fund",token=ptok,method="POST",body={"p_league":OLD,"p_name":f"PREP STACK {i}","p_kind":"stock","p_stock":PEEPS,"p_mult":999999})
  if st!=200:
   log("fund create fail",i,st,json.dumps(r,ensure_ascii=True)[:200]); time.sleep(5); continue
  fid=r.get("id"); 
  st,b=req("/rest/v1/rpc/trade_lev",token=ptok,method="POST",body={"p_fund":fid,"p_side":"buy","p_shares":1000})
  if st!=200:
   log("fund buy fail",fid,st,json.dumps(b,ensure_ascii=True)[:200]); time.sleep(31); continue
  funds.append(fid); log("fund",fid,"count",len(funds),"now",datetime.datetime.now().strftime("%H:%M:%S"))
  time.sleep(31)
 open(r"C:\Users\thepe\AppData\Local\Temp\opencode\prep_funds.json","w",encoding="utf-8").write(json.dumps(funds))
 log("funds total",len(funds))
 target=datetime.datetime.now().replace(hour=19,minute=10,second=0,microsecond=0)
 while datetime.datetime.now()<target: time.sleep(5)
 log("TRIGGER",datetime.datetime.now().isoformat())
 filed=0; idx=0
 while filed<30 and idx<len(prep):
  aid=prep[idx]; idx+=1
  st,r=req("/rest/v1/rpc/file_assignment",token=ptok,method="POST",body={"p_assignment":aid,"p_got":100,"p_out_of":100})
  if st==200:
   filed+=1; ev=(r.get("leagues") or [{}])[0]; log("FILED",aid,"count",filed,"price",ev.get("new_price"))
  else:
   log("file miss",aid,st,json.dumps(r,ensure_ascii=True)[:160]); time.sleep(60)
 log("final player",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=ptok))
 log("final top",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=3",token=ptok))
 log("DONE")
run()
