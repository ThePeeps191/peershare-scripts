import os
import json,urllib.request,urllib.error,datetime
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
st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":"thepeeps191@players.peershares.local","password":os.environ.get("PEERSHARES_PASSWORD","")}); tok=j["access_token"]
st,ev=req(f"/rest/v1/price_events?select=player_id,event,created_at&league_id=eq.{OLD}&order=created_at.desc&limit=40",token=tok)
now=datetime.datetime.now(datetime.timezone.utc)
print("now utc",now.isoformat())
if isinstance(ev,list):
 for e in ev[:35]: print(e.get("created_at"),e.get("event"),e.get("player_id")[:8] if e.get("player_id") else "")
 if ev:
  print("30th newest",ev[29].get("created_at") if len(ev)>=30 else ev[-1].get("created_at"))
  print("oldest shown",ev[-1].get("created_at"))
else: print(ev)
