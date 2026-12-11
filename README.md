# PeerShares Scripts

Authorized test scripts for the PeerShares / Sir Winston Churchill League project.

## Configuration

Set credentials in the environment; nothing is hardcoded:

```powershell
$env:PEERSHARES_TEST_PASSWORD = "your-test-account-password"
$env:PEERSHARES_USER = "thepeeps191"
$env:PEERSHARES_PASSWORD = "your-main-password"
$env:PEERSHARES_KKMOGS_PASSWORD = "your-churchill-test-account-password"
```

The Supabase publishable key is public and embedded in the scripts. Do not add
service-role keys, session tokens, or real passwords to this repository.

## Current State (2026-12-10 18:00 UTC)

Old league **insider trading** (`ea9bf40a-4687-4e4a-aeb3-720c0ba6e22a`, code
`NSIDER`, public, commissioner `thepeeps191`):

- Rules: `filings_day 30`, `move_cap 400`, `daily_cap 900`,
  `hold_hours 0`, `position_cap 5000`, `dividend 80`
- New features enabled: index fund, leveraged funds, 1% fee, 30s cooldown
- Leaderboard:
  - **thepeeps191** - `P$1,099,842,179,258.50` (database now accepts 1T+)
  - **Logical Investment** - `P$465,880,278.09`
  - ray1 - `P$243,179.02`
- thepeeps191:
  - Cash `P$1,099,771,063,608.50`
  - Stock `P$71,115,650.00`
  - `1,250` shares of **DWDW Leveraged ETF** (fund `7`, 999999x, ~P$6,625)
  - `1,000` shares each of funds `9`, `10`, `11`; fund `8` created unfunded
  - `199` pre-created unfiled bot assignments ready for the 7:10 trigger
  - thepeeps191 is not an app admin (`am_i_admin = false`)

New league **Sir Winston Churchill League**
(`1fe67308-516a-43e3-9d03-46bc49abb589`, code `CHRCHL`, approval required):

- Rules: `filings_day 4`, `move_cap 15`, `daily_cap 900`,
  `hold_hours 6`, `position_cap 500`, `dividend 50`
- `thepeeps191` was removed from this league
- `kkmogsjaydenlam` is the test account used for Churchill probes

## Observed Limits

- **Site-wide 30 filings per rolling 24 hours** (not per league, not per user)
- `create_assignment`: 10 per user per day
- `create_lev_fund`: **10 leveraged products per hour**
- `trade`: 1 to 1,000 shares per trade
- the old league: 30s trade cooldown and 1% fee
- 6h hold in Churchill
- signup rate limit: `429` after roughly 12 accounts per window
- direct `INSERT`/`UPDATE` on `players`, `leagues`, `assignments`, etc. is
  denied (`403`) to authenticated users
- commissioner RPCs (`kick`, `unban`, `rules`, `settings`, `answer_request`,
  `delete_assignment`) are correctly gated
- thepeeps191 is not an admin; admin RPCs are unavailable

## New App Features Found

- Index fund: `index_holdings`, `index_trades`, `index_events`,
  `trade_index(p_league, p_side, p_shares)`
- 3x and custom leveraged funds: `lev_funds`, `lev_positions`, `lev_trades`,
  `lev_events`
- `create_lev_fund(p_league, p_name, p_kind, p_stock, p_mult)` (max 999999x
  in chaos leagues)
- `trade_lev(p_fund, p_side, p_shares)`; leveraged position cap is
  `position_cap / 4` (1,250 shares in the old league)
- `set_lev_open`; fund can be closed to new buys
- Bear positions: `open_bear`, `close_bear`, `bear_positions`
- Admin/moderation RPCs: `admin_set_player`, `admin_reverse_trade`,
  `admin_void_filing`, `admin_delete_league`, `admin_delete_account`,
  `mark_cheat`, `clear_cheat`
- Global 30/24h filing cap shown by `file_assignment`

## Current Strategy

Scale inside the old `insider trading` league:

1. Keep `thepeeps191`'s **999999x DWDW Leveraged ETFs** open and funded.
2. Use the **199 pre-created bot assignments**; do not create assignments at
   7:10.
3. At 7:10 PM, file high 100/100 grades against the first 30 assignments.
4. Every high filing moves thepeeps191's own stock and reprices every
   funded 999999x ETF at once.
5. A move as small as **+0.37%** passes Logical Investment. A normal
   high-grade move near **+9.5%** on the current fund stack projects
   roughly **P$1.9T**; +400% projects tens of trillions.

The global cap resets from the oldest filing in the current 30:

- Oldest observed: `2026-12-10T01:08:43.600Z`
- Local reset: **7:08:43 PM** (UTC-6) on 2026-12-10
- Full window clears: **~7:09:00 PM**
- Trigger: **7:10 PM local**

Scheduled Windows tasks (local only; credentials are not in the repo):

- `PeerSharesPrep` - 5:59 PM, creates/funds as many leveraged ETFs as the
  10/hour fund cap allows, stops at 7:05 PM, log `prep_funds.log`.
- `PeerSharesTrigger` - 7:10 PM, loads `prep_assignments.json`, files 30 high
  grades, retries on the site-wide cap, log `trigger_vertical.log`.

## Scripts

### Setup and accounts

- `seed_test_accounts.py` - create/join bulk test accounts in a league.
- `rejoin_churchill.py` - log in existing accounts and request/join Churchill.
- `remove_kevin_leo.py` - remove kevincui/leo from the league.

### Pumps and rotation

- `churchill_networth_pump.py` - target pump with low/high assignment pairs.
- `churchill_pump_test.py` - single pump/sell probe.
- `churchill_rotation.py` - rotate cash through accounts, buy-pump-sell.
- `tungsahur_pump_rotate.py` - rotation for tungsahur accounts.
- `kick_test.py` / `kick_chain.py` - commissioner-kick payout probe/chain.
- `jaydenlam_kick_max.py` - multi-league kick chain setup.
- `pump_thepeeps.py` - thepeeps191 private-league kick run.
- `thepeeps_daily_max.py` - next-day private-league plan.
- `kevin_leo_pump.py` - kevincui/leo crash-buy-fix run.
- `peepbot_pump.py` - seed, set subjects, crash-buy-fix, park shares.
- `peeps_pump_now.py` - current crash-buy-fix on thepeeps191.
- `peeps_bot_feed.py` - bots create assignments; thepeeps191 files high.
- `peeps_beat_logical.py` - current 30-filing high-grade run.
- `peeps_fill_high.py` - fill high grades through other league assignments.
- `pump_both.py` - old-league thepeeps and new-league kkmogs pump pass.
- `buy_dwdw.py` - buy thepeeps191's own DWDW shares.

### New-feature scripts

- `check_new.py` - current league/player/leaderboard state.
- `check_funds.py` - index fund, leveraged funds, positions, and logical state.
- `create_peeps_lev.py` - create the 999999x leveraged fund on thepeeps191.
- `buy_peeps_lev.py` / `buy_peeps_lev2.py` - buy 1,000 + 250 fund shares.
- `trigger_peeps_fund.py` - attempt a bot filing to reprice the fund.
- `test_second_fund.py` - verify a second leveraged fund can be created.

### Vertical prep and trigger

- `prep_funds.py` - create/fund leveraged ETFs until 7:05 PM under the
  10/hour fund cap; writes `prep_funds.json`.
- `prep_vertical.py` - combined assignment pre-creation plus fund loop; writes
  `prep_assignments.json`.
- `trigger_vertical.py` - wait until 7:10 PM, load `prep_assignments.json`,
  and file 30 high grades with site-wide cap retries.
- `data/prep_assignments.json` - the 199 assignment IDs prepared for the
  trigger.

### Security probes

- `auth_matrix.py` - non-commissioner access to commissioner RPCs.
- `rls_matrix.py` - RLS reads and direct-write checks.
- `idor_rpc2.py` - `file_assignment` owner-check bypass proof of concept.
- `churchill_disrupt.py` - kkmogs assignment-ID hijack run.
- `churchill_disrupt2.py` / `churchill_disrupt3.py` - assignment-ID sweeps.
- `edge_tests.py` - foreign `create_assignment`, direct inserts, bad trades.
- `kkmogs_state.py` - Churchill players and assignments.
- `new_assignments.py` - assignments table shape check.
- `self_approve.py` - non-commissioner join-request approval probe.
- `kicked_file.py` - removed-player assignment-filing probe.
- `probe_rules.py` - rule-cap validation probe.
- `probe_kind.py` - assignment-kind cap probe.

### Utility checks

- `check_peeps.py`, `check_current.py`, `fix_own.py`, `last_slot.py`,
  `retry_jayden.py`.
- `current_state2.py` - current thepeeps/fund/leaderboard snapshot.
- `test_caps_now.py` - verify the site-wide filing cap state.
- `reset_time.py` - inspect recent price events and compute the rolling cap
  reset.
- `test_second_fund.py` - fund-creation cap probe.

## Findings

1. **`file_assignment` ownership bypass**
   - Any member of a league can file a grade against another member's
     assignment if they know the assignment ID.
   - The grade applies to the **caller**, not the assignment owner; the
     assignment's filing counter is consumed.
   - Assignment IDs are sequential integers, so they are easy to enumerate.
   - This is a self-cap-bypass / assignment-integrity bug, not a direct remote
     net-worth wipe.

2. **`fix_filing` is protected**
   - Non-owner attempts return `That filing isn't yours.`

3. **Commissioner controls are protected**
   - Rules, league updates, kick, unban, join-request approval, and
     assignment deletion all reject non-commissioners.

4. **Direct table writes are protected**
   - `INSERT`/`UPDATE` on players, leagues, assignments, etc. returns `403`.

5. **Global filing cap**
   - `file_assignment` returns
     `Site-wide limit reached: 30 filings per 24 hours.` after the cap.

6. **Leveraged fund path**
   - Logical Investment used a **999999x leveraged ETF** on its own stock.
   - thepeeps191 replicated it with `DWDW Leveraged ETF` (fund `7`) and
     additional funds `8`-`11`.
   - `create_lev_fund` is limited to **10 leveraged products per hour**;
     fund positions are capped at `position_cap / 4` (1,250 shares).
   - The current fund stack is armed but not yet repriced: a single stock
     move at 7:10 PM multiplies every funded ETF at once.

## Warning

These scripts mutate test leagues, can consume assignments, crash test stock
prices, and destroy value on kick. Use only on accounts and leagues you own or
are authorized to test.
