# Few perp-flow edges clear the HLP bar

No public-data strategy in the notes has strong, independent, post-2022 evidence of beating fees on Hyperliquid at small size. The best-supported ideas are not order-flow tricks: they are **(1) vol-targeted trend on BTC/ETH**, whose honest 2022+ net Sharpe sits around **0.8–1.2** and whose main benefit is smaller drawdowns ([GitHub 0x-boss](https://github.com/0x-boss/quant_crypto_strategy)), **(2) funding carry**, where Hyperliquid pays structurally more than Binance ([arXiv 2605.05089](https://arxiv.org/pdf/2605.05089)), and **(3) options implied vol used for sizing, not direction**, which beats a realized-vol model out of sample ([ScienceDirect, 2026](https://www.sciencedirect.com/science/article/abs/pii/S1544612326013814)). Directional signals from order-book imbalance, whale wallets, block trades, max pain and long/short ratios either fail after costs in every test found or have never been tested. The bar is high: HLP, which the bot already holds at 75 %, returned **+19 % in 2025 and +9.7 % in 2026 to 23 Nov** with a worst drawdown near **−6 %** (own calculation from `vaultDetails`, earlier vault report). Market-neutral carry currently nets **5–6 % p.a.** on total capital in the existing `experiments/funding_carry.py`, so it loses to HLP on return. The realistic goal for the 25 % sleeve is a positive, low-correlation return stream, not a replacement for HLP. This report proposes six setups to run side by side against two baselines, with one shared test harness. Almost all sources were read as search extracts because arxiv.org, ssrn.com, deribit.com and hyperliquid.gitbook.io were blocked. Figures marked **†** were not checked against the primary text.

## Two baselines set the bar: HLP and plain trend

Every setup must beat both baselines on the same walk-forward windows, after fees and funding, at matched volatility. B0 is the real alternative use of the money. B1 is the cheapest active strategy with decent evidence. A setup that cannot beat B1 adds complexity without adding edge.

| | **B0: HLP (status quo, 75 % of bot)** | **B1: vol-targeted trend ensemble** |
|---|---|---|
| Rule | Hold HLP. 4-day lock after each deposit. No profit share. | BTC and ETH separately. Score = mean of sign(20/60/120/180-day return) and price > SMA(50/100/200), long/flat. Size to 25 % annual vol using 30-day realized vol. Cap 1.5×. Daily rebalance at 00:00 UTC, 5–10 % no-trade band. |
| Data | `vaultDetails` history (already in `experiments/hlp_benchmark.py`) | HL daily candles plus HL `fundingHistory`. Binance USD-M klines and funding as a 2019+ proxy. |
| Evidence | Strong that HLP beats user vaults as a category ([Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)). Returns are falling and lumpy: two events produced about 41 % of total gains† ([CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)). | Moderate. Practitioner daily version 2022–2026: Sharpe 0.78, CAGR 19.1 %, max DD −31 % ([GitHub 0x-boss](https://github.com/0x-boss/quant_crypto_strategy)). Academic post-2020 TSMOM results are mixed to negative ([Grobys et al. 2025](https://link.springer.com/article/10.1007/s11408-025-00474-9)). |
| Expected | High single digits to mid-teens, small drawdown, crash-event upside | Sharpe 0.7–1.2, max DD 20–30 %. Treat anything above 1.5 post-2022 as overfit. |
| Hidden cost | Platform and governance risk shared with every HL strategy | Longs pay the HL interest floor, about **10.95 % APR** on notional when the premium is zero ([HL Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)). Spot-data backtests overstate perp trend unless funding is subtracted. |

Each setup gets three comparisons: standalone against B0 and B1 at matched vol, and as the 25 % sleeve, i.e. **75 % HLP + 25 % setup** against 75 % HLP + 25 % B1 and against 100 % HLP. The sleeve test matters most, because HLP earns in crashes (liquidation backstop) and a sleeve that loses in the same crashes is worth less than its Sharpe suggests.

## Six setups worth building, ranked by evidence

Evidence ratings: **A** = peer-reviewed plus independent post-2022 replication; **B** = one solid academic source or several consistent independent ones; **C** = mechanism plus preprint or practitioner support, magnitude after fees unknown; **D** = anecdote or untested. No setup reaches A. All entry, exit and sizing parameters below are proposals from the research notes, not sourced optima. Pre-register them and do not tune.

### S1. Cross-venue funding spread (HL short perp, Binance long perp) — Evidence B−

Hyperliquid's funding formula adds a fixed interest floor of 0.01 % per 8 h, paid hourly and capped at 4 %/h ([HL Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)). A 2026 paper finds HL basis trades consistently out-earn Binance on BTC, ETH, DOGE and LINK, mainly because HL funding is higher ([arXiv 2605.05089](https://arxiv.org/pdf/2605.05089)†). Vendor data puts the HL-minus-Binance spread at **5.98–11.4 % average fixed APR** on BTC/ETH, and about 9.94 % for BTC over one two-month window† ([Boros](https://medium.com/boros-fi/cross-exchange-funding-rate-arbitrage-a-fixed-yield-strategy-through-boros-c9e828b61215)). Carry overall has decayed: one survey puts basis-trade Sharpe negative in 2025† ([arXiv 2510.14435](https://arxiv.org/html/2510.14435v4)). The spread is the part that survives that decay, which is why it ranks first.

| Field | Rule |
|---|---|
| Signal | Hourly: spread = sum of HL hourly funding over each Binance 8 h window minus the Binance 8 h rate, annualized |
| Entry / exit | Enter when the trailing 3-day mean spread > X % APR (pre-register X ∈ {5, 10, 15}). Exit when the spread < 0 for 24 h. |
| Sizing | Equal notional both legs, 1× each, margin split 50/50 across venues. Rebalance when legs drift > 10 %. |
| Universe | BTC, ETH, then HYPE/SOL if Binance lists them |
| Data and history | HL `fundingHistory` (from 2023, already used). Binance funding API (free, 2019+). The Binance leg is simulated in paper mode. |
| Costs | HL 4.5 bp + Binance ~5 bp† taker per side. Model the worst historical hourly HL funding print per coin as a stress case. |
| Honest expectation | 5–10 % APR on hedged notional, roughly **3–5 % on total equity** after splitting margin over two venues. Below HLP on return; near-zero correlation. |
| Main risks | Binance funding intervals and caps not verified for Dec 2026†. ADL on HL can close the hedge leg ([arXiv 2602.15182](https://arxiv.org/pdf/2602.15182)). |

### S2. Carry rotation with a crowding exit — Evidence B−

This extends the existing spot-long/perp-short carry. Instead of fixed HYPE/BTC/ETH, it holds the top coins by trailing funding that have an HL spot pair, and it exits when crowding signals crash risk. The BIS finds crypto carry averages over 10 % p.a., spikes to about 60 % and helps predict crashes ([BIS WP 1087](https://www.bis.org/publ/work1087.htm)†, coefficients unread). Ethena's yield fell from over 50 % to 4.4 % within six months of 2024 ([CoinDesk](https://hotfix.coindesk.com/markets/2024/09/10/ethenas-yield-machine-sees-1b-outflows-as-crypto-market-cools-but-theres-good-news)), which shows how fast the premium compresses.

| Field | Rule |
|---|---|
| Signal | Weekly: rank coins with an HL spot pair by 7-day average funding |
| Entry / exit | Hold the top k = 3. Exit a coin when its 7-day funding turns negative (existing "positive-only" rule) **or** when its 24 h OI change > +15 % while funding is in its top 5 % (crowding exit). |
| Sizing | Equal risk per coin, 50 % spot / 50 % perp margin, 30 % rebalance band (as in the existing code) |
| Data and history | HL funding (2023+). OI from the S3 `asset_ctxs` archive (requester-pays, gaps possible) ([HL Docs: Historical data](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data)) or Allium (only from 14 Jan 2026) ([Allium](https://docs.allium.so/api/developer/hyperliquid/asset-contexts.md)). |
| Costs | Spot 7 bp + perp 4.5 bp taker per side. Weekly rotation is the main cost driver. |
| Honest expectation | A few points above the current 5–6 % if alt funding spikes are captured. Still unlikely to beat HLP alone. |
| Main risks | 4 %/h funding cap means one squeeze hour can cost 4 % of notional. Spot-pair availability changes over time and must be point-in-time. |

### S3. Trend with options-implied vol sizing — Evidence B (sizing), D (direction)

This is B1 with one change: size with Deribit DVOL instead of realized vol, and cut exposure in stress regimes. A 2026 journal study using hourly Deribit chains from 2020 to mid-2026 finds ATM implied vol beats a HAR realized-vol model out of sample at 1 h to 1 day, while no options signal robustly predicts direction ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1544612326013814)†). An independent walk-forward project finds IV removes about 9 % of HAR's squared error and that direction is a coin flip ([GitHub vol-surface-spot](https://github.com/achillekrtf/vol-surface-spot)). Vol targeting itself reduces drawdowns and improves skew in crypto ([Bloomberg](https://assets.bbhub.io/professional/sites/10/Crypto-Insights-The-Impact-of-Volatility-Targeting.pdf)†, pre-2022 sample).

| Field | Rule |
|---|---|
| Signal | B1 trend score, unchanged |
| Sizing | Notional = 25 % / DVOL_t. Regime cut: halve exposure when VRP z-score < −1, where VRP = DVOL − 30-day Garman-Klass realized vol (not close-to-close: one audit found about 95 % of the apparent BTC IV−RV gap was a close-to-close artifact† ([GitHub vrp_audit](https://github.com/allprojam/vrp_audit))). |
| Data and history | Deribit `get_volatility_index_data`, free, hourly, BTC from about 2021-03-24† ([Deribit docs](https://docs.deribit.com/api-reference/market-data/public-get_volatility_index_data)). ETH evidence is thin; ETH DVOL start date not found. |
| Costs | Same as B1, slightly higher turnover from faster sizing |
| Honest expectation | Same Sharpe range as B1, a few points less drawdown. Success = beats B1 at matched vol. |
| Main risks | Small gain that does not survive deflation. deribit.com must be allowed in the sandbox before the pipeline runs here. |

### S4. Cross-sectional funding sort — Evidence C

The PERP3 study finds the basis is the strongest predictor of cross-sectional perp returns, significant at daily frequency, weaker weekly and not significant monthly ([ScienceDirect, PERP3](https://www.sciencedirect.com/science/article/pii/S1059056026010816)†). Its data is 2017–2021 CEX, and the daily horizon means high turnover. Cross-sectional *price* momentum fares worse: a net-of-costs replication on Binance perps 2020–2026 finds the weekly spread roughly equals costs ([SSRN 7404139](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7404139)†). So S4 uses funding, not past returns, as the sort key.

| Field | Rule |
|---|---|
| Signal | Daily: rank the top 25 HL perps by trailing 30-day volume (point-in-time, including later-delisted coins) on 7-day average funding |
| Entry / exit | Long bottom quintile, short top quintile. Rebalance daily vs weekly with a rank buffer (two pre-registered variants). |
| Sizing | Inverse-vol weights, beta-neutral to BTC, 1× gross per side |
| Data and history | HL funding and candles from 2023. Binance perps 2020+ as a longer proxy. |
| Costs | 9 bp per full turn at taker; daily rebalance needs a gross edge of roughly 20–30 % p.a. just to break even. Report funding P&L and price P&L separately. |
| Honest expectation | Likely near zero after costs at taker. Worth testing because it is market-neutral and cheap to build once S2's data exists. |
| Main risks | Thin alt books, unknown HL slippage (no source measured it) |

### S5. Liquidation-cascade fade — Evidence D

Research on the 10 Oct 2025 cascade uses HL fill data in depth but tests no trading rule. The cascade was subcritical, meaning it did not self-propagate without bound ([arXiv 2608.03616](https://arxiv.org/pdf/2608.03616)†). Early-warning signals differ by event ([arXiv 2607.27070](https://arxiv.org/pdf/2607.27070)†). The only rebound evidence is one event: BTC bottomed near $102K and closed the event around $116K ([Faro](https://faro.io/blog/liquidation-cascades-on-hyperliquid)). HLP itself profits from exactly these events, so S5 partly duplicates exposure the bot already has.

| Field | Rule |
|---|---|
| Signal | Hourly liquidated notional (fills against the HLP liquidator) > 99th percentile of trailing 90 days AND 1 h return < −4 % (BTC) or −8 % (alts). Mirror rule for squeezes. |
| Confirmation | Only when funding has fallen to or below the floor (longs flushed) |
| Entry / exit | Long at next hour open; exit at +24 h or on a −1.5× ATR stop |
| Sizing | Fixed 0.5 % equity risk per event |
| Data and history | HL fills with liquidator counterparty: Tardis from 2024-10-29 ([Tardis](https://docs.tardis.dev/historical-data-details/hyperliquid)) or self-recorded. Fallback proxy: hourly OI drop plus price drop from S3 `asset_ctxs` (untested idea). |
| Honest expectation | Tens of events; confidence intervals too wide for a verdict within a year. Run as an event study (forward returns at 1/4/24/72 h) before any P&L simulation. |

### S6. 15-minute flow-reversal fade — Evidence C−

Order flow at retail latency is mostly dead after fees. Order-book imbalance edges on BTC are about **0.04–0.3 bp** against 1.7–5 bp fees ([GitHub hpc-lob-imbalance](https://github.com/gianleonardosalvemini-tech/hpc-lob-imbalance)), and OFI decays beyond about 30 seconds ([CUNI thesis](https://dspace.cuni.cz/handle/20.500.11956/213492)†). The one directional hypothesis at a feasible horizon is the opposite of "follow the flow": a 2026 preprint finds that 15-minute moves driven by extreme taker imbalance tend to reverse, with a dose-response across imbalance quintiles ([arXiv 2608.21888](https://arxiv.org/pdf/2608.21888)†). Whether the reversal exceeds HL's 9 bp taker round trip is unknown.

| Field | Rule |
|---|---|
| Signal | 15-min bar: IR = (taker buy − taker sell) / volume. Trigger when IR is in the top or bottom decile of 30 days AND the bar return in the same direction > 1.5× ATR(15m). |
| Entry / exit | Enter opposite at next bar open; hold 1–4 bars (pre-register 2) |
| Sizing | Fixed fraction, max one position per coin |
| Data and history | Gross screen first on Binance klines (taker-buy volume, free, 2019+). Then HL trades with aggressor side, self-recorded via WebSocket or Tardis (2024-10-29+). |
| Kill gate | Drop it if the mean gross reversal on out-of-sample months is < 12 bp per trade |
| Honest expectation | Most likely fails the gross gate. Cheap to check, so it runs early as a screen. |

### Forward-log only or do not build

| Idea | Verdict | Why |
|---|---|---|
| OBI/OFI taker scalping | Negative control only | Every practitioner test fails after costs, even with hindsight ([GitHub market_microstructure_project](https://github.com/berkant1863-netizen/market_microstructure_project)) |
| OFI as maker-entry timer or veto on S1–S4 | Overlay later | May save 1–3 bp per trade; no standalone edge |
| VPIN | Risk filter only | Predicts BTC jump size, not direction ([RIBAF 2026](https://www.sciencedirect.com/science/article/pii/S0275531925004192)) |
| Whale / leaderboard copying | Do not build | Top-100 copy lost 13.6 % over 14 months† ([QuantumFlow](https://quantumflow.tech/learn/hyperliquid-whale-tracking/)); no point-in-time leaderboard history; same survivorship problem as vault ranking |
| Funding z-score contrarian (single asset) | Shadow signal | Practitioner tests conflict; 93 trades, 53.8 % win rate, judged not viable† ([tradingstrategies.work](https://tradingstrategies.work/blog/funding-rate-signal-btc-backtest)) |
| 25Δ risk-reversal tilt | Shadow signal | One unread dissertation finds daily predictability† ([SMU](https://ink.library.smu.edu.sg/cgi/viewcontent.cgi?article=1885&context=etd_coll)); sign unsettled; R² ~0.6 % in a replication ([GitHub deribit-rr](https://github.com/JERONIMODIFRANCO/deribit-rr/tree/main)) |
| Block trades, put/call, max pain, GEX | Do not build | No return test found; dealer positioning is not public; block prints are often hedges ([CoinDesk](https://www.coindesk.com/markets/2025/11/13/how-are-bitcoin-and-xrp-traders-positioning-themselves-in-a-choppy-market-environment)) |
| Hour-of-day / weekend seasonality | Do not build | Not robust after 2015 ([Finance Research Letters 2024](https://ideas.repec.org/a/eee/finlet/v64y2024ics1544612324004598.html)) |

## One harness, one rulebook: shared testing standards

The previous vault work found no ranking signal once tested honestly. The same discipline applies here, and the standards below are fixed before any run. Deflated Sharpe corrects for the number of trials and for fat tails, so every run must be logged ([Bailey & López de Prado](https://papers.ssrn.com/abstract=2460551)). With about 200 trials, the best Sharpe on pure noise already exceeds 1 ([Quinfer](https://quinfer.github.io/financial-data-science/chapters/10_backtesting_production_ml.html)).

| Area | Standard |
|---|---|
| Fees | HL perps 4.5 bp taker / 1.5 bp maker; HL spot 7 / 4 bp† ([Dwellir](https://www.dwellir.com/blog/hyperliquid-fees-explained)). Assume tier 0, no staking discount. Maker fills only when price trades through the quote. |
| Slippage | Half-spread plus impact measured from recorded `l2Book`; no source gives HL figures, so measure, then stress |
| Funding | Hourly, from `fundingHistory`, on oracle-price notional, paid and received. Longs pay the 10.95 % APR floor by default. |
| Latency | Daily setups: 1-bar execution lag. Intraday: 0.5–2 s. Block-trade or delayed data at publication time, not trade time. |
| Universe | Point-in-time by trailing volume, including delisted coins. No HIP-3 equity perps unless added on purpose. |
| History | HL-native from 2023 (cascade/flow data from Oct 2024). Binance proxy 2019/2020+ for longer trend and sort tests, checked against the HL overlap. |
| Walk-forward | Rolling 2-year train / 6-month test, stepped every 6 months. Report only the concatenated out-of-sample curve. Fixed rules with no fitting get a 2022+ holdout. |
| Pass gates | DSR ≥ 0.95 using the total trial count; positive in ≥ 2/3 of folds; net Sharpe > 0 at 2× costs; beats B1 at matched vol **or** has correlation < 0.3 to HLP and B1 with positive net return; improves 75 % HLP + 25 % sleeve vs 100 % HLP on worst 90-day window. |
| Paper phase | At least 3 months, ideally 6, before any real capital. Treat as a sanity check, not proof. |
| Kill criteria (live paper) | Drawdown > 1.5× worst out-of-sample drawdown; 3-month net return below the 5th percentile of the backtest's bootstrapped 3-month distribution; realized costs > 2× modeled; for carry setups, 7-day funding negative (exit, not kill). |

## Build order: data logger first, cheapest gross tests next

Point-in-time data on Hyperliquid is the scarcest input. The S3 archive lags and its documented `l2Book` coverage ends in April 2025† ([community docs](https://hyperliquid-co.gitbook.io/community-docs/guide/builder-guide/historical-data)), `candleSnapshot` may return only the latest 5,000 bars ([Chainstack](https://docs.chainstack.com/reference/hyperliquid-info-candle-snapshot.md)), and historical leaderboards do not exist. Logging must start before anything else, because every week not recorded is lost.

| Step | Work | Unlocks | Effort |
|---|---|---|---|
| 0 | Hourly logger: HL `metaAndAssetCtxs` (funding, OI, premium, mark/oracle), Deribit DVOL, Binance funding. WebSocket `trades` + `l2Book` for BTC, ETH, HYPE, SOL and 3–5 alts. | S2–S6 data, slippage estimates | Small |
| 1 | Shared harness: fees, hourly funding, lag, trial log, DSR, fold report, sleeve comparison vs B0. Add B1. | All comparisons | Medium |
| 2 | S1 cross-venue spread and S2 carry rotation (extend `funding_carry.py`) | Best-evidence market-neutral sleeve | Small |
| 3 | S3 DVOL sizing as a B1 variant | Tests the only well-supported options use | Small |
| 4 | S6 gross reversal screen on Binance klines | Fast yes/no on order flow | Small |
| 5 | S4 funding sort, reusing S2 data | Market-neutral factor test | Medium |
| 6 | S5 cascade event study once Tardis or 2–3 months of own fills exist | Event-driven sleeve | Medium |
| 7 | Paper-trade the survivors side by side against B0 and B1 | Live evidence | Ongoing |

## Conclusion

The research changes the question from "which signal predicts price" to "which return stream is worth holding next to HLP". HLP already harvests the two most reliable sources of perp profit on Hyperliquid, market making and liquidation flow, so S5 and any flow-based idea compete with something the bot owns. The genuinely complementary candidates are funding spreads (S1, S2), which pay steadily but less than HLP, and trend (B1, S3), which brings beta and a different crash profile. A realistic outcome is a sleeve of trend plus cross-venue carry that adds a few points of return without deepening the worst window. A setup that beats B1 on Sharpe alone would be a surprise and should be read as a likely overfit.

The second insight is that evidence quality, not strategy count, is the binding constraint. With about three years of HL-native history, tens of cascade events and many sources unread at full text, even a well-run harness will produce wide confidence intervals. That argues for few pre-registered variants, early logging, and treating the paper phase as a kill test rather than a confirmation. Before any number in this report is used to size real money, the †-marked figures (Boros spread, BIS and PERP3 coefficients, fee tiers, DVOL start date) need a check against the primary source once the blocked hosts are reachable.
