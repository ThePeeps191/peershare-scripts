import json,os,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
L="1fe67308-516a-43e3-9d03-46bc49abb589"; P="b5ba9874-274a-48f1-9a03-0b9ed48c48f9"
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
print("player before",req(f"/rest/v1/players?select=id,cash,price&id=eq.{P}",token=tok))
st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit=20",token=tok); print("existing grades",len(g or []))
st,s=req("/rest/v1/rpc/set_subjects",token=tok,method="POST",body={"p_subjects":SUBJECTS,"p_averages":[50]*8}); print("subjects",st,s if st!=200 else "ok")
ids=[]
for i,subj in enumerate(SUBJECTS):
 st,a=req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={"p_league":L,"p_name":f"ZZ leo init {i}","p_subject":subj,"p_kind":"assignment","p_out_of":100})
 print("create",i,st,a if st!=200 else "")
 if st!=200: break
 st,f=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
 print("file",i,st,f if st!=200 else "")
 if st!=200: break
st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{P}",token=tok); print("after lows",p)
st,h=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{P}&stock_id=eq.{P}",token=tok); held=h[0]["shares"] if h else 0
cash=float(p[0]["cash"]); price=float(p[0]["price"]); qty=min(500-held,int(cash//price)); print("buy qty",qty,"at",price)
if qty>0:
 st,b=req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":P,"p_side":"buy","p_shares":qty}); print("buy",st,b)
st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=8",token=tok); ids=[x["id"] for x in (g or [])]
for gid in ids:
 st,f=req("/rest/v1/rpc/fix_filing",token=tok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100}); print("fix",gid,st,f if st!=200 else "")
st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{P}",token=tok); print("final player",p)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{L}&order=net_worth.desc&limit=10",token=tok); print("standings",json.dumps(s))
