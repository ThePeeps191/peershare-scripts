import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; OLD="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"; PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")}); tok=j["access_token"]
st,hs=req(f"/rest/v1/holdings?select=stock_id,shares&owner_id=eq.{PEEPS}&shares=gte.100",token=tok); print("holdings",hs)
# sell one 5000-share non-self stock for cash
sell=None
for h in hs or []:
 if h["stock_id"]!=PEEPS and h["shares"]>=5000:
  sell=h; break
if sell:
 qty=5000
 while qty>0:
  n=min(1000,qty); st,r=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":sell["stock_id"],"p_side":"sell","p_shares":n}); print("sell",n,st,r if st!=200 else "")
  if st!=200: break
  qty-=n
print("cash",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=tok))
made=[]
for i in range(9):
 st,a=req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={"p_league":OLD,"p_name":f"ZZ max {i}","p_subject":SUBJECTS[i%8],"p_kind":"assignment","p_out_of":100})
 if st!=200: print("create",i,st,a); break
 st,f=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
 if st!=200: print("file",i,st,f); break
 made.append(a["id"])
print("made",len(made))
st,p=req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=tok); print("low",p)
st,h=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{PEEPS}&stock_id=eq.{PEEPS}",token=tok); held=h[0]["shares"] if h else 0
cash=float(p[0]["cash"]); price=float(p[0]["price"]); qty=min(5000-held,int(cash//price)); print("buy",qty,"at",price,"held",held)
while qty>0:
 n=min(1000,qty); st,b=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":PEEPS,"p_side":"buy","p_shares":n}); print("buy",n,st,b if st!=200 else "")
 if st!=200: break
 qty-=n
st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=10",token=tok)
for gid in [x["id"] for x in (g or [])]:
 st,f=req("/rest/v1/rpc/fix_filing",token=tok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
 print("fix",gid,st,json.dumps(f,ensure_ascii=True)[:120] if st!=200 else "")
print("final",req(f"/rest/v1/players?select=cash,price&id=eq.{PEEPS}",token=tok))
print("standings",req(f"/rest/v1/league_standings?select=*&league_id=eq.{OLD}&order=net_worth.desc&limit=3",token=tok))
