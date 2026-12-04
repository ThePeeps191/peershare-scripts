import json, os, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"; KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"; CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")})
tok=j["access_token"]
for r in [
 {"p_filings_day":30,"p_move_cap":50,"p_daily_cap":100,"p_hold_hours":0,"p_position_cap":5000,"p_dividend":10},
]:
 print(req("/rest/v1/rpc/set_league_rules",token=tok,method="POST",body={"p_league":CH,**r}))
print(req(f"/rest/v1/leagues?select=id,name,rule_filings_day,rule_move_cap,rule_daily_cap,rule_hold_hours,rule_position_cap,rule_dividend&id=eq.{CH}",token=tok))
