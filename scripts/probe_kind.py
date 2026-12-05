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
for kind in ["exam","test","quiz"]:
 st,a=req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={"p_league":L,"p_name":f"ZZ {kind} probe","p_subject":"Math","p_kind":kind,"p_out_of":100})
 print(kind,"probe",st,json.dumps(a,ensure_ascii=True) if st!=200 else "OK")
 if st==200: break
