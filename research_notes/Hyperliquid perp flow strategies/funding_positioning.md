# Funding, open-interest and positioning strategies for crypto perps, applied to Hyperliquid

Research date: 2026-12-14. Network note: direct page fetches to hyperliquid.gitbook.io, arxiv.org, coinmarketman.com and bryanvine.github.io were blocked in this session. The findings below rest on search-result extracts of those pages, not full reads, so exact numbers should be re-checked against the primary PDF or doc before going into a final report.

Repo context: `experiments/funding_carry.py` already backtests HYPE/BTC/ETH spot-long and perp-short on Hyperliquid, with daily steps, 0.07% spot taker plus 0.045% perp taker fees, a 30% rebalance band and a "positive-only" variant (exit when trailing 7-day funding is negative). The existing report puts the net result at about 5–6% p.a. on total capital. The sections below focus on what goes beyond that.

## 1. Funding-rate contrarian signals (extreme funding z-scores, funding plus rising OI as "crowding")

### Takeaway
The academic evidence for funding as a short-horizon directional predictor of BTC/ETH is weak. The stronger academic result is about the basis/carry level: it predicts cross-sectional futures returns (at a daily horizon) and crash risk, not next-day direction. Practitioner backtests of "fade extreme funding" on BTC conflict with each other, are mostly in-sample and often ignore costs. Treat this as an unproven hypothesis to test, not a known edge.

### Cited Findings
- BIS "Crypto carry" (Schmeling, Schrimpf, Todorov; WP 1087, April 2023, revised October 2025): the futures-spot carry averages more than 10% p.a., reaches up to about 60% p.a. and varies strongly over time. The paper explains it with a volatile convenience yield driven by trend-chasing smaller investors and scarce arbitrage capital. The authors say the data lets them study "the predictive power of crypto carry for future crashes in crypto prices." — [BIS WP 1087](https://www.bis.org/publ/work1087.htm); [BIS PDF](https://www.bis.org/publ/work1087.pdf)
- Press coverage of that paper says high carry "can partly predict market crashes." I could not see the regression magnitudes. — [Cointelegraph](https://cointelegraph.com/news/smaller-investors-can-have-outsized-impact-on-crypto-investment-markets-bis-study)
- BIS: traditional carry drivers such as interest-rate differentials explain very little of crypto carry, and there is some evidence that crypto exchanges are segmented from traditional finance. — [BIS WP 1087](https://www.bis.org/publications/working-paper-1087-crypto-carry)
- PERP3 (journal paper, ScienceDirect; data 2017–2021): a funding-anchored asset-pricing model for perps. The basis is the strongest signal predicting cross-sectional differences in perp returns. Daily factor returns are statistically much stronger than weekly ones, and monthly factor returns are not significant. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1059056026010816); [ResearchGate](https://www.researchgate.net/publication/417014555_PERP3_Funding-anchored_asset_pricing_for_cryptocurrency_perpetual_futures)
- "Fundamentals of Perpetual Futures" (He, Manela et al., arXiv 2212.06888): funding roughly equals the average futures-spot spread over the previous interval. In their random-maturity arbitrage test, price convergence dominates returns, and funding payments play a smaller role that seems to shrink over time. For BTC, about 15% of the return comes from funding against a 52.55% total. — [arXiv 2212.06888](https://arxiv.org/pdf/2212.06888)
- An AIJMR (2026) paper studies whether historically extreme BTC perp funding carries information about later spot returns (single asset, intraday). Its results were not visible in the extract, and the journal quality is low. — [AIJMR](https://www.aijmr.com/papers/2026/4/1493.pdf)
- Practitioner BTC test with a 30-day funding z-score: buy when z < −1.5 and exit on reversion. Over 7 years it made 93 trades with a 53.8% win rate, the author judged it "not viable," and costs were not modelled. — [search extract of tradingstrategies.work / GitHub summary](https://tradingstrategies.work/blog/funding-rate-signal-btc-backtest)
- Jarvis Labs: going long BTC when funding turns negative. A 48 h hold looked poor and risky. An 8 h hold showed Sharpe 0.84, 14% time in market and 227.67% total return. These are the authors' own in-sample backtests. — [Medium / Jarvis Labs](https://medium.com/crypto-alpha-drip/the-signal-in-bitcoins-funding-rate-e19abee4842e); [Typefully thread](https://typefully.com/jlabsdigital/dissecting-funding-rate-model-BGOoArs)
- TradingView "Funding Rate Strategy" script (BTCUSDT 2022–2023): 142 trades, 55.6% win rate, 14.8% max drawdown, +22.3% net. This is a vendor or public script with a short window. — [TradingView](https://www.tradingview.com/script/u4emyPXd/)
- Practitioner thresholds for "extreme" funding are not consistent: >0.05%, >0.08% or >0.1% per 8 h depending on the source. The common heuristic is that funding up while OI is rising means a crowded position is growing. Sources warn that funding stays high through trends. — [Yellow](https://yellow.com/learn/how-to-read-funding-rates-crypto-reversals); [themarketsunplugged](https://www.themarketsunplugged.com/what-is-the-crypto-funding-rate/); [regimerisk](https://regimerisk.com/blog/bitcoin-funding-rate-signal-regime-detection)
- No credible out-of-sample altcoin result was found for "short high-funding alts / long negative-funding alts" as a directional strategy. — search result summary, see [algorathem/funding_rate_signal](https://github.com/algorathem/funding_rate_signal)

### Inferences
- On Hyperliquid, funding sits on the 0.00125%/h interest floor most of the time (see section 2). The informative events are therefore departures from that floor: premium-driven positive spikes and negative prints. A z-score on raw hourly funding will be dominated by those departures. The signal is better defined as an "off-floor" premium: `prem_t = funding_t − 0.0000125`.
- Candidate rule definitions for a backtest (all untested; these are my proposals):
  - **F1 Contrarian z-score (single asset, BTC/ETH/HYPE):** compute 24 h summed funding `F24`, then `z = (F24 − mean_30d) / std_30d`. Enter short perp when z > +2.5 and 24 h OI change > +5%. Enter long when z < −2.0 and OI is rising (shorts crowding). Exit after a fixed 8/24/72 h, or when z crosses 0. Include 2 × 0.045% taker plus slippage. The test is whether forward 8/24/72 h returns differ by z-bucket (decile event study) before any P&L simulation.
  - **F2 Cross-sectional funding sort (Hyperliquid universe, top ~30 by OI):** each day, rank by 7-day average funding. Long the bottom quintile and short the top quintile, equal-weighted, with daily rebalance. This is the "carry" factor from PERP3 and BIS applied to Hyperliquid. Keep in mind that the shorts collect funding and the longs often receive it (negative funding), so the funding P&L and the price P&L must be decomposed separately.
  - **F3 Crowding filter on the existing carry:** stay in the carry only while funding is elevated AND OI growth is not explosive. Exit when OI 24 h > +15% and funding is in its top 5% (crash-risk proxy, per BIS).
- PERP3 says the signal is significant daily but not monthly. That implies turnover and fees matter a lot. At 0.045% taker per side, a daily-rebalanced long/short pays about 0.09% per full turn, so the edge must exceed roughly 20–30% p.a. of turnover cost to survive.

### Gaps
- No full text was read for BIS WP 1087's crash-prediction regressions (coefficients, horizon) or PERP3's factor premia magnitudes. The PDFs were not fetchable here.
- No peer-reviewed study on funding-based directional signals using Hyperliquid data was found.
- No credible altcoin out-of-sample evidence was found for the funding contrarian strategy.

## 2. Funding carry (spot long + perp short) and cross-exchange funding arbitrage

### Takeaway
Carry is a real risk premium, but it has decayed sharply since 2024 on CEXs, to roughly T-bill-like levels in 2025, according to one academic survey and one independent replication. Hyperliquid structurally pays more than Binance because of its interest floor and a higher-funding environment. The most concrete new edge for this repo is the HL-vs-Binance funding spread, reported at about 6–11% fixed APR via Boros. For small capital the main issues are fees, rebalancing and the fact that it needs a CEX account (or Boros) as the second leg.

### Cited Findings
- **Hyperliquid funding formula:** `Funding = P + clamp(r − P, −0.0005, 0.0005)`, where P is the average premium index sampled every 5 s and averaged over the hour. Premium uses impact bid/ask prices relative to the oracle price. Impact notional is 20,000 USDC for BTC/ETH and 6,000 USDC for other assets. Interest r = 0.01% per 8 h, paid hourly at 1/8 of the 8 h rate. Funding is capped at 4%/h, which is much looser than CEX caps. Notional is computed with the spot oracle price, not the mark price. HIP-3 perps use a more responsive premium (midpoint of impact prices). — [Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding); [QuickNode](https://www.quicknode.com/blog/hyperliquid-funding-rates); [Community docs](https://hyperliquid-co.gitbook.io/community-docs/architecture/hypercore/dex/clearinghouse/funding)
- QuickNode's numeric reading: funding stays at 0.00125%/h when the premium is between −0.04% and +0.06%, and only turns negative when the premium is below −0.05%. QuickNode quotes about 11.6% APR for the floor. — [QuickNode](https://www.quicknode.com/blog/hyperliquid-funding-rates). Conflict: simple annualisation is 0.0000125 × 8760 = 10.95%, which matches the repo report's number. 11.6% only results with compounding. Use 10.95% simple.
- Binance's interest component is also 0.01% per 8 h (0.03%/day). — [arXiv 2605.05089](https://arxiv.org/pdf/2605.05089). Note that Binance funding is paid every 8 h, and its clamp/cap regime is tighter than HL's 4%/h (exact Binance caps not verified here).
- "Dynamic Collateral Control for Permissionless Spot Perpetual Basis Trading" (arXiv 2605.05089, 2026) backtests BTC, ETH, DOGE and LINK on both venues. Hyperliquid consistently delivers higher total returns than Binance, and the gap is driven mainly by the stronger funding environment rather than by cost differences. — [arXiv 2605.05089](https://arxiv.org/pdf/2605.05089)
- arXiv 2510.14435 ("Cryptocurrency as an Investable Asset Class: Coming of Age"): basis/carry Sharpe was 6.45 over 2020–2025, 4.06 from 2024 onward, and negative in 2025. Most profit came from funding. — [arXiv 2510.14435](https://arxiv.org/html/2510.14435v4) (search extract only)
- Independent replication on Binance perps, 2023–2026: the headline Sharpe is inflated by funding's low volatility, net return has fallen to roughly zero above T-bills, and liquidation/de-peg tail risk is not captured. — [bryanvine alpha-research paper 2](https://bryanvine.github.io/alpha-research/paper2.html) (search extract; blog, not peer reviewed)
- BIS: cash-and-carry is "risky due to spikes in margins and liquidations amid drawdowns." — [BIS WP 1087](https://www.bis.org/publ/work1087.htm)
- **Ethena as the capacity/regime gauge:** USDe yield fell from over 50% (March 2024) to 4.4% (September 2024). Funding was negative for sustained periods in April–May (2025, per Bankless). The reserve fund absorbs negative funding, and the buffer was about 1.7% of liabilities in mid-2024. — [CoinDesk](https://hotfix.coindesk.com/markets/2024/09/10/ethenas-yield-machine-sees-1b-outflows-as-crypto-market-cools-but-theres-good-news); [Bankless](https://www.bankless.com/de/read/synthetic-dollar-slump); [Ethena docs: funding risk](https://docs.ethena.fi/solution-overview/risks/funding-risk)
- **Cross-exchange (HL vs Binance) spread:** via Boros (Pendle), fixed-APR cross-venue arbitrage yielded an average 5.98–11.4% across BTC/ETH between HL and Binance. Over a two-month window, the BTC HL-minus-Binance spread averaged about 9.94% implied APR, with peaks above 23%. This is a vendor source. — [Boros Medium](https://medium.com/boros-fi/cross-exchange-funding-rate-arbitrage-a-fixed-yield-strategy-through-boros-c9e828b61215); [Blockbooster on Boros](https://paragraph.com/@0xblockbooster/cross-exchange-funding-rate-swaps-on-boros)
- Marketing claims: HL funding runs "2–3×" CEX ([Button](https://button.xyz/blog/hyperliquid-funding-rates)), and HL/Binance pairs reach "28% net APY target" ([decentralised.news, March 2026](https://decentralised.news/the-funding-rate-arbitrage-playbook-6-exchanges-where-basis-trading-still-prints-15-apy-in-2026)). Both are projections, not realised results.
- Cross-venue market structure: one paper covers 26 exchanges and 812 symbols ("Two-Tiered Structure of Cryptocurrency Funding Rate Markets"), focused on integration and arbitrage. — [ResearchGate](https://www.researchgate.net/publication/399936354_The_Two-Tiered_Structure_of_Cryptocurrency_Funding_Rate_Markets)
- Since January 2026, BTC funding on HL is almost twice as volatile as on Binance (already in the repo report). — [Coin Metrics SOTN #368](https://coinmetrics.substack.com/p/state-of-the-network-issue-368)
- A GitHub cross-exchange funding signal (Binance/Bybit/OKX, BTC/ETH) enters long spot / short perp when the funding z-score is > 2 or annualised funding is > 20%, and skips negative regimes. The author warns that the always-on Sharpe is inflated by hedged variance. — [algorathem/funding_rate_signal](https://github.com/algorathem/funding_rate_signal)

### Inferences
- What the existing experiment lacks, and the additions it could get:
  - **C1 Cross-venue perp-perp spread (HL short / Binance long when HL funding > Binance by a threshold):** no spot leg is needed, so it avoids the 0.07% HL spot taker fee. It does need a Binance or Bybit account and historical Binance funding (free via public API). Backtest rule: hourly, compute `spread = HL_funding_1h × 8 − Binance_funding_8h_current` (sum HL hourly over each Binance 8 h window). Enter when trailing 3-day average spread > X% APR (sweep 5/10/15%). Exit when it is < 0 for 24 h. Costs are HL 0.045% plus Binance roughly 0.05% taker per side. Paper-trading only, so the second venue can be simulated.
  - **C2 Universe-wide carry rotation on HL:** instead of fixed HYPE/BTC/ETH, hold the short perp in the top-k coins by trailing 7-day funding that also have an HL spot pair, and rebalance weekly. This captures alt funding spikes that BTC (often at the floor) misses. Check spot-pair availability per coin and time.
  - **C3 Perp-only "floor carry":** because HL has a 10.95% floor paid by longs whenever the premium is within the band, a short perp hedged by any long exposure elsewhere earns the floor. The repo's experiment already embodies this. Compare its realised yield with the floor as a sanity check: realised minus 10.95% equals the premium contribution.
  - **C4 Boros fixed-rate lock:** treat as a benchmark only (on-chain product, small-capital friction).
- Risk notes for rules: 4%/h cap means a single hour can cost a short up to 4% notional in a squeeze. Simulate the worst historical hourly funding per coin. The use of spot oracle for notional means short-perp P&L and funding notional can diverge from the spot leg during dislocations.
- Given the decline evidence (2025 Sharpe negative on CEX), the expected improvement from cross-venue is mostly the HL premium over CEX funding, roughly 5–10% APR on the hedged notional per vendor sources. On small capital, two venues with each 50% margin halves the effective yield on total equity again.

### Gaps
- No verified realised 2025–2026 return series for the HL-Binance spread from an independent (non-vendor) source.
- Binance/Bybit/OKX exact caps and intervals as of December 2026 were not verified (some coins on Binance moved to 4 h or 1 h intervals; not confirmed here).
- Capacity: no source quantifies how much notional the HL premium can absorb before compressing. Ethena's yield collapse in 2024 shows capacity is finite at billions, which is irrelevant at paper/small scale.

## 3. Liquidation cascades: tradable? (fading cascades / post-cascade mean reversion)

### Takeaway
There is rich mechanistic research on the 10 October 2025 cascade, using Hyperliquid fill data, but I found no rigorous study that shows a profitable, systematic "fade the cascade" rule after fees. Anecdotal evidence (BTC about 102k low to about 116k close around that event) supports short-term rebounds, but that is one event. Treat this as an event study to build yourself from HL's public fills/liquidation data.

### Cited Findings
- SSRN (Lim): "Two-Regime Liquidity Recovery After a Perpetual Futures Liquidation Cascade: Evidence from Hyperliquid and the October 10, 2025 Event", minute-level order-book data on liquidity recovery. — [SSRN 6636998](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6636998)
- arXiv 2608.03616: using HL's fill log, the cascade was "subcritical branching". It never approached the critical branching threshold, so liquidations did not self-propagate without bound. — [arXiv 2608.03616](https://arxiv.org/pdf/2608.03616)
- arXiv 2607.27070: early-warning signals are event-heterogeneous across seven crypto-perp liquidation cascades, so there is no single reliable precursor. — [arXiv 2607.27070](https://arxiv.org/pdf/2607.27070)
- Comparative CeFi vs DeFi study on 10 October 2025: the HL-Binance price gap reversed sign during the cascade, consistent with venue-specific oracle and liquidation effects. The extract is garbled. — [ResearchGate](https://www.researchgate.net/publication/404288266_Same_Shock_Same_Assets_Different_Microstructure_A_Comparative_Analysis_of_CeFi_and_DeFi_Venue_Performance_During_the_October_10_2025_Cryptocurrency_Cascade)
- HL's backstop (HLP liquidator) absorbed about $576M of forced sales off the public book. — [cryptorenews](https://cryptorenews.com/analysis/shifting-576m-of-forced-sales-off-public-order-books-saved-hyperliquid-from-a-systemic-crash/)
- Faro: BTC bottomed near $102K and closed the event around $116K. By 13 October the liquidation split tilted toward shorts as traders re-entered. — [Faro](https://faro.io/blog/liquidation-cascades-on-hyperliquid)
- Auto-deleveraging (ADL) on HL is analysed in "Autodeleveraging as Online Learning". ADL can close profitable positions, including the hedge leg of a carry trade. — [arXiv 2602.15182](https://arxiv.org/pdf/2602.15182)
- Binance per-event liquidation snapshot data is no longer served, which limits CEX-side intraday liquidation research. — (from search-result summary of the comparative study; unverified)

### Inferences
- HL's advantage: liquidations are visible in public fills (HLP liquidator address as counterparty), and every open position's liquidation price is visible via `clearinghouseState` per address. That allows an own "liquidation map" without CoinGlass.
- Candidate rules:
  - **L1 Fade cascade:** trigger when hourly liquidated notional (HL fills against the liquidator) > 99th percentile of trailing 90 days AND 1 h return < −4% (BTC) / −8% (alts). Enter long at the next hour open, exit at +24 h or on a −1.5 × ATR stop. Mirror rule for short squeezes. Event-study forward returns at 1/4/24/72 h first.
  - **L2 Funding-reset confirmation:** only take L1 when funding has dropped to or below the floor (longs flushed), combining sections 1 and 3.
- Sample size is the core problem. Large cascades happen a few times a year, so any backtest will have a small number of events (tens), and confidence intervals will be wide.

### Gaps
- No quantitative study found of average post-cascade returns across many events (HL or CEX).
- CoinGlass heatmap "estimated liquidation levels" are model outputs. No evidence was found that they predict price paths ("magnet" effect is a practitioner claim only).

## 4. Long/short ratio, top-trader positioning, Hyperliquid on-chain positioning (Hypurrscan, HyperDash, leaderboard)

### Takeaway
Evidence is very weak. No peer-reviewed or out-of-sample test of Binance long/short or top-trader ratios as a signal was found. Whale-following on HL rests on one small simulation (143 trades, mostly one whale) and vendor claims. Leaderboards suffer from survivorship bias. This links to the repo's prior finding that ranking vault leaders has no signal.

### Cited Findings
- Binance long/short definitions: the top-trader position ratio is distinct from the accounts ratio, which mostly reflects retail. Ratios describe Binance cohorts, not the whole market. — [CoinStats](https://coinstats.app/derivatives/long-short-ratio/); [Blockchain.News daily, 14 December 2026](https://blockchain.news/news/20261214-price-prediction-wif-012-holds-as-binance-futures-shows)
- No published backtest of top-trader positioning as a contrarian signal was found (search conclusion). — [search across arXiv / practitioner sources, e.g. arXiv 2201.12893 finds short-horizon BTC predictors weak](https://arxiv.org/pdf/2201.12893)
- HL whale copy simulation: thresholds < $5M lost money and ≥ $5M made money, but n = 143 trades concentrated in one whale. Naive "copy every whale" or "copy large trades" lost money. — [Medium (gwrx2005)](https://medium.com/@gwrx2005/combining-simulation-and-machine-learning-analysis-of-whale-trading-on-hyperliquid-93f10d96941b)
- HyperDash: a proprietary 0–100 "Copy Score" (consistency, drawdown, frequency, PnL) and a tracked cohort of about 600 most profitable wallets. Self-published, no audited results. — [HyperDash](https://hyperdash.com/learn/best-crypto-whale-tracking-apps); [HyperDash top traders](https://hyperdash.com/learn/hyperliquid-top-traders-ai-recipes)
- Leaderboards hide blown-up accounts (survivorship). A high win rate can coexist with copier losses. — [Dropstab](https://news.dropstab.com/research/hyperliquid-smart-money); [cipher-intelligence](https://cipher-intelligence.io/blog/hyperliquid-whale-tracker/)

### Inferences
- A testable, data-cheap HL-native signal: **P1 aggregate "smart minus dumb" net position.** Take the HL leaderboard top-N by 90-day PnL as of date t (must be point-in-time to avoid look-ahead) and compute their net BTC exposure versus that of all other addresses (via `clearinghouseState` snapshots). Signal: direction of top-N net exposure change over 24 h. This is only testable going forward unless historical position snapshots exist (node data / Allium / Flipside). Historical leaderboard snapshots are not available from the public API, so any backtest from today's leaderboard has severe survivorship bias.
- Practically, P1 should be paper-traded forward only, with logged snapshots starting now.

### Gaps
- No historical, point-in-time HL leaderboard dataset was identified.
- No evidence of Hypurrscan-derived signals with a backtest.

## 5. Basis / term structure (CME basis, quarterly futures) as a signal

### Takeaway
The CME basis co-moves with momentum and sentiment (descriptive). Deep backwardation has anecdotally coincided with bottoms. The BIS paper links high carry to crash risk. No out-of-sample return-forecasting test was found for CME basis specifically. Hyperliquid has no dated futures, so this would be an external regime filter.

### Cited Findings
- CF Benchmarks (2025): each expansion in positioning coincided with a widening annualised front-month CME basis, which briefly dipped below zero when momentum reversed in March 2025. — [CF Benchmarks](https://blog.cfbenchmarks.com/revisiting-the-bitcoin-basis-how-momentum-sentiment-impact-the-structural-drivers-of-basis-activity)
- The CME basis peaked above 30% around the 2021 BITO launch and traded at deep discounts during stress. — [NYDIG](https://viewemail.nydig.com/us-investors-are-bullish)
- Velo data cited by MEXC: the basis fell to −2.35%, the deepest backwardation since FTX, "historically near major or local bottoms" (no backtest). — [MEXC news](https://www.mexc.com/news/221575)
- BIS: carry up to about 60% p.a. and predictive of crashes (see section 1). — [BIS WP 1087](https://www.bis.org/publ/work1087.pdf)
- PERP3: basis is the strongest cross-sectional predictor of perp returns (daily). — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1059056026010816)

### Inferences
- **B1 Regime filter:** reduce or exit carry plus directional longs when the annualised BTC quarterly basis (Deribit/Binance/CME) is > 20–25% (crash-risk regime per BIS), and allow contrarian longs when the basis is < 0 (backwardation). On HL itself, the 7-day average funding annualised is the in-venue proxy for basis.

### Gaps
- No public, free daily CME basis history with clean roll handling was identified. Deribit/Binance quarterlies are free via exchange APIs but not checked here.
- No out-of-sample test of basis predicting BTC direction was found.

## 6. Data availability and costs

### Takeaway
For HL-only research everything core is free: hourly funding (API), daily/hourly candles (API, limited depth), and OI history from the S3 asset_ctxs archive (requester-pays, monthly, gaps possible). CoinGlass gives cross-exchange funding/OI/liquidations from $29/month (personal use). Historical point-in-time positioning on HL is the weak spot.

### Cited Findings
- HL `fundingHistory` is already used in the repo (paginated, 500 rows per call; see `experiments/funding_carry.py`).
- HL S3 archive: `s3://hyperliquid-archive/asset_ctxs/[date].csv.lz4`, requester-pays (`--request-payer requester`), uploaded roughly monthly, "no guarantee of timely updates and data may be missing". — [HL Docs: Historical data](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data); [community guide](https://hyperliquid-co.gitbook.io/wiki/guide/builder-guide/historical-data)
- Flipside's HyperCore `ez_perp_asset_snapshots` table carries open interest from asset contexts. — [Flipside docs](https://docs.flipsidecrypto.com/blockchain-data/hypercore/core/ez-perp-asset-snapshots)
- Allium asset-contexts API with OI history only from 14 January 2026. — [Allium docs](https://docs.allium.so/api/developer/hyperliquid/asset-contexts.md)
- Polynode research/data docs (third-party HL node data). — [hypernode docs](https://hypernode-docs.polynode.dev/research/data)
- CoinGlass API: Hobbyist $29/mo (80+ endpoints, 30 req/min, personal), Startup $79/mo (130+ endpoints, 80 req/min, personal), Standard $299/mo (300 req/min, commercial), Professional $699/mo (1200 req/min). Annual: $348 / $948. Hobbyist dropped from $35 to $29 (ComparEdge, verified 8 July 2026). The tier that includes the liquidation heatmap endpoint was not confirmed. — [CoinGlass pricing](https://coinglass.com/pricing); [ComparEdge](https://comparedge.com/tools/coinglass); [DEV review](https://dev.to/great-time-flies/coinglass-api-review-2026-is-it-worth-it-for-crypto-quant-traders-2bcf)
- Binance funding history (free public API) is needed for the cross-venue spread (C1). The interest component is 0.01% per 8 h. — [arXiv 2605.05089](https://arxiv.org/pdf/2605.05089)

### Inferences
- The minimum data plan for the proposed rules is: HL fundingHistory (have), HL hourly candles (API), HL OI (S3 asset_ctxs, one-off download, a few GB at most, a few dollars of S3 egress), and Binance funding plus klines (free). CoinGlass is not needed unless cross-exchange liquidation aggregates are required. Start forward logging of HL `metaAndAssetCtxs` (OI, funding, premium, mark/oracle) hourly now, to fill S3 gaps and create point-in-time data.
- Priority ranking for this repo (evidence × feasibility at small, paper-only capital):
  1. C1 cross-venue spread (HL vs Binance): best evidence of a persistent HL premium (academic paper plus Boros data), easy data.
  2. C2 carry rotation across HL coins: an extension of the existing code.
  3. F2 cross-sectional funding/basis sort: academic support (PERP3, BIS), but on 2017–2021 CEX data and with high turnover.
  4. L1/L2 cascade fade: plausible, but few events.
  5. F1 single-asset z-score: practitioner evidence conflicting or negative.
  6. P1 whale positioning: forward-test only, weakest evidence.

### Gaps
- The exact S3 asset_ctxs column schema and start date were not verified (expected fields include funding, open interest, oracle/mark price and premium; check after download).
- CoinGlass historical depth per tier and Laevitas API pricing were not found (no source surfaced for Laevitas).
