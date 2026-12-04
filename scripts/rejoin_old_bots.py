import json, os, urllib.request, urllib.error, datetime
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW_MAIN=os.environ.get("PEERSHARES_PASSWORD","")
PW_TEST=os.environ.get("PEERSHARES_TEST_PASSWORD","")
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
NAMES=[f"justin67_{i}" for i in range(1,31)]+[f"tungsahur_{i}" for i in range(1,13)]+[f"jaydenlam_{i}" for i in range(1,13)]
def req(path, token=None, method="GET", body=None):
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request(BASE+path, data=data, method=method)
    r.add_header("apikey",KEY); r.add_header("Content-Type","application/json")
    if token: r.add_header("Authorization","Bearer "+token)
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            raw=resp.read().decode(); return resp.status,(json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw=e.read().decode()
        try: return e.code,json.loads(raw)
        except Exception: return e.code,raw
def login(name, pw):
    st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{name}@players.peershares.local","password":pw})
    return st,j
def ticker(i):
    n=i; s=""
    for _ in range(3): s=chr(ord("A")+n%26)+s; n//=26
    return "O"+s
def player(token,uid):
    st,p=req(f"/rest/v1/players?select=id,league_id,cash,price&user_id=eq.{uid}",token=token)
    return p or []
def price(token,pid):
    st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}",token=token)
    return p[0] if st==200 and p else None
st,j=login("thepeeps191", PW_MAIN)
ptok=j["access_token"]
st,s=req(f"/rest/v1/league_standings?select=id&league_id=eq.{CH}",token=ptok)
count=len(s or []); print("league members",count)
for idx,name in enumerate(NAMES,1):
    if count>=40: print("league full"); break
    st,j=login(name, PW_TEST)
    if st!=200:
        print(name,"login",st,j); continue
    tok=j["access_token"]; uid=j["user"]["id"]
    ps=player(tok,uid)
    if ps and any(p["league_id"]==CH for p in ps):
        print(name,"already in league"); continue
    st,r=req("/rest/v1/rpc/join_league",token=tok,method="POST",body={
        "p_code":None,"p_league_id":CH,"p_display_name":name,"p_ticker":ticker(idx),
        "p_motto":"old test bot","p_player_hue":210,"p_icon":"star"})
    if st!=200:
        print(name,"join",st,r); continue
    count+=1; bot=r["player_id"]
    st,g=req("/rest/v1/grade_entries?select=id,created_at&order=created_at.desc&limit=8",token=tok)
    recent=0
    if st==200 and isinstance(g,list):
        cutoff=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=24)
        for e in g:
            try:
                dt=datetime.datetime.fromisoformat(e["created_at"].replace("Z","+00:00"))
                if dt>cutoff: recent+=1
            except Exception: pass
    avail=max(0,8-recent)
    print(name,"joined",bot,"recent grades",recent,"avail",avail)
    if avail<=0: continue
    st,sub=req("/rest/v1/rpc/set_subjects",token=tok,method="POST",body={"p_subjects":SUBJECTS,"p_averages":[50]*len(SUBJECTS)})
    if st!=200: print(name,"subjects",st,sub); continue
    ids=[]
    for i in range(avail):
        st,a=req("/rest/v1/rpc/create_assignment",token=tok,method="POST",body={
            "p_league":CH,"p_name":f"{name} crash {i}","p_subject":SUBJECTS[i],"p_kind":"assignment","p_out_of":100})
        if st!=200: print(name,"create",i,st,a); break
        st,f=req("/rest/v1/rpc/file_assignment",token=tok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
        if st!=200: print(name,"file",i,st,f); break
    st,g=req("/rest/v1/grade_entries?select=id,subject,score&order=created_at.desc&limit=8",token=tok)
    ids=[x["id"] for x in g] if st==200 and isinstance(g,list) else []
    bp=price(tok,bot); pp=price(ptok,PEEPS)
    held=0
    st,ph=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{PEEPS}&stock_id=eq.{bot}",token=ptok)
    if st==200 and ph: held=ph[0]["shares"]
    qty=min(500-held,int(float(pp["cash"])//float(bp["price"])))
    if qty>0:
        st,buy=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":bot,"p_side":"buy","p_shares":qty})
        print(name,"low",bp["price"],"buy",qty,st,buy)
    for gid in ids:
        st,f=req("/rest/v1/rpc/fix_filing",token=tok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
        if st!=200: print(name,"fix",gid,st,f)
    bp2=price(tok,bot)
    print(name,"final",bp2["price"] if bp2 else None)
st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{PEEPS}",token=ptok)
print("peeps",st,p)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=ptok)
print("top5",st,s)
