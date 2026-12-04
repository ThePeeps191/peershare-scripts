# PeerShares Scripts

Authorized test scripts for the PeerShares / Sir Winston Churchill League project.

## Configuration

Set credentials in the environment; nothing is hardcoded:

```powershell
$env:PEERSHARES_TEST_PASSWORD = "your-test-account-password"
$env:PEERSHARES_USER = "thepeeps191"
$env:PEERSHARES_PASSWORD = "your-main-password"
```

The Supabase publishable key is public and is embedded in the scripts. Do not add
service-role keys, session tokens, or real passwords to this repository.

## Scripts

- `seed_test_accounts.py` — create/join bulk test accounts in a league.
- `churchill_networth_pump.py` — target pump with low/high assignment pairs.
- `churchill_pump_test.py` — single pump/sell probe.
- `churchill_rotation.py` — rotate cash through accounts, buy-pump-sell.
- `tungsahur_pump_rotate.py` — the same rotation for tungsahur accounts.
- `kick_test.py` / `kick_chain.py` — commissioner-kick payout probe/chain.
- `jaydenlam_kick_max.py` — multi-league kick chain setup.
- `reset_probe.py` — check whether reset_baselines resets the grade cap.
- `delete_pump_probe.py` — check whether filed assignments can be deleted.
- `legacy_grade_probe.py` — probe the legacy `file_grade` RPC.
- `rejoin_churchill.py` — log in existing accounts and request/join Churchill.
- `check_peeps.py` / `check_current.py` — read-only league/account checks.
- `pump_thepeeps.py` — the current thepeeps191 private-league kick run.
- `thepeeps_daily_max.py` — next-day plan: replace old private leagues with
  25k-start leagues and use jaydenlam_1's grades.

## Notes

Current app limits observed: 8 grades per 24h, one price move per day, 12h hold
on bought shares, 500 shares per player, 40 players per league, 2 leagues
created per day, and signup 429 after 12 accounts. Commissioner kick bypasses
the sell lock but not the one-move price cap.

The Churchill league currently requires approval (`require_approval: true`), so
pending joins are not members until the commissioner approves them.

## Warning

These scripts mutate test leagues and destroy share value on kick. Use only on
accounts/leagues you own or are authorized to test.
