# Trend, Momentum and Mean-Reversion Baselines for a Small Hyperliquid Perp Paper-Trading Bot

Research date: 2026-12-14. Method note: several primary hosts were unreachable from this session (papers.ssrn.com, arxiv.org, hyperliquid.gitbook.io, concretumgroup.com, docs.chainstack.com, research.grayscale.com). Many findings below therefore come from search-result abstracts/snippets rather than full-text reads, and are flagged as such. Verify the key numbers against full PDFs and the official Hyperliquid docs before relying on them.

## 1. Time-series momentum / trend following on BTC/ETH: evidence and decay

### Takeaway
Long/flat (or vol-scaled) trend following on BTC/ETH has the most robust evidence of the three families. Its main documented benefit is large drawdown reduction versus buy-and-hold, not alpha. Post-2021 Sharpe ratios are clearly lower than early-sample backtests. Honest 2022+ net Sharpe estimates cluster around 0.8–1.2, with max drawdowns of about 20–30%. Academic evidence on raw TSMOM after mid-2020 is mixed to negative.

### Cited Findings
- Liu & Tsyvinski ("Risks and Returns of Cryptocurrency") report a strong time-series momentum effect in crypto returns, but their sample ends in May 2018, so it says nothing about the post-2020 market — [Arefev, SSRN 7405060 (snippet)](https://papers.ssrn.com/sol3/Delivery.cfm/7405060.pdf?abstractid=7405060&mirid=1); [NBER w24877](https://www.nber.org/system/files/working_papers/w24877/w24877.pdf)
- Arefev, "Time-series Momentum in Cryptocurrency: A Published Edge that has Aged" (SSRN 7405060, 2016–2023): presents TSMOM as an aged edge that is regime-dependent and questions retail feasibility. Citing Grobys et al. (2025) on 30 large-cap coins, it says the effect is indistinguishable from zero over the full sample, and negative and insignificant after July 2020 — [SSRN 7405060 (search snippet only)](https://papers.ssrn.com/sol3/Delivery.cfm/7405060.pdf?abstractid=7405060&mirid=1)
- Grobys, Kolari, Sandretto, Shahzad & Äijö, "Cryptocurrency momentum has (not) its moments" (*Financial Markets and Portfolio Management*, 2025): weekly data on the top-30 coins by market cap, 2016–2023, equal-weighted momentum portfolios. Momentum has an insignificant raw payoff of 0.90%/week over the full sample, is "subject to severe crashes," and has a negative, insignificant average return after July 2020. A single coin can make the portfolio return insignificant — [Springer](https://link.springer.com/article/10.1007/s11408-025-00474-9); [Univ. Vaasa repository](https://osuva.uwasa.fi/items/2b92e591-acb3-445f-b33d-1a943a8972f5/full). Note: the snippets describe "momentum portfolios," which reads like a cross-sectional design. Arefev cites the paper as TSMOM evidence. Check which construction it uses.
- Contrary evidence: a 2026 paper on TSMOM in eight major cryptocurrencies (2020 to Oct 2025, pre- and post-spot-BTC-ETF) reports that momentum effects "remain economically meaningful" — [Zenodo 19671502](https://zenodo.org/records/19671502) (snippet only; methods not verified)
- Andreev & Howden, "Risk-Managed Time-Series Momentum in Crypto Majors" (SSRN 7115459): a long/cash TSMOM sleeve on 7 large coins with a 30-day lookback, fixed in advance of a walk-forward test. Reported walk-forward net Sharpe is 1.41. A drawdown-based de-risking overlay was scored over the full sample, not out-of-sample. The authors claim no market-neutral alpha — [SSRN 7115459 (abstract snippet)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7115459). The same authors have a follow-up, "Anatomy of a Trend Sleeve's Drawdown" — [SSRN 7718839](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7718839)
- Grayscale Research: 20/100-day moving-average crossover strategies beat buy-and-hold BTC from 2012 onward on a risk-adjusted basis. The best Sharpe ratios came from short averages of about 10–30 days — [Grayscale, "The Trend is Your Friend" (search snippet)](https://research.grayscale.com/reports/the-trend-is-your-friend-managing-bitcoins-volatility-with-momentum-signals)
- Concretum Research / Univ. of Parma / Univ. of St. Gallen, "Catching Crypto Trends" (Feb 2026): a long-only BTC model using a 60-day Donchian channel breakout and a 25% volatility target on 3-month rolling realized vol. Results are reported across lookback windows; the 2022–2025 subperiod figures were not visible — [Concretum PDF (snippet)](https://concretumgroup.com/wp-content/uploads/2026/02/Catching-Crypto-Trends.pdf)
- Concretum: a volatility-targeted long-only BTC portfolio at a 20% vol target had a Sharpe just below 0.8, about half that of their long-short intraday trend model — [Concretum, "Seasonality in Bitcoin Intraday Trend Trading"](https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/)
- Karassavidis (SSRN 5821842): multi-horizon MAs plus an RSI filter plus ATR scaling on BTC/ETH report positive excess returns under adaptive, cross-validated optimization — [SSRN 5821842](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5821842) (abstract only)
- "A Decade of Evidence of Trend Following Investing in Cryptocurrencies" (arXiv 2009.12155) documents MA-based trend following on crypto over about 2010–2020 — [arXiv 2009.12155](https://arxiv.org/pdf/2009.12155) (full text not retrievable here; numbers not verified)
- Self-published, fully specified practitioner backtest (GitHub "quant_crypto_strategy", BTC/ETH long-only). Not peer-reviewed, but useful as a realistic post-2022 benchmark. It was the only source I could read in full.
  - Rules: trend score from momentum votes (14–180d), price-above-SMA votes (20–200d) and EWMAC. Regime gate: hold only while price is above a bagged 100/150/200-day SMA. Sizing: inverse-vol, 35% portfolio vol target, scalar cap 1.5, gross ≤2x, 5% no-trade band.
  - Costs: 10 bp one-way, plus 10%/yr financing on borrowed notional.
  - Daily version, 2022–2026: CAGR 19.1%, Sharpe 0.78, max drawdown -31.1%. 2022 calendar year was -10%.
  - Spot-only 6-hour version: Sharpe 1.45 and max drawdown -19.2% for 2020-03 to 2026-10, but only 1.00 Sharpe for 2022+ (90% bootstrap CI [0.22, 1.68]). 2022 calendar year was -3.7%.
  - The author estimates the hindsight ceiling for this strategy family in 2022–2026 at a Sharpe of about 1.2, and P(true Sharpe > 1.5 in 2022+) at about 6%.
  - Source: [GitHub 0x-boss/quant_crypto_strategy](https://github.com/0x-boss/quant_crypto_strategy)
- Market context: a November 2026 market note says BTC was testing its 200-day MA after several weeks of losses, i.e. trend filters were near a flip at the time of writing — [FXStreet, Nov 2026](https://www.fxstreet.com/cryptocurrencies/news/crypto-is-testing-an-important-trend-line-202611091156)

### Inferences
- Realistic baseline expectation for a BTC/ETH trend sleeve on Hyperliquid, 2022–2026, net of costs: Sharpe of about 0.7–1.2, max drawdown of about 20–30%, and underperformance versus buy-and-hold in raw return during strong bull years (2023–2024). Anything backtesting at Sharpe >1.5 post-2022 should be treated as likely overfit.
- 2022 (a persistent bear year) was roughly flat to slightly negative for long-only trend. A long/short version would likely have done better in 2022, but suffers whipsaw in 2023–2025 range phases. No source here isolated long/short perp trend per year for 2022–2026, so this is a gap.
- Candidate setups for the bot, each a simple, pre-registerable rule. Lookbacks come from the sources above; the combination is my design.
  - **Setup A, TSMOM-30, vol-scaled, long/flat.** Signal = sign of the 30-day return. If positive, go long, sized to a 20–35% annualized vol target using 20–60-day realized vol. Cap leverage at 1.5–2x. Rebalance daily with a 5–10% no-trade band. Universe: BTC, ETH (optionally SOL).
  - **Setup B, multi-horizon ensemble.** Average of sign(return over 20/60/120/180 days) and price>SMA(50/100/200), scaled to the range -1..+1. Long/flat or long/short. Same vol targeting. Ensembling lookbacks reduces parameter-selection risk.
  - **Setup C, Donchian breakout.** Long when close exceeds the 60-day high; exit on the 30-day low, or a trailing ATR stop. 25% vol target (Concretum-style).
  - **Setup D, MA crossover.** 20/100-day crossover (Grayscale), or a 10–30-day fast MA.

### Gaps
- Could not read full texts of the Arefev, Andreev & Howden, Concretum, Grayscale or arXiv 2009.12155 papers, so exact per-year 2022–2026 stats, cost assumptions and drawdowns from academic sources are unverified.
- No source found giving year-by-year 2022, 2023, 2024, 2025, 2026 performance of a standard long/short perp TSMOM on BTC/ETH including funding.
- The Moskowitz, Ooi & Pedersen (2012, JFE) TSMOM framework was not retrieved here. It is the canonical rule: 12-month lookback, 1-month hold, positions scaled to 40% annualized vol per asset. Confirm against the paper.

## 2. Cross-sectional momentum and reversal across liquid altcoin perps

### Takeaway
Cross-sectional (long winners / short losers) momentum is a documented factor in early crypto data (Liu, Tsyvinski & Wu, JF 2022). On tradable perpetuals after 2020, net of costs, evidence is weak to nil: a 2026 replication on Binance perps finds the weekly spread roughly equals costs. The strategy is crash-prone and fragile to rebalance timing. Short-horizon reversal looks better gross but is very turnover-heavy. This is a lower-priority baseline than BTC/ETH trend.

### Cited Findings
- Liu, Tsyvinski & Wu, "Common Risk Factors in Cryptocurrency" (*Journal of Finance*, 77(2), 2022, pp. 1133–1177): a three-factor model of crypto market, size and momentum explains the cross-section of crypto returns — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177); [NBER w25882](https://www.nber.org/papers/w25882.pdf); [Alpha Architect summary](https://alphaarchitect.com/2022/06/factors-investing-in-cryptocurrency)
- Arefev, "Cross-Sectional Momentum in Cryptocurrency: A Net-of-Costs Replication on Tradable Binance Perpetuals (2020-2026)" (SSRN 7404139, from abstract snippet):
  - The gross 1-week momentum spread is about the same size as estimated weekly costs, so it vanishes net of costs.
  - The 2-week net spread flips sign depending on rebalance timing.
  - The foundational evidence comes mostly from 2014–2020 data, on universes with illiquid tails, and is reported gross of costs.
  - Source: [SSRN 7404139](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7404139)
- Grobys et al. (2025): large-cap crypto momentum is subject to severe crashes. One coin can render returns insignificant. Post-July-2020 the average is negative and insignificant. Momentum "appears to be a phenomenon associated with large-cap cryptocurrencies" — [Springer](https://link.springer.com/article/10.1007/s11408-025-00474-9)
- Momentum is less pronounced in crypto perpetual futures than in spot — [Edinburgh thesis, "Three essays on futures expected returns"](https://era.ed.ac.uk/items/ed3909ca-1fc6-4e44-9c49-89c9ed77f5b9)
- AUT working paper: evidence for time-series momentum in crypto is strong, but for cross-sectional momentum it is weak. More frequent rebalancing raises transaction costs and hurts short-term reversal — [AUT ACFR paper](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf)
- Dobrynskaya, "Cryptocurrency Momentum and Reversal": short-run (weeks) momentum followed by strong longer-run reversal. Uses CoinMarketCap spot data, not perps — [HSE conference paper](https://conference.hse.ru/files/download_file_ex?hash=FAE0AB2DC7A67656E89A0B1CB27D8C7D&id=3B5EE9A5-0B18-458A-9458-B4ED0F6C6664); [ResearchGate](https://www.researchgate.net/publication/354273959_Cryptocurrency_Momentum_and_Reversal)
- Nakagawa & Sakemoto: behaviorally based cross-sectional reversal portfolios in crypto stay profitable under conservative transaction costs — [SSRN 5001299](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5001299) (abstract only)
- Non-peer-reviewed: a GitHub backtest finds reversal unprofitable at any cost level, even 5 bp, because of extreme turnover — [GitHub prams2104/crypto-momentum-backtest](https://github.com/prams2104/crypto-momentum-backtest)
- Non-peer-reviewed: a practitioner write-up argues that studies ignoring costs, interim daily price moves and slippage grossly overstate crypto momentum profitability — [stephencox.net](https://stephencox.net/projects/the-dynamics-of-cryptocurrency-price-momentum/)

### Inferences
- Hyperliquid's base taker fee is 4.5 bp, so a round trip is about 9 bp before slippage (see section 6). A weekly-rebalanced long/short top/bottom-quintile book with high turnover could easily cost 20–50 bp/week once alt-perp slippage is included. That is the same order as the gross spreads Arefev finds, so the net expectancy is likely about zero.
- If tested at all, use:
  - **Setup E, slow XS-momentum.** Universe = the 15–25 most liquid Hyperliquid perps by trailing 30-day volume, re-selected point-in-time. Rank on 30–60-day return, skipping the most recent 1–7 days to avoid short-term reversal. Long the top 3–5, short the bottom 3–5, inverse-vol weighted, beta-neutral to BTC. Rebalance weekly or bi-weekly with rank buffers to cut turnover. Optionally only run the short leg when BTC trend is negative.
  - **Setup F, 1-week reversal.** Mainly a diagnostic. Expect it to fail on costs at the taker tier.
- Funding is a material component of P&L for XS books on perps. Shorting losers often collects funding, and longing hot winners often pays elevated funding. Funding must be modeled explicitly; no source here quantified this for Hyperliquid.

### Gaps
- Could not obtain full Arefev tables (gross/net spread magnitudes, Sharpe, turnover numbers) or Liu-Tsyvinski-Wu factor premia.
- No source found that tests XS momentum specifically on Hyperliquid perps.
- No reliable 2022–2026 per-year figures for alt XS momentum.

## 3. Short-term mean reversion, intraday/overnight and weekend seasonality

### Takeaway
Intraday and seasonal effects in BTC are the least robust family. Specific hour-of-day effects (e.g. 21:00–23:00 UTC strength around the US equity close/overnight) exist in some samples. Weekend return differences mostly do not. A 2024 *Finance Research Letters* re-examination concludes that crypto seasonality is not robust. Treat these as small overlays or tests, not core baselines.

### Cited Findings
- Padyšák & Vojtko, "Seasonality, Trend-following, and Mean Reversion in Bitcoin" (2022), via Quantpedia summaries: when the NYSE is closed (weekends/holidays), BTC's intraday-session return is stronger and more stable than the overnight return — [Quantpedia](https://quantpedia.com/are-there-seasonal-intraday-or-overnight-anomalies-in-bitcoin/); [Quantpedia strategy page](https://quantpedia.com/strategies/intraday-seasonality-in-bitcoin)
- A secondary write-up says the 21:00–23:00 UTC window shows significant positive BTC returns — [PapersWithBacktest blog](https://blog.paperswithbacktest.com/p/bitcoin-never-sleeps-exploiting-seasonality)
- A TradingView script implements a 2-hour long-only hold from 21:00 UTC and claims about 33% annualized. This is an unverified backtest claim — [TradingView script](https://kr.tradingview.com/script/IzFZxayj)
- "Bitcoin's Weekend Effect" (daily BTC-USD, 2014–2024): no significant weekend-vs-weekday difference in mean returns, but lower weekend absolute returns and lower weekend trading activity — [ResearchGate](https://www.researchgate.net/publication/396418897_Bitcoin's_Weekend_Effect_Returns_Volatility_and_Volume_2014-2024)
- "On the Intraday Behavior of Bitcoin" (7 exchanges, >15M observations): time-specific return anomalies exist but are not persistent over time. Activity is lower in local evening hours and on weekends — [ResearchGate](https://www.researchgate.net/publication/353205654_On_the_Intraday_Behavior_of_Bitcoin)
- "Revisiting seasonality in cryptocurrencies" (*Finance Research Letters*, vol. 64, 2024): crypto seasonality evidence is not robust. BTC's Monday effect is internally valid but does not persist after 2015 — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finlet/v64y2024ics1544612324004598.html)
- Concretum reports a long-short intraday BTC trend model with roughly twice the Sharpe of vol-targeted buy-and-hold (which was just below 0.8). This suggests intraday trend/momentum, rather than intraday mean reversion, has the better-documented intraday evidence — [Concretum](https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/)
- Short-term reversal returns are heavily eroded by rebalancing costs — [AUT ACFR paper](https://acfr.aut.ac.nz/__data/assets/pdf_file/0009/918729/Time_Series_and_Cross_Sectional_Momentum_in_the_Cryptocurrency_Market_with_IA.pdf); [GitHub prams2104](https://github.com/prams2104/crypto-momentum-backtest)

### Inferences
- A 2-hour hold at the 4.5 bp taker rate costs about 9 bp per round trip. Any hour-of-day effect needs a mean of at least 10–15 bp per trade just to break even. Maker-only execution (1.5 bp) helps, but adds fill risk.
- **Setup G, time-of-day overlay.** Long BTC 21:00–23:00 UTC only when the daily trend filter (Setup A/B) is long. Pre-register it and evaluate only on data after the publication date (2022+) as a de facto out-of-sample test.
- Intraday mean reversion (e.g. fading z-score >2 moves on 5–15 minute bars) had no credible net-of-cost evidence in the sources found. Treat it as exploratory only.

### Gaps
- I could not read the Padyšák & Vojtko paper itself, so its mean-reversion rules and results (e.g. MAX/MIN-based rules) are unverified.
- No sources found on intraday mean reversion on Hyperliquid specifically, or on funding-timestamp effects (hourly funding on HL).

## 4. Combining signals with trend/regime filters and volatility targeting

### Takeaway
Volatility targeting is the best-supported "free improvement" for crypto. It produces more positive skew, less time underwater and lower drawdowns. Regime gates (price above a long SMA) are the standard way to combine trend with other sleeves. Combining a BTC/ETH trend sleeve with a slower, filtered XS sleeve is reasonable, but the incremental benefit after costs is unproven.

### Cited Findings
- Bloomberg Professional, "Crypto Insights: The Impact of Volatility Targeting": with a 10% vol target, realized vol came in around 12% for BTC/ETH. Risk-adjusted return was about 1.7 in one configuration, with more positive skew and less time underwater. The sample predates 2022 — [Bloomberg PDF (snippet)](https://assets.bbhub.io/professional/sites/10/Crypto-Insights-The-Impact-of-Volatility-Targeting.pdf)
- Concretum combines a Donchian trend signal with a 25% vol target (3-month rolling vol) — [Concretum PDF](https://concretumgroup.com/wp-content/uploads/2026/02/Catching-Crypto-Trends.pdf)
- A practitioner design uses a bagged SMA(100/150/200) regime gate plus a 35% portfolio vol target. A spot-only 6-hour variant adds an open-interest "crowding" overlay. Results: Sharpe 1.00 for 2022+ (spot-only) versus 0.78 for the daily version without those refinements, with max drawdown cut from -31% to -19% — [GitHub 0x-boss](https://github.com/0x-boss/quant_crypto_strategy)
- Andreev & Howden add a drawdown-based crash-state de-risking overlay to TSMOM. It was evaluated in-sample, not walk-forward — [SSRN 7115459](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7115459)
- Arefev frames TSMOM as regime-dependent — [SSRN 7405060](https://papers.ssrn.com/sol3/Delivery.cfm/7405060.pdf?abstractid=7405060&mirid=1)

### Inferences
- **Setup H, combined book.** 60–70% risk to a BTC/ETH trend ensemble (Setup B), 30–40% to slow XS momentum (Setup E). Run the XS long leg only when BTC is above its 200-day SMA; the XS short leg is always on, or only when BTC is below its 200-day SMA. Vol-target the whole book at 20–30% with a 1.5–2x gross cap.
- Use a no-trade band (5–10% of target position) and rebalance daily on 1-day or 6-hour bars to keep turnover low; turnover is the main cost lever.
- Benchmarks the bot "should beat":
  - BTC buy-and-hold.
  - A 50/50 BTC/ETH buy-and-hold.
  - A simple Setup A at a matched vol target. Compare at the same vol, not by raw return.

### Gaps
- No source quantified the diversification benefit (correlation) between crypto TS trend and XS momentum post-2022.
- No independent verification of the OI crowding overlay's out-of-sample value.

## 5. Pitfalls: overfitting, multiple testing, survivorship; walk-forward and minimum standards

### Takeaway
With small samples (2022–2026 is about 4–5 years), many parameter trials, and a churning alt universe, selection bias dominates. Log every trial, compute the Deflated Sharpe Ratio and/or PBO, use point-in-time universes including delisted coins, pre-register lookbacks, and walk forward. Even well-built strategies have wide Sharpe confidence intervals: one practitioner's 2022+ 90% CI is [0.22, 1.68].

### Cited Findings
- Bailey & López de Prado, "The Deflated Sharpe Ratio" (*Journal of Portfolio Management*, 2014): corrects for selection bias under multiple testing and for non-normal returns. It takes as inputs the number of trials, the variance of trial Sharpes, skewness, kurtosis and sample length, so every trial must be recorded — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551); [Wikipedia](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio); [quantstrat deflatedSharpe docs](https://www.rdocumentation.org/packages/quantstrat/versions/0.16.7/topics/deflatedSharpe)
- Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting": estimates PBO via combinatorially symmetric cross-validation (CSCV). It argues standard hold-out methods are unreliable for investment backtests — [SSRN 2326253](https://papers.ssrn.com/abstract=2326253)
- Illustration: with about 200 trials, the expected best Sharpe on pure noise is comfortably above 1 — [Quinfer course chapter](https://quinfer.github.io/financial-data-science/chapters/10_backtesting_production_ml.html)
- Survivorship and illiquidity: foundational crypto XS momentum evidence uses 2014–2020 universes with illiquid tails and gross returns — [Arefev SSRN 7404139](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7404139)
- Crypto momentum results can hinge on a single coin — [Grobys et al. 2025](https://link.springer.com/article/10.1007/s11408-025-00474-9)
- Implementation risk is a further, separately quantified source of backtest error — [arXiv 2603.20319](https://arxiv.org/pdf/2603.20319) (title/abstract only)
- Practitioner stress-test protocol: 4x costs, 1–2 day execution lag, 20% financing, block-bootstrap Sharpe CI, and P(true SR > threshold) — [GitHub 0x-boss](https://github.com/0x-boss/quant_crypto_strategy)
- Andreev & Howden fix the lookback in advance of a walk-forward test. That is a good pre-registration example — [SSRN 7115459](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7115459)

### Inferences
Recommended minimum standards for this bot:
- **Pre-register and record.**
  - Pre-register a small grid (e.g. lookbacks {20, 30, 60, 120} and vol targets {20%, 30%}).
  - Record every run, then report the DSR using the total trial count.
- **Walk-forward.**
  - Anchored or rolling, e.g. a 2-year train and 6-month test, stepped every 6 months.
  - Report the concatenated out-of-sample curve only.
  - For a single fixed rule with no fitting, a 2022+ "holdout" is the honest test.
- **Point-in-time universe.**
  - Select alts by trailing volume as of each rebalance date, including perps that were later delisted.
  - Hyperliquid's own listing history is short (perps launched 2023), so longer backtests need Binance/Bybit perp data as a proxy.
- **Model costs and funding.**
  - Taker fee + half-spread + impact, plus hourly funding paid/received.
  - Stress costs at 2–4x.
  - Add 1-bar execution lag.
- **Acceptance bar (my suggestion).**
  - DSR > 0.95 (i.e. 95% confidence the Sharpe beats the multiple-testing-adjusted null).
  - Positive in at least about 2/3 of walk-forward folds.
  - Survives 2x costs.
  - Beats Setup A at matched vol.
  - Paper-trade for at least 3–6 months before trusting it, while noting this is statistically weak evidence on its own.

### Gaps
- PBO acceptance thresholds (e.g. "PBO < 0.05") were cited only by a course resource. I did not confirm them in the original paper.

## 6. Hyperliquid practicalities: fees, funding, history, market count

### Takeaway
Base perp fees are 4.5 bp taker / 1.5 bp maker. They fall with 14-day volume (to 2.4 bp taker / 0 maker above $7B) and with HYPE staking (5–40% off). A small bot will sit at tier 0. Funding is paid hourly at 1/8 of an 8-hour rate, capped at 4%/hour, with a baseline interest component of 0.01% per 8 hours (about 11% APR that longs pay when the premium is zero). `candleSnapshot` returns at most 5,000 candles per request. Whether that is also a retention limit is disputed, so plan to use external data for long backtests. Hyperliquid lists hundreds of markets, but liquidity is concentrated in BTC, ETH, HYPE and SOL.

### Cited Findings
- **Base fees.** Perps 0.045% taker / 0.015% maker; spot 0.07% / 0.04% — [Dwellir](https://www.dwellir.com/blog/hyperliquid-fees-explained); [cipher-intelligence](https://cipher-intelligence.io/blog/hyperliquid-fees/); [Hyperdash](https://hyperdash.com/learn/understanding-hyperliquids-fee-structure-and-how-to-reduce-your-costs). These are third-party sources; the official page was unreachable.
- **Volume tiers.**
  - Fee tier is based on 14-day weighted volume = 14d perps volume + 2 × 14d spot volume — [Hyperliquid docs (snippet)](https://hyperliquid.gitbook.io/Hyperliquid-docs/trading/fees)
  - Seven tiers. The top tier (>$7B) is 0.024% taker / 0% maker, and some sources mention maker rebates up to -0.003%. Third-party tables conflict: eco.com lists $5B+ at 0.022% taker — [Dwellir](https://www.dwellir.com/blog/hyperliquid-fees-explained); [eco.com](https://eco.com/support/en/articles/15191998-hyperliquid-fees-explained-maker-taker-funding-and-withdrawal-in-2026)
- **Staking discounts.** HYPE staking gives 5–40% off (Wood to Diamond; Diamond is about 500k+ HYPE). At tier 0, Gold is 0.036% taker and Diamond 0.027% — [totalis.trade](https://www.totalis.trade/blogs/hyperliquid/hyperliquid-fees); [hyperliquidguide](https://hyperliquidguide.com/guides/fees)
- **Referral.** An extra 4% off on the first $25M of volume — [hyperliquidguide](https://hyperliquidguide.com/guides/fees/fees-explained)
- **Funding formula.**
  - F = average premium index + clamp(interest rate − premium, −0.05%, +0.05%), computed on an 8-hour basis and paid hourly at 1/8.
  - Premium is sampled every 5 seconds.
  - Cap is 4%/hour, the same for all assets.
  - Notional is computed at the spot oracle price — [Hyperliquid funding docs (snippet)](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)
  - Interest component is 0.01% per 8 hours, about 0.00125%/hour — [QuickNode](https://www.quicknode.com/blog/hyperliquid-funding-rates); [Dwellir guide](https://www.dwellir.com/guides/hyperliquid-funding-rates)
  - Impact notional is reportedly 20,000 USDC for BTC/ETH and 6,000 USDC for others — [community docs](https://hyperliquid-co.gitbook.io/community-docs/architecture/hypercore/dex/clearinghouse/funding) (unconfirmed)
- **candleSnapshot history.**
  - Chainstack's reference quotes Hyperliquid's own wording that "only the most recent 5000 candles are available" — [Chainstack](https://docs.chainstack.com/reference/hyperliquid-info-candle-snapshot.md)
  - GoldRush says 5,000 is a per-response cap, not a retention limit, and that you page by advancing startTime — [GoldRush](https://goldrush.dev/docs/api-reference/hyperliquid-info/candle-snapshot.md)
  - The eth_defi SDK describes a 5,000-candle response cap requiring pagination — [eth_defi docs](https://web3-ethereum-defi.readthedocs.io/api/hyperliquid/_autosummary_hyperliquid/eth_defi.hyperliquid.api.fetch_candle_snapshot.html)
  - Conflict is unresolved: test empirically. Under the stricter reading, 5,000 bars = about 208 days of 1h, 3.5 days of 1m, or about 13.7 years of 1d (capped by listing date).
- **Market count and liquidity.**
  - CoinGecko snapshots show about 358–359 trading pairs on Hyperliquid (undated) — [CoinGecko](https://coingecko.com/en/exchanges/hyperliquid)
  - One CoinGecko snapshot's OI: BTC about $1.89B, ETH about $1.39B, HYPE about $1.33B, SOL about $0.38B, out of $9.4B total. My arithmetic: BTC about 20%, ETH about 15%, SOL about 4%. Same source; undated.
  - Hyperliquid reached a record 8.3% of global perp OI on 14 June 2026 — [Coinpaprika](https://coinpaprika.com/news/hyperliquid-hits-record-83-share-global/)
  - HIP-3 (builder-deployed) markets, mostly tokenized equities/commodities, hold about $2.5B OI, about 91–94% of it on Trade.xyz — [KuCoin news](https://www.kucoin.com/news/flash/hyperliquid-s-open-interest-surpasses-2-5b-as-tokenized-equities-drive-growth)

### Inferences
- **Cost budget at tier 0, taker.** About 9 bp per round trip plus spread/slippage. A daily-rebalanced trend sleeve with a no-trade band turning over about 10–20x/yr costs roughly 1–2%/yr. A weekly XS book turning over 50–100x/yr costs about 5–10%+/yr, which likely kills it. Use maker (post-only) orders where possible.
- **Funding drag on longs.** With zero premium, the 0.01%/8h baseline costs longs about 11% APR. In bull phases premiums push it higher. This is a structural headwind for long-biased trend on perps relative to spot. Backtests on spot data must subtract historical HL funding (from the fundingHistory info endpoint) or a Binance proxy.
- **Universe.** For an XS sleeve, use maybe 15–25 perps with meaningful depth. Exclude HIP-3 equity/commodity markets unless deliberately included as a diversifying trend universe. Those markets are an interesting extension for multi-asset TSMOM, but their history is short.
- **Data plan.** Pull 1d/4h/1h candles from HL for live signals. For backtests, use Binance USD-M perp klines and funding as a longer-history proxy (2019+). Check basis differences against overlapping HL history.

### Gaps
- Could not read the official Hyperliquid fee table, funding page or info-endpoint docs directly (host blocked). Fee numbers are third-party-consistent, but the top-tier figures conflict.
- No authoritative current count of liquid crypto perps (versus all pairs/HIP-3) on Hyperliquid.
- No source found on typical HL slippage/impact for a given order size per market.
