import os
import json
import time
from urllib import error, request

BASE = "https://wyvzumzirhbltwpaelcm.supabase.co"
KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
LEAGUE = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", "")
TARGET_USER = "justin67_5"
BUYER_USER = "justin67_4"
OBSERVER_USER = "justin67_1"


def call(method, path, payload=None, token=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = request.Request(BASE + path, data=data, method=method)
    req.add_header("apikey", KEY)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else None
    except error.HTTPError as exc:
        raw = exc.read().decode()
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def login(username):
    status, body = call(
        "POST",
        "/auth/v1/token?grant_type=password",
        {
            "email": username + "@players.peershares.local",
            "password": PASSWORD,
        },
    )
    if status != 200:
        raise SystemExit("login failed for {}: {} {}".format(username, status, body))
    return body["access_token"]


def rpc(name, payload, token):
    return call("POST", "/rest/v1/rpc/" + name, payload, token)


def get(path, token):
    return call("GET", path, None, token)


def player(token, player_id):
    status, body = get(
        "/rest/v1/players?select=id,display_name,ticker,cash,price&id=eq." + player_id,
        token,
    )
    return body[0] if status == 200 and body else body


def main():
    target = login(TARGET_USER)
    buyer = login(BUYER_USER)
    observer = login(OBSERVER_USER)

    status, players = get(
        "/rest/v1/players?select=id,display_name,ticker,cash,price"
        "&league_id=eq.{}&ticker=in.(JAFU,JAHS)".format(LEAGUE),
        observer,
    )
    print("players:", json.dumps(players))
    by_name = {p["display_name"]: p for p in players}
    target_id = by_name[TARGET_USER]["id"]
    buyer_id = by_name[BUYER_USER]["id"]

    status, outside = get(
        "/rest/v1/holdings?select=*&stock_id=eq.{}&owner_id=neq.{}".format(
            target_id, target_id
        ),
        observer,
    )
    print("outside holders of target before test:", json.dumps(outside))

    status, trade = rpc(
        "trade", {"p_stock": target_id, "p_side": "buy", "p_shares": 100}, buyer
    )
    print("buyer buys 100 target shares:", status, json.dumps(trade))
    print("target after buy:", json.dumps(player(observer, target_id)))
    print("buyer after buy:", json.dumps(player(observer, buyer_id)))

    status, a1 = rpc(
        "create_assignment",
        {
            "p_league": LEAGUE,
            "p_name": "TEST baseline (ignore)",
            "p_subject": "ZZTest",
            "p_kind": "test",
            "p_out_of": 100,
        },
        target,
    )
    print("create baseline assignment:", status, json.dumps(a1))
    if status != 200:
        raise SystemExit("could not create assignment")
    a1_id = a1["id"]

    status, f1 = rpc(
        "file_assignment", {"p_assignment": a1_id, "p_got": 1, "p_out_of": 100}, target
    )
    print("target files low baseline 1/100:", status, json.dumps(f1))
    print("target after baseline:", json.dumps(player(observer, target_id)))

    status, a2 = rpc(
        "create_assignment",
        {
            "p_league": LEAGUE,
            "p_name": "TEST pump (ignore)",
            "p_subject": "ZZTest",
            "p_kind": "test",
            "p_out_of": 100,
        },
        target,
    )
    print("create pump assignment:", status, json.dumps(a2))
    if status != 200:
        raise SystemExit("could not create second assignment")
    a2_id = a2["id"]

    status, f2 = rpc(
        "file_assignment",
        {"p_assignment": a2_id, "p_got": 100, "p_out_of": 100},
        target,
    )
    print("target files high 100/100:", status, json.dumps(f2))
    print("target after pump:", json.dumps(player(observer, target_id)))
    print("buyer after pump:", json.dumps(player(observer, buyer_id)))

    status, payouts = get(
        "/rest/v1/payouts?select=reason,amount,stock_id,created_at&player_id=eq."
        + buyer_id,
        buyer,
    )
    print("buyer payouts after pump:", json.dumps(payouts))

    status, sell = rpc(
        "trade", {"p_stock": target_id, "p_side": "sell", "p_shares": 100}, buyer
    )
    print("buyer sells 100 target shares:", status, json.dumps(sell))
    print("target after sell:", json.dumps(player(observer, target_id)))
    print("buyer after sell:", json.dumps(player(observer, buyer_id)))

    status, holdings = get(
        "/rest/v1/holdings?select=*&owner_id=eq." + buyer_id, buyer
    )
    print("buyer holdings after sell:", json.dumps(holdings))

    status, p2 = get(
        "/rest/v1/payouts?select=reason,amount,stock_id,created_at&player_id=eq."
        + buyer_id,
        buyer,
    )
    print("buyer payouts final:", json.dumps(p2))


if __name__ == "__main__":
    main()
