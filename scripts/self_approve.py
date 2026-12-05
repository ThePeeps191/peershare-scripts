import json,os,urllib.request,urllib.error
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"peepbot_1@players.peershares.local","password":os.environ.get("PEERSHARES_TEST_PASSWORD","")})
tok=j["access_token"]; uid=j["user"]["id"]
print("join",req("/rest/v1/rpc/join_league",token=tok,method="POST",body={"p_code":None,"p_league_id":NEW,"p_display_name":"peepbot_1","p_ticker":"PEEB1","p_motto":"self approve test","p_player_hue":210,"p_icon":"star"}))
print("answer",req("/rest/v1/rpc/answer_request",token=tok,method="POST",body={"p_league":NEW,"p_user":uid,"p_approve":True}))
print("mine",req(f"/rest/v1/players?select=id,league_id,display_name&user_id=eq.{uid}",token=tok))
print("new players",req(f"/rest/v1/players?select=id,display_name,league_id&league_id=eq.{NEW}",token=tok))
