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
tok=login("peepbot_1",os.environ.get("PEERSHARES_TEST_PASSWORD",""))
for table,cols in [("players","id,league_id,display_name"),("holdings","owner_id,stock_id,shares"),("trades","id,league_id"),("payouts","id,player_id"),("league_standings","id,league_id,net_worth"),("leagues","id,name,code,is_public,created_by"),("league_bans","league_id,user_id,display_name"),("join_requests","league_id,user_id,display_name")]:
 st,d=req(f"/rest/v1/{table}?select={cols}&limit=2000",token=tok)
 if isinstance(d,list):
  lids=sorted({str(x.get("league_id")) for x in d if x.get("league_id")})
  print(table,st,"rows",len(d),"league_ids",len(lids),lids[:10])
 else:
  print(table,st,d)
st,before=req(f"/rest/v1/players?select=id,cash,price&id=eq.036dfe15-a92a-4459-a230-6a28cea65222",token=tok); print("before",before)
print("patch-cash",req("/rest/v1/players?id=eq.036dfe15-a92a-4459-a230-6a28cea65222",token=tok,method="PATCH",body={"cash":123456}))
st,after=req(f"/rest/v1/players?select=id,cash,price&id=eq.036dfe15-a92a-4459-a230-6a28cea65222",token=tok); print("after",after)
print("patch-rule",req(f"/rest/v1/leagues?id=eq.{OLD}",token=tok,method="PATCH",body={"rule_move_cap":50}))
print("insert-trade",req("/rest/v1/trades",token=tok,method="POST",body={"league_id":OLD,"buyer_id":"036dfe15-a92a-4459-a230-6a28cea65222","seller_id":"9f2e5fe1-97a5-4921-abdf-6329c9da5ee9","stock_id":"9f2e5fe1-97a5-4921-abdf-6329c9da5ee9","shares":1,"price":1}))
