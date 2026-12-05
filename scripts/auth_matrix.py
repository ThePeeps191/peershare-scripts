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
 return j.get("access_token"),j.get("user",{}).get("id"),st,j
btok,buid,bst,bj=login("peepbot_1",os.environ.get("PEERSHARES_TEST_PASSWORD","")); print("bot login",bst)
ttok,_,tst,_=login("thepeeps191",os.environ.get("PEERSHARES_PASSWORD","")); print("peeps login",tst)
st,bp=req(f"/rest/v1/players?select=id,user_id,display_name&league_id=eq.{OLD}&display_name=eq.peepbot_7",token=btok); print("target",st,bp)
target=bp[0] if st==200 and bp else None
print("rules",req("/rest/v1/rpc/set_league_rules",token=btok,method="POST",body={"p_league":OLD,"p_filings_day":30,"p_move_cap":50,"p_daily_cap":100,"p_hold_hours":0,"p_position_cap":5000,"p_dividend":10}))
print("update",req("/rest/v1/rpc/update_league",token=btok,method="POST",body={"p_league":OLD,"p_name":"insider trading","p_description":"pump n dump method unpatched","p_hue":0,"p_is_public":True,"p_require_approval":False}))
print("bans-read",req(f"/rest/v1/league_bans?select=*&league_id=eq.{OLD}",token=btok))
print("requests-read",req(f"/rest/v1/join_requests?select=*&league_id=eq.{OLD}",token=btok))
if target:
 print("kick",req("/rest/v1/rpc/kick_player",token=btok,method="POST",body={"p_player":target["id"]}))
 # restore via commissioner
 print("unban-target",req("/rest/v1/rpc/unban_player",token=ttok,method="POST",body={"p_league":OLD,"p_user":target["user_id"]}))
 ptok,_,_,_=login("peepbot_7",os.environ.get("PEERSHARES_TEST_PASSWORD",""))
 print("rejoin",req("/rest/v1/rpc/join_league",token=ptok,method="POST",body={"p_code":None,"p_league_id":OLD,"p_display_name":"peepbot_7","p_ticker":"PEEB7","p_motto":"restore","p_player_hue":210,"p_icon":"star"}))
print("unban-other",req("/rest/v1/rpc/unban_player",token=btok,method="POST",body={"p_league":OLD,"p_user":"887bb46c-1b0f-4730-80ac-4b4865832456"}))
