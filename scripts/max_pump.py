import json, os, urllib.request, urllib.error
BASE="https://wyvzumzirhbltwpaelcm.supabase.co"
KEY="sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
CH="ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PEEPS="9f2e5fe1-97a5-4921-abdf-6329c9da5ee9"
PW_MAIN=os.environ.get("PEERSHARES_PASSWORD","")
PW_TEST=os.environ.get("PEERSHARES_TEST_PASSWORD","")
SUBJECTS=["Math","English","Science","Social Studies","Physics","Chemistry","Biology","Computer Science"]
BOTS=[f"jaydenlam_{i}" for i in range(1,13)]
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
def login(name,pw):
    st,j=req("/auth/v1/token?grant_type=password",method="POST",body={"email":f"{name}@players.peershares.local","password":pw})
    if st!=200: raise SystemExit(f"login {name} {st} {j}")
    return j["access_token"]
def player(tok,pid):
    st,p=req(f"/rest/v1/players?select=id,cash,price&id=eq.{pid}",token=tok)
    return p[0] if st==200 and p else None
def held(tok,stock):
    st,h=req(f"/rest/v1/holdings?select=shares&owner_id=eq.{PEEPS}&stock_id=eq.{stock}",token=tok)
    return h[0]["shares"] if st==200 and h else 0
def grade_count(tok):
    st,g=req("/rest/v1/grade_entries?select=id&order=created_at.desc&limit=30",token=tok)
    return len(g) if st==200 and isinstance(g,list) else 0
def pump_bot(name, ptok):
    btok=login(name,PW_TEST)
    st,p=req(f"/rest/v1/players?select=id,price&display_name=eq.{name}&league_id=eq.{CH}",token=btok)
    if st!=200 or not p:
        print(name,"player missing",st,p); return
    bot=p[0]["id"]; count=grade_count(btok); avail=max(0,30-count)
    print(name,"price0",p[0]["price"],"grades",count,"avail",avail)
    if avail<=0: return
    st,s=req("/rest/v1/rpc/set_subjects",token=btok,method="POST",body={"p_subjects":SUBJECTS,"p_averages":[50]*len(SUBJECTS)})
    if st!=200: print(name,"subjects",st,s); return
    for i in range(avail):
        st,a=req("/rest/v1/rpc/create_assignment",token=btok,method="POST",body={"p_league":CH,"p_name":f"{name} max {i}","p_subject":SUBJECTS[i%len(SUBJECTS)],"p_kind":"assignment","p_out_of":100})
        if st!=200: print(name,"create",i,st,a); break
        st,f=req("/rest/v1/rpc/file_assignment",token=btok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
        if st!=200: print(name,"file",i,st,f); break
    st,bp=req(f"/rest/v1/players?select=id,cash,price&id=eq.{bot}",token=btok)
    low=float(bp[0]["price"]) if st==200 and bp else 0
    st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit={avail}",token=btok)
    ids=[x["id"] for x in g] if st==200 and isinstance(g,list) else []
    h=held(ptok,bot); qty=max(0,5000-h)
    if qty>0 and low>0:
        st,buy=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":bot,"p_side":"buy","p_shares":qty})
        print(name,"low",low,"buy",qty,st,buy if st!=200 else "")
    for gid in ids:
        st,f=req("/rest/v1/rpc/fix_filing",token=btok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
        if st!=200: print(name,"fix",gid,st,f); break
    bp2=player(btok,bot)
    print(name,"final",bp2["price"] if bp2 else None)
def pump_own(ptok):
    count=grade_count(ptok); avail=max(0,30-count)
    print("OWN grades",count,"avail",avail)
    if avail<=0: return
    for i in range(avail):
        st,a=req("/rest/v1/rpc/create_assignment",token=ptok,method="POST",body={"p_league":CH,"p_name":f"ZZ own max {i}","p_subject":SUBJECTS[i%len(SUBJECTS)],"p_kind":"assignment","p_out_of":100})
        if st!=200: print("own create",i,st,a); break
        st,f=req("/rest/v1/rpc/file_assignment",token=ptok,method="POST",body={"p_assignment":a["id"],"p_got":0,"p_out_of":100})
        if st!=200: print("own file",i,st,f); break
    p=player(ptok,PEEPS); low=float(p["price"])
    st,g=req(f"/rest/v1/grade_entries?select=id&order=created_at.desc&limit={avail}",token=ptok)
    ids=[x["id"] for x in g] if st==200 and isinstance(g,list) else []
    h=held(ptok,PEEPS); qty=max(0,5000-h)
    if qty>0 and low>0:
        st,buy=req("/rest/v1/rpc/trade",token=ptok,method="POST",body={"p_stock":PEEPS,"p_side":"buy","p_shares":qty})
        print("OWN low",low,"buy",qty,st,buy if st!=200 else "")
    for gid in ids:
        st,f=req("/rest/v1/rpc/fix_filing",token=ptok,method="POST",body={"p_entry":gid,"p_got":100,"p_out_of":100})
        if st!=200: print("OWN fix",gid,st,f); break
    print("OWN final",player(ptok,PEEPS))
ptok=login("thepeeps191",PW_MAIN)
for name in BOTS:
    pump_bot(name,ptok)
pump_own(ptok)
st,s=req(f"/rest/v1/league_standings?select=*&league_id=eq.{CH}&order=net_worth.desc&limit=5",token=ptok)
print("TOP5",json.dumps(s))
