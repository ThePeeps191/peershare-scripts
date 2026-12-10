import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; NEW="1fe67308-516a-43e3-9d03-46bc49abb589"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"; KKMOGS="7ecd5651-195e-40b9-a4da-3cfb302949ae"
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
 return j.get("access_token")
def player(tok,pid):
 st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}",token=tok); return p[0] if st==200 and p else None
def shares(tok,pid):
 st,h=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{pid}&stock_id=eq.{pid}",token=tok); return h[0]["shares"] if st==200 and h else 0
def pump(tok,league,pid,limit,name):
 print("---",name,"---")
 made=[]
 for i in range(limit):
  st,a=req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={"p_league":league,"p_name":f"{name} {i}","p_subject":SUBJECTS[i%8],"p_kind":"assignment","p_out_of":100})
  if st!=200: print("create",i,st,a); break
  st,f=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
  if st!=200: print("file",i,st,f); break
  made.append(a["id"])
 print("made",len(made))
 p=player(tok,pid); print("after lows",p)
 if not p: return
 held=shares(tok,pid); price=float(p["price"]); cash=float(p["cash"]); qty=min(5000-held,int(cash//price))
 print("buy qty",qty,"price",price,"cash",cash,"held",held)
 while qty>0:
  n=min(1000,qty); st,b=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":pid,"p_side":"buy","p_shares":n}); 
  if st!=200: print("buy",n,st,b); break
  qty-=n
 st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit={len(made)}",token=tok)
 for gid in [x["id"] for x in (g or [])]:
  st,f=req("/rest/v1/rpc/fix_filing",token=tok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
  if st!=200: print("fix",gid,st,f); break
 print("final",player(tok,pid))
ptok=login("thepeeps191",os.environ.get("PEERSHARES_PASSWORD","")); ktok=login("kkmogsjaydenlam",os.environ.get("PEERSHARES_KKMOGS_PASSWORD",""))
print("OLD BEFORE",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=5",token=ptok))
print("NEW BEFORE",req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc&limit=5",token=ktok))
pump(ptok,OLD,PEEPS,10,"PEEPS old pump")
pump(ktok,NEW,KKMOGS,8,"KKMOGS new pump")
print("OLD AFTER",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=5",token=ptok))
print("NEW AFTER",req(f"/rest/v1/league_standings?select=*&league_id=eq.{NEW}&order=net_worth.desc&limit=10",token=ktok))
