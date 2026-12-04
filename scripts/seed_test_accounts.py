#!/usr/bin/env python3
"""Seed owner-authorized PeerShares test accounts into the Churchill league.

Usage (PowerShell):
    $env:NUM_ACCOUNTS=5; python seed_test_accounts.py

Usage (bash):
    NUM_ACCOUNTS=5 python seed_test_accounts.py

Defaults to 5 accounts named justin67_1 .. justin67_5. Each account is
created through the app's signup function, logged in, and joined to the
public Sir Winston Churchill League. Re-running is safe: existing accounts
are logged into instead of recreated, and existing league membership is
treated as success.
"""

import csv
import json
import os
import sys
import time
from urllib import error, request

NUM_ACCOUNTS = int(os.environ.get("NUM_ACCOUNTS", "5"))
USERNAME_PREFIX = os.environ.get("USERNAME_PREFIX", "justin67_")
PASSWORD = os.environ.get("PEERSHARES_TEST_PASSWORD", os.environ.get("PEERSHARES_TEST_PASSWORD", ""))
SUPABASE_URL = "https://wyvzumzirhbltwpaelcm.supabase.co"
PUBLISHABLE_KEY = "sb_publishable_CKLBZqGs1n05gPZ4wv_dDA_RzYXxqw7"
LEAGUE_ID = "ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a"
LEAGUE_NAME = "Sir Winston Churchill League"
LEAGUE_CODE = "FPGAV6"
REQUEST_DELAY = float(os.environ.get("REQUEST_DELAY", "0.4"))
EMAIL_DOMAIN = "players.peershares.local"
RESULTS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "seed_results.csv"
)


def api_post(path, payload, token=None, retries=3):
    url = SUPABASE_URL + path
    data = json.dumps(payload).encode("utf-8")

    for attempt in range(retries):
        req = request.Request(url, data=data, method="POST")
        req.add_header("apikey", PUBLISHABLE_KEY)
        req.add_header("Content-Type", "application/json")
        if token:
            req.add_header("Authorization", "Bearer " + token)

        try:
            with request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if raw else None)
        except error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                body = raw
            if exc.code == 429 and attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            return exc.code, body
        except (error.URLError, TimeoutError) as exc:
            if attempt < retries - 1:
                time.sleep(2 ** attempt)
                continue
            return 0, {"error": str(exc)}

    return 0, {"error": "request failed"}


def signup(username):
    return api_post(
        "/functions/v1/signup", {"username": username, "password": PASSWORD}
    )


def login(username):
    return api_post(
        "/auth/v1/token?grant_type=password",
        {"email": username + "@" + EMAIL_DOMAIN, "password": PASSWORD},
    )


def ticker_for(index, attempt):
    n = (index - 1) * 50 + attempt
    chars = []
    for _ in range(3):
        chars.append(chr(ord("A") + (n % 26)))
        n //= 26
    return "J" + "".join(reversed(chars))


def join_league(token, display_name, ticker, use_code=False):
    payload = {
        "p_code": LEAGUE_CODE if use_code else None,
        "p_league_id": None if use_code else LEAGUE_ID,
        "p_display_name": display_name,
        "p_ticker": ticker,
        "p_motto": "owner-authorized test account",
        "p_player_hue": 210,
        "p_icon": "star",
    }
    return api_post("/rest/v1/rpc/join_league", payload, token=token)


def message_of(body):
    if isinstance(body, dict):
        return str(body.get("message") or body.get("error") or body)
    return str(body)


def write_row(writer, index, username, user_id="", display_name="", ticker="",
              status="", detail=""):
    writer.writerow(
        {
            "index": index,
            "username": username,
            "user_id": user_id,
            "display_name": display_name,
            "ticker": ticker,
            "status": status,
            "detail": detail,
        }
    )


def main():
    if NUM_ACCOUNTS < 1:
        sys.exit("NUM_ACCOUNTS must be at least 1")

    print("Target: {} ({})".format(LEAGUE_NAME, LEAGUE_ID))
    print("Accounts: {}1 .. {}{}".format(USERNAME_PREFIX, USERNAME_PREFIX, NUM_ACCOUNTS))
    print("Results: {}".format(RESULTS_FILE))
    print()

    created = 0
    joined = 0
    failed = 0

    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "index",
                "username",
                "user_id",
                "display_name",
                "ticker",
                "status",
                "detail",
            ],
        )
        writer.writeheader()

        for i in range(1, NUM_ACCOUNTS + 1):
            username = "{}{}".format(USERNAME_PREFIX, i)
            display_name = username
            print("[{}/{}] {}".format(i, NUM_ACCOUNTS, username))

            status, body = signup(username)
            if status == 200:
                created += 1
                print("  signup: created")
            elif status == 409:
                print("  signup: already exists, logging in")
            else:
                detail = message_of(body)
                print("  signup failed ({}): {}".format(status, detail))
                write_row(writer, i, username, status="signup_failed", detail=detail)
                failed += 1
                fh.flush()
                time.sleep(REQUEST_DELAY)
                continue

            status, body = login(username)
            if status != 200 or not isinstance(body, dict) or "access_token" not in body:
                detail = message_of(body)
                print("  login failed ({}): {}".format(status, detail))
                write_row(writer, i, username, status="login_failed", detail=detail)
                failed += 1
                fh.flush()
                time.sleep(REQUEST_DELAY)
                continue

            token = body["access_token"]
            user_id = (body.get("user") or {}).get("id", "")
            print("  login: ok")

            ticker = ""
            join_status = None
            join_body = None

            for attempt in range(20):
                ticker = ticker_for(i, attempt)
                join_status, join_body = join_league(token, display_name, ticker)
                msg = message_of(join_body).lower()

                if join_status == 200:
                    break
                if "already in" in msg:
                    join_status = 200
                    break
                if "private" in msg or "invite" in msg:
                    join_status, join_body = join_league(
                        token, display_name, ticker, use_code=True
                    )
                    msg = message_of(join_body).lower()
                    if join_status == 200 or "already in" in msg:
                        if "already in" in msg:
                            join_status = 200
                        break
                if "ticker" in msg or "duplicate" in msg or "unique" in msg:
                    continue
                break

            if join_status == 200:
                joined += 1
                print("  joined as {}".format(ticker))
                write_row(
                    writer,
                    i,
                    username,
                    user_id=user_id,
                    display_name=display_name,
                    ticker=ticker,
                    status="joined",
                )
            else:
                detail = message_of(join_body)
                print("  join failed ({}): {}".format(join_status, detail))
                write_row(
                    writer,
                    i,
                    username,
                    user_id=user_id,
                    display_name=display_name,
                    ticker=ticker,
                    status="join_failed",
                    detail=detail,
                )
                failed += 1

            fh.flush()
            time.sleep(REQUEST_DELAY)

    print()
    print("Done: {} created, {} joined, {} failed".format(created, joined, failed))
    print("Password: the PEERSHARES_TEST_PASSWORD value (default is in this script).")
    print("Results saved to {}".format(RESULTS_FILE))


if __name__ == "__main__":
    main()
