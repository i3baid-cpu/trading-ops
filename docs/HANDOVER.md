# Handover: state of the trading setup as of 3 December 2026

Read this first in every Claude Code session on the VPS. It is the memory of the audit and build work done on
30 and 31 October 2026 with Claude in the chat. Abdullah talks to you directly now; the rules below are his.

## Who and what
* Abdullah AlOmran, Kuwait (UTC+3). IT project manager, not a professional trader. Human in the loop: you
  analyse, propose and prepare; he approves anything that changes a running bot or moves money.
* Goals he stated: income from crypto (originally $600/month, which the data does not support), and a stock bot
  that tracks or beats the S&P 500. The evidence so far: no strategy here beats SPY; TrendFilter halves the
  drawdown for about SPY's return. Say this plainly whenever expectations drift.
* Hard rules: Freqtrade stays dry run and Lumibot stays paper until he approves a go live in writing. The
  dashboard is read only. No secrets in chat, logs, reports or the repository. New strategies are new files.

## What runs on this VPS (Hetzner, Ubuntu, 4 GB)
| Container | What | State | How to change |
|---|---|---|---|
| freqtrade | MemeSleeveV4 (V3's rules, SOL added), 4h, DOGE PEPE SHIB FLOKI SOL /USDT, Binance spot, stake 25 USDT, max 3 | DRY RUN; V3 ran 2026-10-30 21:26 to 2026-11-03 12:06 UTC with 0 trades; V4 since 2026-11-03 12:06 UTC (log: strategy V4, max_open_trades 3, whitelist 5 pairs, no errors); 0 V4 trades and 0 orders to 3 Dec, BTC gate shut on every daily close since 5 Nov (`results/review_2026-12-03.md`); Telegram alerts on | Strategy, pairs and max_open_trades are in `/root/freqtrade/config.json` (root only; backup before V4: `config.json.bak-20261103-pre-v4`). `sudo ft-swap-strategy` allows only V1/2/3, so V4 was set as root. `user_data/backtest_config.json` is the secrets free mirror (V4, 5 pairs, max 3 since 3 Nov; previous copy `~claude-ops/backtest_config.bak-20261103-pre-v4.json`); to reproduce V3 runs pass `--strategy MemeSleeveV3 --pairs DOGE/USDT PEPE/USDT SHIB/USDT FLOKI/USDT --max-open-trades 2`. |
| lumibot | TrendFilter: SPY, QQQ and SPUS (SPUS since 17 Nov), hold while last completed close > SMA200 (1% band), monthly check, fractional shares, $1,500 sleeve inside a $100k paper account, Telegram alerts | PAPER since 2026-10-30 21:54 UTC; rebuilt 2026-11-01 10:43 UTC with the state file fix (d47dd0b), restarts 0, ledger loaded `{'realized': 0.0, 'pos': {}}`, first check 2026-11-02 14:31 UTC: ledger reconciled at 0/0, both above SMA200, bought 0.645 SPY @ 759.36 and 0.705 QQQ @ 695.14 (both filled, no rejects, no `.invalid` file; Abdullah confirmed the Telegram alert arrived, 3 Nov); restarted 2026-11-17 13:14 UTC to load SPUS (reconcile: SPY 0.645, QQQ 0.705, SPUS 0.0); 1 Dec check: SPY held (+0.23% over SMA200), QQQ sold 0.705 @ 660.96 (realized −24.10), SPUS not bought (−1.24%), no rejects; ledger SPY 0.645, QQQ 0, SPUS 0 matches the positions Lumibot read from Alpaca on 2 Dec; next check 4 Jan 2027 | config `/root/lumibot/config.json` (root), strategy `/root/lumibot/strategies/trend_filter.py` (repo copy `fixes/alpaca/strategies/trend_filter.py`, in sync since 327a318), ledger `strategies/trend_filter_state.json`; `docker compose up -d --build` as root |
| trading-dashboard | Streamlit dashboard, 10 tabs (Freqtrade, Alpaca, Stock Check, Robinhood, Risk, Performance, Strategies, Trades, Health, Signals; deployed 2026-11-03 12:24 UTC from 15b3731 (V4 panel, Metals in Stock Check), data, CRT and metals tests passed in the running container; since 2026-11-17 12:45 UTC the auto deploy runs 4e6c51c (pull request 4), still the latest dashboard code on 3 Dec (107bfeb changed no dashboard file); rollback image deploy-dashboard:pre-20261101 is older (8c845bd), so roll back by reverting in the repo instead). The auto-deploy cron is installed and works (rebuilt ada432a at 12:14 UTC on its own; its log shows two deploy key failures, `Permission denied (publickey)`, last 25 Nov 15:45 UTC, and a fetch worked on 3 Dec), but neither it nor the Dockerfile runs the tests: after a dashboard change, run as root `for t in test_data test_crt test_metals test_daralsabaek; do docker exec -e DASH_MODE=file trading-dashboard python tests/$t.py 2>&1 \| tail -2; done`, reads the dry run sqlite, the Lumibot ledger and config, Yahoo daily data for the Stock Check tab | on 127.0.0.1:8501 and 100.99.81.45:8501 (Tailscale) | `cd /root/trading-ops && git pull --ff-only origin main && docker compose -f deploy/docker-compose.dashboard.yml up -d --build` as root |
| weekly-audit (cron, Sunday 06:17 UTC) | read only audit by `claude -p`, report to Telegram and `~/trading_fixes/results/weekly/` | first run verified 2026-11-01 06:17 UTC: report `~/trading_fixes/results/weekly/2026-11-01.md` written, Telegram message arrived (Abdullah confirmed); 8, 15 and 22 Nov ran; **29 Nov failed** (Claude's login had expired; the file holds only the error); Claude logged in again for claude-ops on 3 Dec, check the 6 Dec run; reports copied to `results/weekly/` on 3 Dec | `/usr/local/sbin/weekly-audit` as root |

VPS reboot 2026-11-03 12:51:56 UTC (Abdullah): all three containers came back on their own at 12:52:10 UTC
(restart policy unless-stopped, restarts 0). Freqtrade log: dry run, MemeSleeveV4, max_open_trades 3, 4h, 5 pairs,
no errors. Lumibot reloaded the ledger intact (SPY 0.645, QQQ 0.705, realized 0.0). Dashboard health 200.
VPS reboot 2026-11-16 11:40 UTC: freqtrade and lumibot came back, then restarted again at 11:45 UTC (cause not logged,
open item 10); dry run confirmed at both starts and the ledger reloaded intact (weekly report 22 Nov).

Users: root for config, .env, compose and sudo rules; `claude-ops` for Claude Code (ACLs deny it the secret files;
sudo allows only `docker restart freqtrade`, `docker logs --tail 200 freqtrade`, `ft-swap-strategy MemeSleeveV1/2/3`).
Found 1 Nov: claude-ops is also in the `docker` group, which is root equivalent and bypasses the sudo list and
the ACLs (see open item 1). Until Abdullah decides, use docker only for read only `ps`, `inspect` and `logs`.
Repository: `github.com/i3baid-cpu/trading-ops` (private), cloned at `/root/trading-ops`; deploy key on the VPS.

## Decisions taken, with the evidence
* MemeSleeveV1 (5m): −45% over 12 months, 7,836 trades, fees ate it. Retired. `results/freqtrade_v2.md`.
* MemeSleeveV2 (15m): −7.7% over 12 months and loses in both rising and falling regimes; the 15m exit shakes
  it out of moves. Rejected. `results/freqtrade_v2_regimes.md`.
* MemeSleeveV3 (4h breakout, BTC daily EMA100 gate, trailing 10% after +20%): +4.8% in sample (PF 1.34,
  152 trades), +0.4% in the not truly held out year (PF 1.19, 26 trades), p values 0.16 and 0.75. In position
  18 of 18 full rising months, out of 8 of 9 falling months. Ran as a forward test from 30 Oct to 3 Nov and made
  no trades; replaced by V4 (below). `results/freqtrade_v3.md`. Why no V3 trades: the gate was shut on the 30 and
  31 Oct closes (−0.57%, −0.29%) and reopened on the 1 Nov close (+0.69%, 78,354 vs EMA100 77,819); as of the
  2 Nov 08:00 4h candle no pair is above its 20 bar high, and DOGE, SHIB, FLOKI are below EMA50.
  `results/v3_gate_check_2026-11-02.md`, rerun with `python3 -I scripts/v3_gate_check.py`.
* Alpaca SmaCross 20/50 with 5%/10% brackets: +2% vs SPY +123% over 2021 to 2026; brackets and 15% max
  exposure made it uninvestable; bracket orders also reject fractional shares. Replaced.
* TrendFilter SMA200 monthly: picked on 2007 to 2016, run once on 2017 to 2026: CAGR 13.8% vs SPY 13.4%
  (price), max drawdown −19.9% vs −34.1%. 50/50 SPY/QQQ buy and hold made 17.5%; the filter buys drawdown
  protection with return. `results/alpaca_trendfilter.md`. Capital ladder he stated: $1,000 paper now, $2,000 if it proves out.
* TrendFilter state file fix (1 Nov, approved by Abdullah): the weekly audit found the ledger file empty, and
  `json.load` in `initialize()` would have crashed the bot on the next restart. An empty, missing or invalid file is
  now treated as no state: log and Telegram warning, the bad file kept as `trend_filter_state.json.invalid`, the
  ledger reseeded from broker positions on the first trading iteration. If that happens after trades, realized P&L
  resets to 0 and sizing returns to the $1,000 base. Trading rule unchanged, so edited in place (the same file was
  edited on 30 Oct). Commits 327a318 (repo copy was the 30 Oct original; synced with the deployed file, notify.py
  added) and d47dd0b. Evidence: `~/trading_fixes/results/weekly/2026-11-01.md` section 3.
* Robinhood (real money, about $1,120): ETH is 66% of the account against a 20% rule; manual meme sleeve lost
  −$5.11 on five $22 trades; FLOKI bought 30 Oct with no stop. Proposed rules in `fixes/robinhood/RULES_v2.md`.
  Open decisions for Abdullah: ETH (long term hold outside the rule, or reduce in steps), the FLOKI stop,
  closing the manual meme sleeve. Nothing on Robinhood is automated.
* CRT skill: the discretionary `crt-ict-trading-analyzer` was replaced by dashboard tab 3 · Stock Check (was tab H): deterministic rules on
  closed candles, NO SETUP veto on reward to risk, sizing in fils for Kuwaiti prices, a swing Stock read, a long
  term weekly read with a 3 tranche plan, Yahoo fundamentals, and a signal log (`results/crt/crt_log.csv`) that
  must reach 30 resolved signals before any rule is changed. Rules in `docs/CRT_RULES_v2.md`.
* Stock Check Metals (3 Nov, Abdullah asked to judge buy or wait on gold and silver): Market = Metals prices gold and
  silver in KWD per gram of 24K (Yahoo GC=F / SI=F in USD per ounce x KWD=X / 31.1035; no price if the rate is
  missing or outside 0.25 to 0.35), with 22K/21K/18K prices, a shop premium check, returns over 1 month to 10 years,
  distance from the 10 year high, volatility, worst fall and recovery, the gold/silver ratio, and the same weekly
  and daily rule reads sized in grams. Log entries are named GOLD_KWDG / SILVER_KWDG. Code `dashboard/metals.py`,
  tests `dashboard/tests/test_metals.py`. It is a rule read on international prices, not a forecast.
  The Kuwait gold price is Dar Al Sabaek (since 17 Nov, Abdullah's decision: it is where most people in Kuwait buy and
  sell gold). Its website's price address `api.daralsabaek.com/api/goldAndFundBalance/getMetalSellAndBuyPrices` needs no
  login; it is the dealer's own address, not a published service, and the same server takes orders, so only that one
  address may be called (`tests/test_data.py` fails on their order and login addresses). Live buy and sell prices for
  24K/22K/21K/18K, shown with the gap to the Yahoo price; the shop premium is over their buy price for the same karat.
  Gold only; silver stays on the international price. Not available if the reply looks wrong (`dashboard/daralsabaek.py`,
  `tests/test_daralsabaek.py`). On 17 Nov 12:22 UTC: 24K buy 39.112, sell 38.817 KWD/g (0.76% apart), about 1.8% over
  Yahoo. Log `results/metals/das_daily.csv` by `scripts/das_log.py`, one timestamped row per run, claude-ops crontab
  06:30 and 18:30 UTC, output in `~/das_log.log`; commit the CSV when updating the handover.
  MOCI (`moci.gov.kw`, Central Bank bulletin) was the reference until then; its log `results/metals/moci_daily.csv`
  (2 to 8 Nov) stays as history. It blocks scripts since 10 Nov 18:30 UTC (old address 403, new `new2.moci.gov.kw`
  behind a Sucuri browser check, which we do not get around), so `moci.py` and `moci_log.py` were removed.
* SOL / V4 study (2 Nov, run as claude-ops with `docker run`, which Abdullah approved for this study; plan
  `docs/RESEARCH_V4_PLAN.md`): V3 unchanged is profitable on the unseen 2020-08 to 2023-10 window on every coin and
  as a basket (+58 USDT, PF 1.46), but far below holding the coins. Of the 6 pre-declared variants, variant 5 (memes
  + SOL, max 3 open trades) won on window A (+79.4 USDT, PF 1.64) and held on B (+82.6, PF 1.38 vs V3's +52.1, PF 1.32);
  it passed fee 0.2%, 15m detail, ±25% neighbours and lookahead. Most of the gain is SOL; the third slot only adds
  capital. Profit comes from bull years (2021, 2024); about +25 USDT a year at 25 USDT stakes. It is a `config.json`
  change (SOL in the whitelist, max_open_trades 3), not new code, so no `MemeSleeveV4.py` was written.
  `results/research_v4_sol.md`.
* MemeSleeveV4 (3 Nov, Abdullah's decision): the dry run moved to variant 5 now instead of after 4 weekly reports,
  because V3 had no trades to review. `fixes/freqtrade/MemeSleeveV4.py` is V3's code with only the class name and
  header changed, so its trades are labelled V4; SOL and max_open_trades 3 are in `config.json`. Dashboard, gate
  script and /gate /status commands follow V4. Real money still needs his written approval.
* SPUS added to the paper TrendFilter (17 Nov, Abdullah's written decision): "I have decided to add SPUS to the paper
  TrendFilter bot. This is my written decision; it failed the drawdown test and I am adding it anyway." It failed
  criterion 3 of its study (drawdown 23.6% vs SPY 15.6%, limit 3 points worse; `results/research_islamic_etf.md`).
  Config: SPY, QQQ, SPUS; capital_usd 1,500 (was 1,000); stake_pct 0.3333 (≈$490 a symbol, the size SPY and QQQ already
  hold); max_open_positions 3; paper true. No code change: trend_filter.py adds an unseen symbol to the ledger as zero.
  SPUS is bought at the first monthly check with its close above SMA200 x 1.01 (17 Nov: +0.2%, inside the band).
  Dashboard caveat: the sleeve curve and "vs SPY only" apply $1,500 from the first fill, and the daily value line steps
  from ~1,000 to ~1,500 on the change day. Applied as root on 17 Nov: lumibot restarted 13:14 UTC, reconcile logged SPUS qty 0.0. SPUS was not bought at the
  1 Dec check (close 1.24% below SMA200), so a fractional SPUS order is still untried.

## Open items, in order
1. claude-ops is in the `docker` group (gid 983, found 1 Nov), which is root equivalent. Decision for Abdullah:
   remove it (`gpasswd -d claude-ops docker` as root, then add sudo rules for the read only lumibot commands
   Claude Code needs: `docker ps`, `docker logs --tail 200 lumibot`) or accept it knowingly.
2. Find what wrote the empty `trend_filter_state.json` (kept as `strategies/trend_filter_state.json.empty-bak`,
   it was already empty at the 06:17 UTC audit on 1 Nov; when it was created is not known). Still unknown.
3. Drift check: the repo copy of TrendFilter had fallen behind the VPS. `config_v2.json` was synced on 17 Nov (107bfeb)
   and the weekly reports were copied into `results/weekly/` on 3 Dec (copy each new one after the Sunday run);
   `backtest_v2.py` is still to compare with the repo.
4. BOURSA long term read for Abdullah (he is considering buying at 2698 fils for a 1 to 2 year hold): run tab
   3 · Stock Check with Horizon = Long term; the swing read on 29 Oct said DOWNTREND, RSI 29, support 2671.
5. Nice to have: watchlist mode in tab 3 · Stock Check (his Kuwaiti holdings KFH, BOURSA, WARBABANK, AZNOULA, ALG, BPCC);
   fill times in the Lumibot ledger; cancelled order alerts for Alpaca.
6. V4 forward test (since 2026-11-03 12:06 UTC): **reviewed 3 Dec** (`results/review_2026-12-03.md` section 3): 0 trades,
   0 orders. The BTC gate was open on 6 of 180 4h candles and no breakout fell in them; the backtest expects 0.37 trades
   in such a month and had no entry signal in 97% of comparable 30 day stretches on window B. Verdict: on track,
   unproven; nothing yet to compare with PF 1.64 / 1.38. Review again once V4 has closed trades. Optional root change: add MemeSleeveV4 to the sudo swap rule
   so a later swap does not need root. Rollback to V3 meanwhile: restore `config.json.bak-20261103-pre-v4` as root
   and restart.
7. On 2 Nov a Claude Code session ran as root, not claude-ops (git had no root identity; files it created in
   `/root/trading-ops` are root owned). Start sessions with `su - claude-ops`, then `cd ~/trading-ops && claude`.
8. Gold, **compared 3 Dec** (`results/review_2026-12-03.md` section 6): Dar Al Sabaek 24K buy averaged +1.44% over Yahoo
   on matching days (sd 0.95 points, 22 rows), daily changes correlate 0.98, but the level fell about 1.2 points around
   26 to 30 Nov: half the dealer's own pricing (its KWD price per USD ounce), half the GC=F futures price (looks like a
   contract roll). Not steady, so no correction to the panel. Keep logging; Yahoo's hourly KWD=X is not usable.
9. Weekly audit of 29 Nov failed: Claude's login for the cron had expired. Claude was logged in again for claude-ops on
   3 Dec; check that the 6 Dec report is written and reaches Telegram.
10. Why freqtrade and lumibot restarted on 16 Nov 11:45 UTC, 5 minutes after the host reboot, is not logged (22 Nov
   weekly report, proposal B); Abdullah's record would settle it.
11. December research cycle: not started; it waits for Abdullah's yes. Preconditions on 3 Dec (`results/review_2026-12-03.md`
   section 7): image digest on the VPS but not yet recorded in the cycle file; data downloadable to 1 Dec; his candidate
   slots empty.

* Grid study (14 Nov, Abdullah's decision: he wants to deploy new capital, target $600 a year, and asked whether a grid bot
  can do it): plan `docs/RESEARCH_GRID_PLAN.md` fixed before testing, simulator `scripts/grid_backtest.py` with
  accounting tests in `scripts/tests/test_grid.py`. Six fixed candidates on BTC/ETH, unseen window A first, inventory
  marked to market always. Output goes to `results/research_grid.md`. Capital decision stays his; nothing deploys
  without a one month dry run.
  **Result (14 Nov): fails the bar, no grid deployment.** None of the six passes on window A. The closest is BTC R1 N=40 K2:
  +8.8% a year on A and +10.8% on B, but drawdown 29.6% (limit 25%), one quarter supplied all of A's net profit, and it
  lost 18.8% in 2022. A 25% narrower range turns it into a loss. SPY total return matched it on A (8.3% a year, 24.5%
  drawdown) and more than doubled it on B. On $3,000 it is about $260 to $320 a year. Open: `grid_backtest.py` has four
  known flaws (recentre sale fee not charged, realised profit double counted, K3 ignored with R2, same candle fills),
  measured in the report and none changes the verdict. They should be fixed before the simulator is reused, with
  Abdullah's approval.

* Research protocol (14 Nov): `docs/RESEARCH_PROTOCOL.md` fixes how any strategy change earns promotion (pre-registered
  candidates, unseen window first, bar, stress, forward test). First cycle pre-registered in
  `docs/RESEARCH_CYCLE_2026-11.md`: five single-change variants of V4 (gate hysteresis, volume 0.8x, AVAX+LINK, 2h
  timeframe, two stage exit). Research runs now; promotion waits for the 1 Dec V4 review unless V4 is losing.
  **Result (14 Nov, `results/research_2026-11.md`): none passes on window A, so no V5, no stress test, no window B.**
  V4 continues unchanged. The closest is 2h (V4c): PF 1.80 against 1.64, +104.9 against +79.4 USDT, but drawdown 2.61%
  against 2.55% on the pre-registered "account underwater" measure. On the balance measure it is better (2.62% against
  2.81%). The others miss PF ≥ 1.74: hysteresis 1.63, volume 0.8x 1.68, AVAX+LINK 1.34, two stage exit 1.60.
  Open for the December cycle (Abdullah's call): carry V4c forward with the drawdown measure and any tolerance fixed
  in advance, and decide whether EMA, volume mean and cooldown also double on 2h. V4a to V4d sit in
  `user_data/strategies` as research files only.

* Independent review (14 Nov): `results/fable_review_2026-11-14.md` checks every finding of
  `docs/INDEPENDENT_AUDIT_FINDINGS_2026-11-14.md` against source. V4: no lookahead, confirmed in the Freqtrade 2026.9
  engine; the open risks are live fills and the bot side stop. Grid: all 14 findings reproduce on the unchanged
  simulator (`scripts/tests/repro_grid_v1_findings.py` on the proposal branch); its numbers are unreliable in size, the
  no deploy verdict holds. December pre-registration: bar unchanged, five clarifications needed before the first run.
  **Waiting for Abdullah:** (a) done: pull request 1 merged on 14 Nov with his approval (`scripts/grid_backtest_v2.py` as a new file,
  tests, one dashboard caption line); (b) done: addendum appended to
  `docs/RESEARCH_CYCLE_2026-12.md` on 14 Nov with his approval (stress failure rule and four clarifications; bar unchanged). **For the VPS agent after
  approval:** rerun the six grid candidates with version 2 into `results/research_grid_v2.md`; `recursive-analysis`
  on V4 done 3 Dec: no signal indicator moves by more than 1% at startup 700 (`results/review_2026-12-03.md` section 4); the V4 baseline reproduction stays the first step of December.

* Dashboard (17 Nov): pull request 2 merged with Abdullah's approval: `dashboard/replay.py` adds a replay of V4's
  rules with a decision log and a ridge panel of distance to the entry trigger to the Freqtrade tab (read only, fixed
  rules, no model). After the auto deploy, run the container tests including `test_replay` and look at the panels with
  real Yahoo data; they were only seen with synthetic prices before merge. Report anything odd (Yahoo hourly volume for
  coins can be zero, which shows as "volume not available").
* Islamic fund study (17 Nov, Abdullah asked for it): plan `docs/RESEARCH_ISLAMIC_ETF_PLAN.md` fixed before any run.
  SPUS against SPY under the TrendFilter rule; bar: higher total return overall and in each half, drawdown within 3
  points. **Result (17 Nov, `results/research_islamic_etf.md`): FAIL on criterion 3.** Window 2020-11-02 to
  2026-11-16. Under the rule SPUS +109.5% vs SPY +98.3%, ahead in both halves, but max drawdown 23.6% vs 15.6% (8.0
  points worse, limit 3), from the 2022 bear market (peak 2021-12-27, low 2023-03-10; no bad prints in the data).
  HLAL (context only) beat SPY on all three; using it needs its own plan written before any run. Holding a Shariah
  fund for compliance is Abdullah's call regardless of this bar. Lumibot config unchanged.
  Abdullah added SPUS to the paper bot anyway on 17 Nov; see Decisions.

* Dashboard (17 Nov): pull request 3 merged with Abdullah's approval: a replay of the TrendFilter monthly checks on
  each symbol of the Alpaca tab (`replay.tf_replay_fig`). Check it with real data after the auto deploy; the 1% band
  should show around the SMA200 line.
* Diversifier study (17 Nov, Abdullah asked which other funds to test; Shariah compliance is not a requirement): plan
  `docs/RESEARCH_DIVERSIFIER_PLAN.md` fixed before any run. Candidates GLD, EFA, IWM, IEF, each as an equal third part
  beside SPY and QQQ under the unchanged rule, 2007 on. Bar: sleeve drawdown at least 2 points lower, not worse in
  either part, return per year not more than 1 point lower. **Result (17 Nov, `results/research_diversifier.md`): no
  candidate passes, none proposed.** Window 2007-01-03 to 2026-11-16. Baseline SPY+QQQ +11.41%/yr, drawdown 20.6%.
  GLD and IEF cut drawdown by 3.3 and 4.2 points and held in both parts, but gave up 1.20 and 1.86 points a year
  (limit 1.0). IWM and EFA cut it by under 2 points. Lumibot config unchanged.

* Dashboard (17 Nov): pull request 4 merged with Abdullah's approval: on the Stock Check tab, a replay of the Stock
  read (verdict per session for the last 120 sessions, each from data up to that day) and a long history replay for
  gold and silver in KWD per gram. After the auto deploy, run the container tests including `test_replay` and check
  both with real data (a Kuwaiti ticker and Gold).

* Dashboard (28 Dec): pull request 5 merged with Abdullah's approval: a watchlist at the top of the Stock Check tab
  (`dashboard/watchlist.py`) runs the Stock read on up to 12 tickers and ranks them by entry quality with the price to
  buy near. Same rules as the single check, not written to the signal log, list kept in the page address. This closes
  the "watchlist mode" nice to have. After the auto deploy, run `test_watchlist` in the container and check it with
  real Yahoo data; it was only seen with synthetic prices before merge.

## How to work with Abdullah
* He is often on an iPad: give commands he can paste, one block at a time, and say which user runs them.
  `su - claude-ops` swallows any lines pasted after it; send it alone.
* Show diffs before applying; never restart or rebuild unless the current message asks for it.
* Report numbers with their source and date. "Not available" beats an estimate.
* Be direct about what the data shows, including when it contradicts what he hopes.
