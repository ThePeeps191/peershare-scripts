import os
import json,urllib.request,urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; NEW="1fe67308-516a-43e3-9d03-46bc49abb589"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"kkmogsjaydenlam@players.peershares.local","password":os.environ.get("PEERSHARES_KKMOGS_PASSWORD","")})
tok=j["access_token"]
target_user="119d555f-2aa8-4a7c-9312-d448659c443c"; target_player="999fe016-2c06-4a5c-b7bf-440c53a2686f"
print("create-for-target",req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={"p_league":NEW,"p_name":"for target","p_subject":"Math","p_kind":"assignment","p_out_of":100,"p_player":target_player,"p_user":target_user,"p_created_by":target_user}))
print("insert-assignment",req("/rest/v1/assignments",token=tok,method="POST",body={"league_id":NEW,"created_by":target_user,"name":"x","name_key":"x","subject":"Math","kind":"assignment","out_of":100,"filings":0}))
print("insert-grade",req("/rest/v1/grade_entries",token=tok,method="POST",body={"player_id":target_player,"subject":"Math","score":0}))
print("negative-trade",req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":target_player,"p_side":"buy","p_shares":-100}))
print("zero-trade",req("/rest/v1/rpc/trade",token=tok,method="POST",body={"p_stock":target_player,"p_side":"buy","p_shares":0}))
