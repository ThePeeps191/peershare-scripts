import json, os, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW_MAIN=os.environ.get("PEERSHARES_PASSWORD","")
PW_TEST=os.environ.get("PEERSHARES_TEST_PASSWORD","")
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
BOTS=[f"peepbot_{i}" for i in range(1,8)]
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
        except Exception: return e.code,raw
def login(n,p):
    st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{n}@players.peershares.local","password":p})
    if st!=200: raise SystemExit(f"login {n} {st} {j}")
    return j["access_token"]
def player(tok,pid):
    st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}",token=tok)
    return p[0] if st==200 and p else None
def held(tok,stock):
    st,h=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{PEEPS}&stock_id=eq.{stock}",token=tok)
    return h[0]["shares"] if st==200 and h else 0
ptok=login("thepeeps191",PW_MAIN)
for name in BOTS:
    btok=login(name,PW_TEST)
    st,p=req(f"/rest/v1/players?select=id,price&display_name=eq.{name}&league_id=eq.{CH}",token=btok)
    if st!=200 or not p: print(name,"missing",st,p); continue
    bot=p[0]["id"]
    st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=10",token=btok)
    count=len(g) if st==200 and isinstance(g,list) else 0; avail=max(0,10-count)
    print(name,"price0",p[0]["price"],"grades",count,"avail",avail)
    if avail<=0: continue
    st,s=req("/rest/v1/rpc/set_subjects",token=btok,method="POST",body={"p_subjects":SUBJECTS,"p_averages":[50]*len(SUBJECTS)})
    if st!=200: print(name,"subjects",st,s); continue
    for i in range(avail):
        st,a=req("/rest/v1/rpc/create_assignment",token=btok,method="POST",body={"p_league":CH,"p_name":f"{name} residual {i}","p_subject":SUBJECTS[i],"p_kind":"assignment","p_out_of":100})
        if st!=200: print(name,"create",i,st,a); break
        st,f=req("/rest/v1/rpc/file_assignment",token=btok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
        if st!=200: print(name,"file",i,st,f); break
    bp=player(btok,bot); low=float(bp["price"]); total=5000-held(ptok,bot)
    qty=total
    while qty>0:
        n=min(1000,qty); st,buy=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":bot,"p_side":"buy","p_shares":n})
        if st!=200: print(name,"buy",n,st,buy); break
        qty-=n
    st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit={avail}",token=btok)
    ids=[x["id"] for x in g] if st==200 and isinstance(g,list) else []
    for gid in ids:
        st,f=req("/rest/v1/rpc/fix_filing",token=btok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
        if st!=200: print(name,"fix",gid,st,f); break
    bp2=player(btok,bot); print(name,"low",low,"final",bp2["price"])
    sh=held(ptok,bot)
    while sh>0:
        n=min(1000,sh); st,sell=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":bot,"p_side":"sell","p_shares":n})
        if st!=200: print(name,"sell",n,st,sell); break
        sh-=n
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=ptok)
print("TOP5",json.dumps(s))
