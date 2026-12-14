# Options-market signals (Deribit BTC/ETH) as predictors for Hyperliquid perp trading

Research scope: whether signals from the options market predict BTC/ETH spot/perp returns or volatility, and how to turn them into backtest rules for a Hyperliquid perp strategy (paper trading only; options are used only as data, never traded).
Compiled 2026-12-14. Method note: network access in this session blocked direct fetches of arxiv.org, sciencedirect.com, ink.library.smu.edu.sg, deribit.com and history.deribit.com. All findings below come from search-engine extracts of those pages (abstracts, snippets, docs excerpts), not full-text reads. Treat any specific coefficient-level claim as unverified until someone reads the PDF. Evidence grades used: [PR] = peer-reviewed journal; [WP] = working paper / SSRN / arXiv / dissertation; [PRAC] = vendor/exchange research or commentary; [GH] = unreviewed individual GitHub project.

## 1. Which options signals (25d RR/skew, put/call ratios, IV-RV spread / VRP, DVOL level and changes, term-structure inversion) have evidence of predicting returns or volatility?

### Takeaway
The strongest and most consistent evidence is for **volatility forecasting**: at-the-money implied volatility (DVOL-like) adds out-of-sample power over a HAR realized-vol model at 1-hour to 1-day horizons. Evidence for **directional return prediction** is weak and conflicting: one 2026 dissertation and one SSRN working paper find predictability (risk reversal; VRP / vol-of-vol), while a 2026 hourly-data journal study and an independent walk-forward ML project find direction is close to a coin flip. Put/call ratios and term-structure inversion have **no tested return evidence** that I could find; they are descriptive regime indicators.

### Cited Findings
**Volatility forecasting (best-supported use)**
- [PR, Finance Research Letters–type Elsevier listing, 2026] "Do hourly Bitcoin options forecast risk beyond a HAR benchmark?" uses hourly Deribit BTC option chain snapshots from 2020-01-01 to 2026-06-25, horizons 1 hour to 1 day. Both HAR + ATM IV and HAR + ATM IV + term-structure slope beat plain HAR out of sample. The slope's extra contribution beyond ATM IV is unstable across periods. Search extracts also report that no signal robustly predicts return direction, and that a horizon-matched VRP proxy and the 25-delta skew add little. — [ScienceDirect abstract](https://www.sciencedirect.com/science/article/abs/pii/S1544612326013814)
- [GH] "vol-surface-spot" rebuilds the Deribit surface every 4h (2021–2026) with walk-forward ML. It reports IV removes about 9% of HAR's squared error on realized vol, while direction prediction was close to a coin flip. — [GitHub achillekrtf/vol-surface-spot](https://github.com/achillekrtf/vol-surface-spot)
- [WP, 2020] Horserace of volatility models on BTC spot and option markets (background on IV vs GARCH-type forecasts). — [arXiv 2010.07402](https://arxiv.org/pdf/2010.07402)

**Risk reversal / skew → returns**
- [WP, dissertation, Singapore Management University] "Bitcoin options risk-reversal predictability", Deribit data April 2021 to December 2025. Per search extract, the risk-reversal spread predicts **daily** BTC returns at the 1% significance level after a wide set of controls. Exact delta/tenor definition, coefficient sign, R² and trading results not verified (full text blocked). — [SMU InK](https://ink.library.smu.edu.sg/cgi/viewcontent.cgi?article=1885&context=etd_coll)
- [GH] "deribit-rr" BTC risk-reversal backtest (Black-Scholes IV solver, about 4.5 years of data, T-30/T-90 validation). Reports 58.9% directional accuracy at 1 month and 77.4% at 3 months, but on a small sample (overlapping windows), and RR explains only 0.6% of BTC return variance. — [GitHub JERONIMODIFRANCO/deribit-rr](https://github.com/JERONIMODIFRANCO/deribit-rr/tree/main)
- [PR, J. Financial Markets 2023] Alexander, Deng, Feng, Wan, "Net buying pressure and the information in bitcoin option trades" (tick-level Deribit data). ATM option prices are driven mainly by volatility traders. OTM options are driven by volatility traders **and by traders with proprietary directional information**. "Directional learning" was particularly strong in 2021, only in Asian and US hours. BTC smiles are much more symmetric than S&P 500 smiles. Supports the idea that OTM skew/flow carries some directional information, but it is not a trading-rule backtest. — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1386418122000544); [arXiv 2109.02776](https://arxiv.org/html/2109.02776v2); [EconPapers](https://econpapers.repec.org/RePEc:eee:finmar:v:63:y:2023:i:c:s1386418122000544)
- [PRAC] Tradewize analysis of Deribit daily data: BTC skew leaned to puts only about 45% of the time, so there is no permanent put skew, unlike equities. — [tradewize.io](https://tradewize.io/blog/how-to-read-options-skew)

**Variance risk premium (IV − RV) → returns**
- [WP, SSRN 2026] Atanasova, Miao, Segarra, Willeboordse, "What Do Crypto Options Tell Us? Risk Premia Implied by BTC Option Prices". Uses a Deribit cross-section to recover risk-neutral distributions and builds variance, VRP and volatility-of-volatility (VoV) measures. VRP is positive and highly persistent. Option-implied factors, **especially VoV**, predict BTC excess returns across multiple horizons. Higher-order risk-neutral moments add information beyond variance. Two SSRN versions (March and May 2026) differ in framing. — [SSRN 6771170](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6771170); [SSRN 6410838](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6410838)
- [PR, J. Alternative Investments 2021] Alexander & Imeraj, "The Bitcoin VIX and its Variance Risk Premium". Builds a CBOE-style BVIX from Deribit (1-week to 3-month maturities, 15-min sampling, March 2019 to March 2020). Secondary sources report that the VRP **spikes before large positive or negative BTC returns**, which is a magnitude/timing signal, not a sign signal. — [SSRN 3383734](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3383734); secondary summary in [arXiv 2410.15195](https://arxiv.org/html/2410.15195)
- [WP, 2024] Almeida et al., "Risk Premia in the Bitcoin Market" (Deribit July 2017 to December 2022): BTC VRP is larger than the S&P 500's. The authors contrast their findings with the positive VRP→future-return link that Bollerslev et al. document for the S&P 500. — [arXiv 2410.15195](https://arxiv.org/html/2410.15195)
- [GH, skeptical] "vrp_audit" pre-registered audit of the Deribit BTC VRP (n_eff = 32). About 95% of the apparent IV−RV gap (+5.49 vol pts close-to-close vs +0.29 with Garman-Klass) is a close-to-close measurement artifact. Gross variance P&L is negative after observed option spreads. Relevant to *harvesting* VRP, and also a warning that the **RV estimator choice changes the VRP signal**. — [GitHub allprojam/vrp_audit](https://github.com/allprojam/vrp_audit)

**DVOL level / changes, term-structure inversion**
- DVOL definition: Deribit's 30-day expected BTC (or ETH) vol, annualised, from OTM options in the two expiries around 30 days. BTC term structure is normally upward sloping; inversion means short-dated IV > longer-dated IV. — [denntech glossary](https://denntech.io/glossary/crypto-volatility-realized-implied); [newhedge](https://newhedge.io/bitcoin/derivatives/options?tab=volatility)
- [PRAC] Block Scholes describes periods of near-continuous ATM term-structure inversions caused by short-dated IV spikes. — [Block Scholes x Bybit March review](https://www.blockscholes.com/research/block-scholes-x-bybit-march-volatility-review)
- [PRAC, news] As of 9 Dec 2026, BTC implied vol had retreated from a panic spike near 170% to around 80% after a $40K test, and both BTC and ETH term structures remained inverted. — [CoinDesk 2026-12-09](https://www.coindesk.com/markets/2026/12/09/bitcoin-implied-volatility-retreats-from-a-panic-spike-to-170); [World Today Journal](https://world-today-journal.com/bitcoin-implied-volatility-drops-to-80-from-170-peak-after-40k-test/)
- No published backtest of a DVOL term-structure-inversion trading rule was found. The 2026 hourly paper above finds term slope adds only unstable incremental vol-forecast power. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1544612326013814)
- Background on surface modelling: [Artur Sepp, Modeling IV surfaces of crypto options](https://artursepp.com/wp-content/uploads/2022/08/crypto_vol_artur_sepp.pdf)

**Put/call ratios**
- [PRAC] Glassnode reported the BTC put/call *volume* ratio fell back to about 1:1 in December from 1.7 in late November. Commentators note that volume ratios (rolling flow) and Deribit OI ratios (positions accumulated over months) measure different things. — [KuCoin/Glassnode](https://www.kucoin.com/news/flash/bitcoin-options-market-shows-balanced-put-and-call-volume-per-glassnode); [Crypto Briefing](https://cryptobriefing.com/bitcoin-options-traders-stop-adding-hedges); [bcointalk](https://bcointalk.com/news/bitcoin-options-put-call-ratio-high)
- I found no academic test of BTC/ETH put/call ratio predicting returns.

### Inferences
- **Most defensible use for a perp bot is regime/sizing, not direction:** use ATM IV / DVOL as a forward-vol estimate to scale position size and stop distances (vol targeting), and to switch between trend-following and mean-reversion modules. This has the best evidence ([PR] 2026 hourly study plus [GH] replication).
- Concrete candidate rules for backtesting (all need validation; parameters are starting points, not sourced values):
  1. **Vol-target sizing:** notional = target_vol / DVOL_t (hourly DVOL, 30d). Compare against a realized-vol-only sizer to measure the IV contribution.
  2. **VRP regime:** VRP_t = DVOL_t − RV_30d (use Garman-Klass or 5-min realized vol, not close-to-close, per vrp_audit). Rule: when VRP z-score (1-year rolling) < −1 (realized exceeds implied, stress), cut gross exposure or disable mean-reversion entries. When it is high, allow carry-style or mean-reversion trades. Horizon: 1–7 days.
  3. **Skew/RR tilt (daily):** RR25_t = IV(25Δ call) − IV(25Δ put) at about 30d constant maturity. Signal = z-score over 90 days. Long perp when z > +1 and short when z < −1 (momentum reading), **and** test the contrarian sign, because the literature does not settle the sign. Hold 1 day (dissertation horizon) and 30 days (GitHub horizon). Expect small R² (about 0.6% in deribit-rr).
  4. **Term-structure inversion flag:** slope = IV_7d − IV_30d (or DVOL vs a 90d ATM IV). Inversion = slope > 0. Use only as a vol-regime flag (expect high realized vol next 1–7 days), not as a direction signal.
  5. **Vol-of-vol factor:** rolling 30-day std of daily DVOL changes, or SVI-based VoV. This is the factor Atanasova et al. single out for excess-return prediction. Horizon: weekly to monthly.
- Directional signals from options are likely to be small and to decay. Bitcoin's symmetric smile and the 2023 J. Fin. Markets finding of time-varying, session-specific "directional learning" suggest any edge is regime-dependent. Use walk-forward and out-of-sample splits from 2024 onward.
- ETH evidence is thin. Almost all papers are BTC-only, so any ETH application is extrapolation.

### Gaps
- Exact specifications (delta, tenor, sign, coefficient, R², transaction-cost-adjusted Sharpe) of the SMU risk-reversal dissertation and the Atanasova et al. paper are unverified because full texts could not be fetched (domains blocked).
- No peer-reviewed test of put/call ratio, DVOL changes or term-structure inversion as *return* predictors for BTC/ETH was found.
- No ETH-specific predictability study was found.

## 2. Do large block trades / options flow ("smart money" prints, Deribit block flag, Paradigm) predict direction?

### Takeaway
The only rigorous evidence is indirect: the 2023 J. Fin. Markets paper finds that OTM option *net buying pressure* contains some directional information, varying by year and session. I found **no study or backtest** showing that Deribit/Paradigm block trades predict BTC/ETH direction. Practitioner coverage is anecdotal, and much block flow is hedging or non-directional.

### Cited Findings
- [PR] OTM option demand is partly driven by traders with proprietary directional information. Directional pressure was strongest in Asian hours and volatility pressure in European hours. Net buying pressure grew rapidly in 2020–2021, and market makers handle order imbalance better as volume grows (limits-to-arbitrage support). — [Alexander et al. 2023, ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1386418122000544); [ResearchGate](https://www.researchgate.net/publication/361828193_Net_buying_pressure_and_the_information_in_bitcoin_option_trades)
- [PRAC] Deribit's CEO said non-directional BTC strategies exceeded 20% of total block flows in one period (traders expecting big moves without a directional view). — [CoinDesk 2025-11-13](https://www.coindesk.com/markets/2025/11/13/how-are-bitcoin-and-xrp-traders-positioning-themselves-in-a-choppy-market-environment)
- [PRAC] After the reported Binance hack, Paradigm printed about $590M BTC option blocks in 8 hours (about half of Deribit block volume), mostly puts struck slightly below spot. Outlets framed this as hedging, and one cautioned that derivatives flow alone does not establish direction. — [Hokanews](https://www.hokanews.com/2026/10/bitcoin-traders-increase-downside.html); [cryptonews.net](https://cryptonews.net/news/bitcoin/33677027/)
- [PRAC] Deribit itself interprets prints directionally, e.g. a 20K BTC notional Dec-25 100k/106k/112k/118k call condor described as a structured bullish view. That is the exchange's interpretation, not a tested signal. — [Deribit on X](https://twitter.com/DeribitOfficial/status/1992994563196325948)
- [PRAC] Paradigm's Nicolas Quatravaux cautioned that OI reflects positions accumulated over months, not current activity. — [Crypto Briefing](https://cryptobriefing.com/bitcoin-options-traders-puts-surge-bearish/)
- Data hook: Deribit trade records carry `block_trade_id` (set when the trade was part of a Block Trade or Block RFQ) and `block_trade_leg_count`. Options trades carry an `iv` field and a `direction` (aggressor side). Some Block RFQ trades are published with delay (`block_delayed`) but keep their original timestamp and trade_seq, so **historical queries can gain trades after the fact: a look-ahead hazard for backtests**. — [Deribit docs: get_last_trades_by_instrument_and_time](https://docs.deribit.com/api-reference/upcoming/market-data/public-get_last_trades_by_instrument_and_time); [get_last_trades_by_instrument](https://docs.deribit.com/api-reference/market-data/public-get_last_trades_by_instrument)

### Inferences
- A testable "smart flow" feature: per hour, signed delta-weighted notional of **OTM** option trades = Σ(sign(aggressor) × option delta × size × index price), split into block vs screen trades, and by session (Asia/EU/US). Test whether a 1h–24h z-score predicts next 1h–24h perp return, both overall and in Asia/US sessions only (following Alexander et al.). Fill block trades at **publication time, not trade timestamp**, to avoid look-ahead from delayed RFQ publication.
- Aggressor side is ambiguous for blocks: both sides are negotiated, and the "direction" field may not reflect initiator intent. Classify multi-leg structures (spreads, condors, straddles) as non-directional before signing them.
- Prior: expect weak, noisy predictive power. Treat as an experimental feature, not a core strategy.

### Gaps
- No academic or practitioner backtest linking block/Paradigm flow to subsequent BTC/ETH returns was found.
- Paradigm's own historical block dataset access/pricing was not found in this research.

## 3. Dealer gamma exposure (GEX) and max-pain / expiry pinning in crypto: evidence?

### Takeaway
No peer-reviewed study of BTC/ETH expiry pinning or GEX-driven volatility was found. Evidence is practitioner commentary and vendor dashboards, which disagree. Even practitioners agree max pain only plausibly "pulls" price when dealers are net long gamma near that strike. GEX estimates require an assumption about dealer side that is unverifiable from public data.

### Cited Findings
- [PRAC] Bitfinex Alpha (June 2026): max pain pulls price only when dealers are long gamma and hedge toward it. With BTC below the gamma flip, the $74K max-pain level had "no gravity". — [CCN on Bitfinex note](https://www.ccn.com/news/crypto/bitcoin-10-6b-options-expiry-bitfinex-max-pain-distraction/); [Bitfinex blog](https://blog.bitfinex.com/bitfinex-alpha/options-expiries-to-trigger-potential-bitcoin-volatility/)
- [PRAC] FlashAlpha describes max pain as a probabilistic tendency that is strongest when OI is concentrated near the max-pain strike and dealer gamma is positive. — [FlashAlpha BTC max pain](https://flashalpha.com/futures/btc/max-pain)
- [PRAC, unverified] A secondary source says equity-options academic work finds only weak, inconsistent magnet effects, while "practitioner studies" of Deribit find a stronger pull in the final 24–48h. The underlying studies are not linked. — [publish0x](https://www.publish0x.com/dr-kamran-crypto/the-14-dollars-billion-bitcoin-options-signal-you-are-readin-xgnwdqg)
- [PRAC, conflicting] June 2026 quarterly expiry: estimates of net dealer gamma around −143K BTC with a flip near $68–70K. Max-pain figures differed by source ($72K / $74K / $77.5K). Coverage disagreed on whether pinning would occur, and post-hoc coverage said the expiry "debunked" max pain amid ETF outflows. — [Cryptodaily](https://cryptodaily.co.uk/2026/06/bitcoin-options-max-pain-failure-10b-expiry-72k); [TechTimes](https://www.techtimes.com/articles/319043/20260625/bitcoin-options-expiry-debunks-max-pain-theory-etf-outflows-rewrite-playbook.htm); [MEXC "gamma trap"](https://www.mexc.com/learn/article/could-bitcoin-fall-to-54-000-inside-the-10-6b-btc-options-gamma-trap/1); [Scenarica](https://scenarica.substack.com/p/the-gamma-trap)
- [PRAC] Comparison of crypto GEX tools (vendors use different dealer-positioning assumptions). — [gammaflip.io](https://gammaflip.io/best-crypto-gex-tools)

### Inferences
- Testable rules (do not trust without your own test):
  1. **Expiry-pin test:** for each Deribit Friday 08:00 UTC expiry (weekly, monthly, quarterly), compute max-pain strike K* from OI at T−48h. Measure |S_T − K*|/S vs a placebo (the same statistic using non-expiry Fridays, or K* from a different expiry). If there is a pin, a short-vol-equivalent perp rule would fade moves away from K* in the last 24h, only when OI near K* is large and estimated GEX > 0.
  2. **GEX vol-regime:** GEX = Σ OI × gamma × S² × 0.01 × (assumed dealer sign: dealers short customer-bought options, typically "customers long OTM puts and calls"). Test whether negative GEX predicts higher next-day realized vol (trend module on) and positive GEX predicts lower realized vol (mean-reversion module on). Report sensitivity to the sign assumption.
- Deribit settles at 08:00 UTC from a 30-minute TWAP of its index. Any pinning effect would show up in that window. (Deribit settlement mechanics are from general knowledge and were not re-verified in this session.)
- Crypto options OI is a much smaller fraction of the underlying market than in single-name equities, and BTC spot/perp liquidity is deep, so a strong pin effect is a priori unlikely except at very large quarterly expiries.

### Gaps
- No academic paper on BTC/ETH pinning or dealer-gamma effects was found in the searches.
- Dealer net positioning is not public on Deribit. All GEX numbers rest on assumptions.

## 4. Historical data availability and cost (Deribit API, DVOL, Tardis.dev, Laevitas, Amberdata, Glassnode)

### Takeaway
A free path exists: Deribit public REST for DVOL candles plus historical option trades (each with `iv`, `direction`, `block_trade_id`) is enough to build DVOL, trade-IV-based skew proxies and flow features. A clean full-surface history (25Δ RR, term structure) is easiest from Tardis.dev `options_chain` (Deribit from 2019) or from aggregated vendors (Laevitas, Glassnode). Vendor prices below come mostly from third-party comparison sites and must be confirmed with each vendor.

### Cited Findings
**Deribit public API (free)**
- `public/get_volatility_index_data` returns DVOL OHLC candles. Params: `currency`, `start_timestamp`, `end_timestamp` (ms), `resolution` (e.g. 1, 60, 3600, 43200, "1D"). Use it for REST backfill; use the WebSocket channel for live data. — [Deribit docs](https://docs.deribit.com/api-reference/market-data/public-get_volatility_index_data); [Deribit options data best practices](https://deribit.mintlify.app/articles/options-data-collection-best-practices)
- About 1000 candles per call; page by moving `end_timestamp` back. The close is at index 4 of each row. — [dereckscompany/deribit wrapper](https://github.com/dereckscompany/deribit); [dvol-index skill](https://skills.lc/dongzhuoyao/finance-option-skills/dongzhuoyao-finance-option-skills-plugins-option-crypto-skills-dvol-index-skill-md)
- BTC DVOL daily history starts 2021-03-24 per a third-party chart site (not confirmed in Deribit docs). — [bitwlab](https://www.bitwlab.com/charts/btc-dvol?timeframe=all)
- Trade endpoints (`get_last_trades_by_instrument_and_time`, `..._by_currency_and_time`) return price, size, direction, `iv` (options only), `block_trade_id`, `block_trade_leg_count`; timestamps in ms; `count` and `sorting` params; delayed Block RFQ publication caveat. — [Deribit docs](https://docs.deribit.com/api-reference/upcoming/market-data/public-get_last_trades_by_instrument_and_time); [by_currency_and_time](https://docs.deribit.com/api-reference/market-data/public-get_last_trades_by_currency_and_time.md)
- history.deribit.com: no official doc page about it surfaced in search, and the host was blocked in this sandbox, so I could not test it. It is widely used in community code as the archival host for expired-instrument trades (unverified here).

**Tardis.dev**
- Deribit data for all instruments, including options, since 2019-03-30. The options mark-price stream starts 2019-10-01. `options_chain` CSV includes strikes, expiries, OI, mark IV, bid/ask IV and Greeks. The first day of each month is free without an API key. — [Tardis Deribit details](https://docs.tardis.dev/historical-data-details/deribit); [Tardis data types](https://docs.tardis.dev/downloadable-csv-files/data-types)
- Deribit announced a partnership giving free Tardis historical data (terms date from that announcement and may be outdated). — [Deribit Insights](https://insights.deribit.com/exchange-updates/celebrating-our-tardis-dev-partnership-get-free-historical-data/)
- Pricing (conflicting third-party figures): a November 2026 comparison lists the Perpetuals plan at $350/mo Academic, $700 Solo, $1,000 Professional and $3,000 Business, with the all-exchanges tier higher. Another guide says plans run to several hundred dollars per month with a $300 minimum order. An older page lists $149/mo, which is likely outdated. — [Aperiodic vs Tardis](https://aperiodic.io/compare/aperiodic-vs-tardis); [VertoxQuant data guide](https://www.vertoxquant.com/p/quant-data-guide); [stratbase](https://stratbase.ai/en/tools/tardis-dev)

**Laevitas**
- Historical options API includes 25Δ skew / risk reversal and butterfly for Deribit BTC/ETH. — [Laevitas historical docs](https://docs.laevitas.ch/options/historical); [Laevitas skew/BF BTC](https://app.laevitas.ch/assets/options/skew-bf/btc/deribit)
- Pricing per third-party aggregator: Premium about $50/mo per seat. API access reportedly requires Enterprise (about $500/mo per seat per one comparison), and history depth is not stated. — [aperiodic pricing comparison](https://aperiodic.io/compare/pricing)

**Glassnode**
- Options endpoints include 25Δ skew, defined as (IV 25Δ put − IV 25Δ call) / ATM IV, across multiple tenors. Note the sign convention: positive = put premium, the opposite of a call-minus-put RR. — [Glassnode options docs](https://docs.glassnode.com/basic-api/endpoints/options); [Glassnode derivatives docs](https://docs.glassnode.com/basic-api/endpoints/derivatives)
- Pricing: third-party figures cite an Advanced tier at about $49/mo with the API as a paid add-on. Sources conflict. — [aperiodic pricing comparison](https://aperiodic.io/compare/pricing); [coinstats blog](https://coinstats.app/blog/top-amberdata-api-alternatives-for-crypto-data/)

**Amberdata**
- No public pricing; no 25Δ skew docs surfaced in this search. — [aperiodic pricing comparison](https://aperiodic.io/compare/pricing)

**Index vendors**
- The Alexander-Imeraj BVIX is streamed by CryptoCompare as BVIN. — [secondary via Semantic Scholar / SSRN listing](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3383734); [BVIX methodology PDF](https://uploads-ssl.webflow.com/5f29835bad145c733b9620f7/5f91adc4db7e741c1aa7073a_IVIndex_WhitePaper_20%20Oct%2020.pdf)

### Inferences
- **Cheapest viable pipeline:** (a) DVOL hourly from Deribit REST (free, about 2021+); (b) option trades with `iv` from Deribit REST to build per-hour 25Δ RR proxies (bucket trades by delta) and signed flow; (c) for clean constant-maturity 25Δ RR / term structure, sample free Tardis first-of-month `options_chain` files to validate the trade-based proxy, then buy one month of Tardis or use Laevitas/Glassnode if the proxy is too noisy.
- Align everything to Hyperliquid perp data (Hyperliquid launched in 2023). The overlapping backtest window for HL execution is therefore about 2023–2026. Longer signal histories (2019/2021+) can be tested on Binance/Deribit perp prices as a proxy.
- Sandbox note for the operator: deribit.com, history.deribit.com, arxiv.org and sciencedirect.com were blocked by this session's network allowlist. They must be allowed before the data pipeline can run here.

### Gaps
- An official DVOL start date was not confirmed (2021-03-24 is from a third-party site). ETH DVOL start not found.
- Official, current Tardis/Laevitas/Glassnode/Amberdata prices not confirmed from vendor pages.
- history.deribit.com coverage (how far back, rate limits) is not verified.
