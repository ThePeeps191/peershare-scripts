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
MAX_PAIRS = 30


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
        {"email": username + "@players.peershares.local", "password": PASSWORD},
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


def standings(token, player_id):
    status, body = get(
        "/rest/v1/league_standings?select=*&league_id=eq.{}&player_id=eq.{}".format(
            LEAGUE, player_id
        ),
        token,
    )
    return body if status == 200 else body


def money(value):
    return "P${:,.2f}".format(float(value))


def main():
    target = login(TARGET_USER)
    buyer = login(BUYER_USER)
    observer = login(OBSERVER_USER)

    status, players = get(
        "/rest/v1/players?select=id,display_name,ticker,cash,price"
        "&league_id=eq.{}&ticker=in.(JAFU,JAHS)".format(LEAGUE),
        observer,
    )
    by_name = {p["display_name"]: p for p in players}
    target_id = by_name[TARGET_USER]["id"]
    buyer_id = by_name[BUYER_USER]["id"]
    print("target:", json.dumps(by_name[TARGET_USER]))
    print("buyer:", json.dumps(by_name[BUYER_USER]))

    status, outside = get(
        "/rest/v1/holdings?select=*&stock_id=eq.{}&owner_id=neq.{}".format(
            target_id, target_id
        ),
        observer,
    )
    print("outside holders before test:", json.dumps(outside))

    status, res = rpc(
        "trade", {"p_stock": target_id, "p_side": "buy", "p_shares": 100}, target
    )
    print("target buys 100 own shares:", status, json.dumps(res))
    status, res = rpc(
        "trade", {"p_stock": target_id, "p_side": "buy", "p_shares": 100}, buyer
    )
    print("buyer buys 100 target shares:", status, json.dumps(res))
    print("target after buys:", json.dumps(player(observer, target_id)))
    print("buyer after buys:", json.dumps(player(observer, buyer_id)))

    for pair in range(1, MAX_PAIRS + 1):
        subject = "ZZPump{:02d}".format(pair)
        low_name = "TEST low {:02d} (ignore)".format(pair)
        high_name = "TEST high {:02d} (ignore)".format(pair)

        status, low_a = rpc(
            "create_assignment",
            {
                "p_league": LEAGUE,
                "p_name": low_name,
                "p_subject": subject,
                "p_kind": "test",
                "p_out_of": 100,
            },
            target,
        )
        if status != 200:
            print("pair {}: create low failed: {} {}".format(pair, status, low_a))
            break

        status, low_f = rpc(
            "file_assignment",
            {"p_assignment": low_a["id"], "p_got": 1, "p_out_of": 100},
            target,
        )
        if status != 200:
            print("pair {}: low filing failed: {} {}".format(pair, status, low_f))
            break

        status, high_a = rpc(
            "create_assignment",
            {
                "p_league": LEAGUE,
                "p_name": high_name,
                "p_subject": subject,
                "p_kind": "test",
                "p_out_of": 100,
            },
            target,
        )
        if status != 200:
            print("pair {}: create high failed: {} {}".format(pair, status, high_a))
            break

        status, high_f = rpc(
            "file_assignment",
            {"p_assignment": high_a["id"], "p_got": 100, "p_out_of": 100},
            target,
        )
        if status != 200:
            print("pair {}: high filing failed: {} {}".format(pair, status, high_f))
            break

        p = player(observer, target_id)
        print(
            "pair {:02d}: price={} move={} dividends={}".format(
                pair,
                money(p["price"]),
                high_f.get("move_pct"),
                high_f.get("dividends_paid"),
            )
        )
        time.sleep(0.15)

    final_target = player(observer, target_id)
    final_buyer = player(observer, buyer_id)
    print("final target:", json.dumps(final_target))
    print("final buyer:", json.dumps(final_buyer))
    print("target standings:", json.dumps(standings(observer, target_id)))
    print("buyer standings:", json.dumps(standings(observer, buyer_id)))

    for name, token, pid in (
        ("target", target, target_id),
        ("buyer", buyer, buyer_id),
    ):
        status, payouts = get(
            "/rest/v1/payouts?select=reason,amount&player_id=eq." + pid, token
        )
        print(name + " payouts:", json.dumps(payouts))


if __name__ == "__main__":
    main()
