# Order Flow Signals for Crypto Perps on Hyperliquid (retail latency, after fees)

Research method note: web search only. Direct page fetches to arxiv.org, dspace.cuni.cz, hyperliquid-co.gitbook.io and quantumflow.tech were blocked by the session's network allowlist, so findings below come from search-result abstracts/snippets, not full-text reads. Numbers should be checked against the full papers before being relied on. Evidence grade tags: [PEER] = peer-reviewed journal; [PREPRINT] = arXiv/SSRN, not yet refereed; [THESIS]; [PRACTITIONER/GITHUB]; [VENDOR] = has a commercial interest.

Fee baseline used throughout (Hyperliquid perps, base tier): taker 0.045% = 4.5 bp, maker 0.015% = 1.5 bp per side. Round trip: taker/taker = 9 bp, maker-in/taker-out = 6 bp, maker/maker = 3 bp (spread and slippage on top).

---

## Q1. Order book imbalance / OFI (Cont et al.): predictive horizon, magnitude, survival after Hyperliquid fees

### Takeaway
OFI and top-of-book imbalance reliably explain or predict price changes, but only at horizons of milliseconds to roughly 30 seconds, with edges measured in fractions of a basis point. That is one to two orders of magnitude below a 9 bp taker round trip (or even 3 bp maker/maker). A taker bot at seconds-to-minutes latency should assume no tradable standalone OBI/OFI edge. At best these are filters or execution-timing inputs.

### Cited Findings
- Cont, Kukanov and Stoikov define OFI as net supply/demand change at best bid and ask, using NYSE TAQ data on 50 US stocks. Over short intervals OFI is the main driver of price changes. The relationship is linear, with slope inversely proportional to market depth, and it is stable across time scales and stocks. [PEER, J. Financial Econometrics 12(1):47-88] — [arXiv 1011.6402](https://arxiv.org/abs/1011.6402); [IDEAS/RePEc](https://ideas.repec.org/a/oup/jfinec/v12y2014i1p47-88..html)
- Charles University thesis on BTC/USDT perpetuals tests Level-1 OFI, trade flow imbalance (TFI) and multi-level variants. The imbalances jointly explain about 7.5% of out-of-sample return variation at a 100 ms horizon, and the signal decays rapidly beyond about 30 seconds. [THESIS; snippet only] — [CUNI thesis](https://dspace.cuni.cz/handle/20.500.11956/213492)
- A different Charles University thesis on Binance futures "demonstrates profit potential" but acknowledges that transaction costs, latency and adversarial exploitation are unaddressed limits. [THESIS] — [CUNI pdf](https://dspace.cuni.cz/bitstream/handle/20.500.11956/200516/120505902.pdf?sequence=1)
- Bieganowski and Ślepaczuk (Jan 2026) use 1-second Binance Futures perp order books and trades, 2022 to Oct 2025, for BTC, LTC, ETC, ENJ and ROSE. SHAP analysis shows that a small feature set (OFI, spread, VWAP deviation) drives most short-horizon predictive power, and feature rankings are stable across assets. Horizon-specific magnitudes were not visible in the abstract. [PREPRINT] — [arXiv 2602.00776](https://arxiv.org/abs/2602.00776)
- Chang (SSRN, May 2026), using Binance BTC perp L2 snapshots: recent OFI has predictive information, but it is weaker and less stable than a composite "pressure vs. capacity" measure. [PREPRINT] — [SSRN 6693260](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6693260)
- Open-source BTC/USDT OBI backtest: OBI predicts the mid out of sample, but the edge is about 0.04-0.3 bp, far below Binance futures taker fees of 1.7-5 bp. Every variant loses money after costs, and the author says fees, not the spread, kill it. [PRACTITIONER/GITHUB] — [hpc-lob-imbalance](https://github.com/gianleonardosalvemini-tech/hpc-lob-imbalance)
- Another BTCUSDT OBI project: even with perfect hindsight, 49 of 50 trades were unprofitable after transaction costs. [PRACTITIONER/GITHUB] — [market_microstructure_project](https://github.com/berkant1863-netizen/market_microstructure_project)
- A third OBI project's postmortem: the baseline was unprofitable. It blames transaction costs, too short a prediction horizon, and no filtering. [PRACTITIONER/GITHUB] — [order-book-imbalance](https://github.com/RPala2703/order-book-imbalance)
- Hyperliquid perps base fees: 0.045% taker and 0.015% maker. Taker falls to 0.024% at tier 6, and maker rebates start at tier 4. Volume tiers run on 14-day weighted volume, reported as $5M, $25M, $100M, $500M, $2B and $7B. HYPE staking discounts are reported at 5% (10+ HYPE) up to 40% (500k+). These are third-party summaries, not verified against official docs. [VENDOR/3rd party] — [Dwellir fees explained](https://www.dwellir.com/blog/hyperliquid-fees-explained); [The Defiant](https://thedefiant.io/hyperliquid-rallies-on-tiered-staking-system)

### Inferences
- Magnitude gap: a 0.04-0.3 bp edge (Binance BTC) against a 9 bp taker round trip on Hyperliquid base tier means the signal would need to be 30-200x stronger. Even maker/maker at 3 bp is 10x+ away, and maker fills are adversely selected exactly when imbalance is informative.
- Horizon gap: the decay beyond about 30 s (CUNI thesis) means a bot with 0.2-1 s API round-trip latency (Hyperliquid REST + L1 block time) captures at most the tail of the signal. A 1-5 minute holding period is where retail could operate, and no source found shows standalone OFI predictive power at that horizon after costs.
- Legitimate retail uses: (a) an execution timer, posting a maker order on the side the book favours to reduce adverse fill or opportunity cost; (b) a veto filter on a slower signal (e.g., skip a long entry when 10 s OFI is strongly negative).
- Proposed backtest rule definitions (my construction from the Cont et al. definition; not taken verbatim from a source):
  - Event OFI at update n: e_n = 1{Pb_n >= Pb_{n-1}}·qb_n − 1{Pb_n <= Pb_{n-1}}·qb_{n-1} − 1{Pa_n <= Pa_{n-1}}·qa_n + 1{Pa_n >= Pa_{n-1}}·qa_{n-1}. OFI over a window = Σ e_n. Normalise by average top-of-book depth over the window (the Cont slope is ~1/depth).
  - Depth imbalance (top N levels, N = 5 or 10, from l2Book): OBI_N = (ΣbidSz − ΣaskSz)/(ΣbidSz + ΣaskSz) in [−1, 1].
  - Test rule A (taker, expected to fail): if z-score(OFI_10s, rolling 1h) > 2 and OBI_5 > 0.3, buy at market; exit after H ∈ {10 s, 30 s, 60 s, 300 s} or a 2x fee stop. Report gross bp per trade, then net at 9 bp. The kill criterion is gross mean < 12 bp.
  - Test rule B (maker-timed): post a bid at best bid only when OBI_5 > 0.3. Cancel if not filled within 5 s. Measure the 10 s/60 s mark-out of fills against 1.5 bp maker cost. This quantifies adverse selection rather than alpha.
  - Use as a filter: run the base strategy (e.g., funding or trend) with and without the OFI veto and compare net Sharpe.

### Gaps
- No source found measures OBI/OFI predictive power on Hyperliquid's own book specifically (L1 block-time batching may change dynamics vs. Binance).
- R² by horizon for Cont et al. and the multi-level OFI follow-ups (Xu et al., Kolm et al. deep OFI) could not be retrieved. arXiv was blocked and the search did not surface Kolm.
- Typical Hyperliquid BTC/ETH quoted spread in bp was not sourced. It needs to be measured from the l2Book feed.

---

## Q2. CVD, aggressive/large taker prints ("whale prints"), VPIN: evidence in crypto

### Takeaway
Evidence that CVD or taker imbalance predicts continuation at retail horizons is weak. The best recent study finds short-horizon taker-imbalance-driven moves tend to mean-revert, and the imbalance adds little beyond price itself. VPIN has peer-reviewed support as a predictor of Bitcoin jump size and volatility, not direction, so it is a risk or regime filter, not an entry signal.

### Cited Findings
- An arXiv paper (2608.21888) on short-horizon mean reversion builds a per-bar taker imbalance (taker-buy volume / total) from Binance klines. Reversals concentrate after flow-driven moves, with a dose-response across imbalance quintiles at 15-minute bars; flow-opposed bars behave like a coin flip. The authors say the imbalance is "informationally redundant with the price path it helped create." The result replicates with Binance USDT-M perp depth snapshots. [PREPRINT; snippet only] — [arXiv 2608.21888](https://arxiv.org/pdf/2608.21888)
- Kitvanitphasu et al. (2026, Research in International Business and Finance vol. 81): in high-frequency Bitcoin data with a VAR, VPIN significantly predicts future price jumps (two lags) and correlates with jump size. Jumps do not drive VPIN. The effect is asymmetric: VPIN Granger-causes positive jumps but not negative ones. [PEER] — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0275531925004192); [IDEAS](https://ideas.repec.org/a/eee/riibaf/v81y2026ics0275531925004192.html)
- Easley, López de Prado and O'Hara: high VPIN signals risk of large subsequent moves via toxicity's effect on liquidity provision, but VPIN is not directional. [PEER/working paper, equities] — [NYU Stern pdf](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf)
- A 2026 COVID-era Bitcoin study (J. Risk Financial Mgmt 19(1):59) also reports that toxicity predicts future price jumps and correlates with jump size. [PEER] — [MDPI](https://www.mdpi.com/1911-8074/19/1/59)
- Skvorcov (SSRN): LightGBM on one day of Binance BTCUSDT perp L2 data, with OFI among four features, flags toxic trades at AUC-ROC 0.66. One day is a very small sample. [PREPRINT] — [SSRN 7704859](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7704859)
- Rajendran and Singaravelu (SSRN, Mar 2026): order-book and trade-flow signals give an adverse-selection risk-ranking signal for perps, which the authors explicitly say is not a measure of private information. [PREPRINT] — [SSRN 6344338](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6344338)
- He, Manela, Ross and von Wachter: Binance perp taker order imbalance responds to futures-spot deviations (a higher annualized premium lowers taker imbalance). Flow follows basis, rather than the reverse. [PREPRINT, widely cited] — [arXiv 2212.06888](https://arxiv.org/abs/2212.06888)
- Practitioner and vendor CVD content (divergence rules, footprint charts) asserts directional value without out-of-sample tests. [VENDOR] — [CoinGlass CVD](https://www.coinglass.com/cvd/BTC); [anomiq blog](https://anomiq.io/blog/crypto-order-flow-trading/)
- I found no peer-reviewed study testing CVD continuation on Binance data. The closest evidence is the reversal paper above. — (search gap noted in [arXiv 2608.21888 search](https://arxiv.org/pdf/2608.21888))

### Inferences
- The only flow-based directional hypothesis with recent supporting evidence at a retail-feasible horizon (15 min) is fading extreme taker-imbalance bars (reversal), not following them. Whether reversal magnitude exceeds 6-9 bp per round trip is unknown and is the first thing to test.
- VPIN is best used to cut size or stand aside before likely jumps, or to widen stops, not to choose direction.
- Proposed backtest rules (my construction):
  - CVD bar: from the Hyperliquid trades stream, delta_t = Σ size·(+1 if side=="B" else −1) over the bar (side "B" = taker buy). CVD = cumulative sum; imbalance ratio IR_t = delta_t / Σ size ∈ [−1, 1].
  - Rule C (flow-reversal, 15 m): if IR_t is in the top decile of the rolling 30-day distribution and the bar return is in the same direction and > 1.5x ATR-15m, enter opposite at next bar open (taker), hold 1-4 bars. Compare gross mean against a 9 bp + spread hurdle. Mirror the rule for the bottom decile.
  - Rule D (whale print momentum, expected weak): a trade (or same-hash aggregate) with notional > p99.9 of the rolling 7-day trade-size distribution. Measure mean signed mark-outs at 10 s, 60 s, 5 m and 15 m in the print direction. Trade it only if the 5 m mark-out exceeds 12 bp on out-of-sample months.
  - VPIN filter: volume buckets V = daily volume/50, bulk-volume classification or (on Hyperliquid) exact aggressor side; VPIN = mean |Vbuy − Vsell|/V over the last 50 buckets. Stand aside or halve size when VPIN > its rolling 90th percentile.

### Gaps
- No quantified post-fee results for CVD/whale-print strategies from a credible source were found.
- Full-text numbers (effect sizes in bp) for the reversal paper and the VPIN paper were not accessible.

---

## Q3. Hyperliquid-specific: wallet transparency, following large wallets, copy-trading results

### Takeaway
Hyperliquid exposes wallet addresses on every trade, and per-wallet data is queryable, so large-trader flow is visible to everyone. The best available evidence, though from vendors and preprints rather than peer review, says that blindly following whales or leaderboard wallets does not pay after fees. The one positive result is a small, short simulation. Address-level data is academically valuable (identity-based adverse selection studies exist), but any retail edge would have to come from a skill-filtered, out-of-sample-validated subset of wallets.

### Cited Findings
- The trades WebSocket stream includes a `users` field: a two-element array of buyer and seller wallet addresses. The subscription accepts an optional `user` filter, and `side` "A"/"B" marks taker sell or buy. [3rd-party docs] — [Dwellir trades stream](https://www.dwellir.com/docs/hyperliquid/trades)
- QuickNode's dataset docs report each trade as two records (buy and sell side) sharing a trade ID and hash, with a `crossed` flag for taker (true) or maker (false). The payload layout differs from Dwellir's description, so check official docs. [3rd-party docs] — [QuickNode trades dataset](https://www.quicknode.com/docs/hyperliquid/datasets/trades)
- Barone and Lillo (arXiv 2606.15715, Jun 2026, revised Nov 2026; also SSRN) use address-level data on all 201 Hyperliquid perps, 28 Jul 2025 to 23 Mar 2026. They compare 4.3M reconstructed hidden metaorders with 465k visible native TWAPs. Visible TWAPs have lower execution cost and permanent impact, and displayed depth rises and leans toward absorbing them. Hidden orders trading alongside same-direction visible TWAPs pay higher permanent costs. The HLP vault's two strategies alone originate 16% of hidden metaorders. [PREPRINT] — [arXiv 2606.15715](https://arxiv.org/abs/2606.15715); [SSRN 6944480](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6944480); [Crypto Times coverage](https://www.cryptotimes.io/2026/08/19/hyperliquid-study-finds-visible-twaps-drew-more-market-liquidity/)
- "Public Trader Identity: Adverse Selection and Return Predictability" (arXiv 2608.04373) appears to test whether persistent wallet identifiers carry information, using per-address post-trade mark-outs and out-of-sample return prediction. It cites Hyperliquid work. Its findings could not be read (abstract not retrieved). [PREPRINT] — [arXiv 2608.04373](https://arxiv.org/pdf/2608.04373); [IDEAS](https://ideas.repec.org/p/arx/papers/2608.04373.html)
- QuantumFlow says it tracked about 1M Hyperliquid wallets. A simulated monthly copy of the top-100 leaderboard wallets lost 13.6% after modeled fees over 14 months. Whale positioning and large new positions showed no predictive edge for price. Consistently profitable wallets have a higher next-month hit rate but no money edge. [VENDOR, methodology not verified; page fetch blocked] — [QuantumFlow](https://quantumflow.tech/learn/hyperliquid-whale-tracking/)
- A Medium write-up simulating whale copying reports about +11% over about 2.5 months copying wallets with ≥$5M balances, while copying every trade >$10k was slightly negative. Single short window, unverified author. [ANECDOTE] — [Medium](https://medium.com/@gwrx2005/combining-simulation-and-machine-learning-analysis-of-whale-trading-on-hyperliquid-93f10d96941b)
- Vendors argue wallet size is a poor filter (large balances can coexist with deep lifetime losses) and recommend ranking by realized PnL. Perpex aggregate: the bottom 99% of wallets lost about $4.5B and the top 0.1% made about $3.6B. [VENDOR] — [CoinMarketMan](https://coinmarketman.com/blog/stop-copy-trading-whales-follow-winners-instead--en/); [Perpex](https://perpex.co/copy-trading)
- A vendor replay of one wallet found copy delay mainly widened outcome variance rather than adding a steady cost, because that wallet had no short-term edge. Small copy fractions also skip orders below Hyperliquid's minimum size. [VENDOR] — [0xArchive whale tracker](https://0xarchive.io/resources/market-data-guides/hyperliquid-whale-tracker)

### Inferences
- Because the data is public, any naive "whale is buying" signal is visible to every bot and to the market makers quoting against it. Barone and Lillo's finding that depth leans toward visible TWAPs suggests the market already prices visible large flow.
- A defensible retail test is wallet-skill mark-outs, not size: (1) from historical trades with `users`, compute per-address mean signed mark-out at 1 m, 5 m and 1 h for taker trades over a formation window (e.g., 60 days); (2) select addresses with significant positive mark-out (t > 3, ≥200 trades, deflated for multiple testing across thousands of wallets); (3) in a holdout window, when a selected address takes ≥ X notional, enter in the same direction after a realistic delay (1-3 s) and hold for the horizon where its mark-out peaked; (4) net out 9 bp. QuantumFlow's "higher hit rate but no money edge" suggests the edge may be too small after fees and delay. Treat this as a hypothesis with a low prior.
- Exclude HLP/vault and known market-maker addresses: they generate large volume (16% of hidden metaorders from HLP alone) that is inventory management, not directional information.

### Gaps
- No peer-reviewed study of copy-trading Hyperliquid wallets was found. The strongest negative (QuantumFlow) is a vendor page I could not read in full.
- Whether `clearinghouseState` (per-wallet positions) can be queried for arbitrary addresses was not confirmed in this search. Vendor whale trackers imply it can, but no primary-doc citation was obtained.
- Findings of arXiv 2608.04373 remain unread.

---

## Q4. Historical data: Hyperliquid API, S3 archive, third parties, costs

### Takeaway
Free official sources are thin for microstructure backtests: the REST API gives only current L2 snapshots and the last 5,000 candles. The official S3 archive has 0.5 s l2Book snapshots (requester pays) but has historically lagged and is documented to April 2025. Tick-level trades with addresses and full incremental books are best obtained by recording your own WebSocket feed now, or from Tardis.dev (Hyperliquid coverage since 2024-10-29; pricing not verified). For a paper-trading bot, start recording l2Book and trades immediately.

### Cited Findings
- Rate limit: 1,200 REST weight per minute per IP, shared across /info and /exchange. l2Book has weight 2. candleSnapshot adds weight per 60 items returned. [Official docs, via search] — [Hyperliquid rate limits](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/rate-limits-and-user-limits)
- l2Book returns the current book, up to 20 levels per side, with optional nSigFigs aggregation. No history. [3rd party] — [hyperdash API explainer](https://hyperdash.com/blog/hyperliquid-api-explained); [hyprswarm guide](https://hyprswarm.com/blog/hyperliquid-api-guide/)
- candleSnapshot serves only the most recent 5,000 bars (about 3.5 days at 1 m). A full 5,000-candle call costs about 103 weight. [3rd party] — [Dwellir backtesting data](https://www.dwellir.com/blog/hyperliquid-historical-data-for-backtesting); [hydromancer candles](https://hydromancer.xyz/blog/hyperliquid-candles)
- userFills/userFillsByTime: about 2,000 per response and only the 10,000 most recent fills per wallet. Sources conflict on the exact caps. [3rd party] — [hyperfolio guide](https://www.hyperfolio.fun/en/blog/hyperliquid-historical-data-guide); [totalis guide](https://www.totalis.trade/blogs/hyperliquid/hyperliquid-api)
- S3 archive: `s3://hyperliquid-archive/market_data/<YYYYMMDD>/<hour>/l2Book/<COIN>.lz4`, snapshots twice per second, LZ4-compressed JSON, accessed with `aws s3 ... --request-payer requester`. Documented coverage runs from 2023 to 13 Apr 2025 (as of 15 Apr 2025), "updated monthly". The page is likely stale, so list the bucket to confirm current coverage. [Community docs] — [Hyperliquid community docs: Historical Data](https://hyperliquid-co.gitbook.io/community-docs/guide/builder-guide/historical-data)
- Requester-pays means the downloader pays request and data-transfer charges, and the owner pays storage. [AWS] — [AWS requester pays](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RequesterPaysExamples.html); [hypernode research/data](https://hypernode-docs.polynode.dev/research/data)
- Tardis.dev Hyperliquid coverage starts 2024-10-29. HIP-3 builder perps use `<dex>:<coin>` symbols (from 2025-12-02), and spot uses `@<index>`. First-of-month CSV samples (e.g., `incremental_book_L2` and `trades` for BTC on 2024-12-01) download free without an API key. [Vendor docs] — [Tardis Hyperliquid](https://docs.tardis.dev/historical-data-details/hyperliquid)
- Other sources: QuickNode Hyperliquid datasets (BOOK_UPDATES, TRADES streams via gRPC/WebSocket) [Vendor] — [QuickNode datasets](https://www.quicknode.com/docs/hyperliquid/datasets); 0xArchive historical data guide [Vendor] — [0xArchive](https://0xarchive.io/resources/market-data-guides/hyperliquid-historical-data); CoinGlass footprint and CVD dashboards (aggregated, not tick-level) [Vendor] — [CoinGlass footprint](https://www.coinglass.com/footprint/BTC).

### Inferences
- Polling l2Book for 10 coins at 1 Hz costs 20 weight/s = 1,200/min, the entire budget. Use WebSocket `l2Book` and `trades` subscriptions for recording, not REST polling.
- Minimum viable dataset for the rules above: self-recorded WebSocket trades (with `users`) plus l2Book for BTC, ETH and 3-5 liquid alts, at least 4-8 weeks before trusting any result. Supplement with S3 l2Book snapshots for longer OBI-only tests, and Tardis free first-of-month days for sanity checks.
- The S3 snapshots at 0.5 s are adequate for depth-imbalance (OBI_N) studies but not exact event-level OFI. Event OFI needs incremental updates (Tardis `incremental_book_L2` or your own recorder).

### Gaps
- Tardis.dev, Kaiko and CoinGlass API prices were not found in search results. Check the vendor pricing pages directly.
- Current (Dec 2026) end date of the S3 archive, and whether it includes trades/fills with addresses, was not confirmed.

---

## Q5. Academic papers, practitioner write-ups, and failure reports (summary of evidence quality)

### Takeaway
Peer-reviewed evidence supports (a) OFI as the main contemporaneous driver of short-interval price changes (Cont et al., equities) and (b) VPIN as a predictor of Bitcoin jump size. Everything on crypto OFI predictability, flow reversal and Hyperliquid wallet behaviour is preprint, thesis or vendor material. Every practitioner backtest found on OBI after costs reports failure. No credible source shows a retail-latency taker order flow strategy profitable after fees.

### Cited Findings
- Peer-reviewed: Cont, Kukanov and Stoikov (JFEc 2014) — [IDEAS](https://ideas.repec.org/a/oup/jfinec/v12y2014i1p47-88..html); Kitvanitphasu et al. VPIN and Bitcoin jumps (RIBAF 2026) — [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0275531925004192); Bitcoin informed trading during COVID (JRFM 2026) — [MDPI](https://www.mdpi.com/1911-8074/19/1/59).
- Preprints: Bieganowski and Ślepaczuk 2026 — [arXiv 2602.00776](https://arxiv.org/abs/2602.00776); flow-driven reversal — [arXiv 2608.21888](https://arxiv.org/pdf/2608.21888); Barone and Lillo, Hyperliquid — [arXiv 2606.15715](https://arxiv.org/abs/2606.15715); Public Trader Identity — [arXiv 2608.04373](https://arxiv.org/pdf/2608.04373); Chang — [SSRN 6693260](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6693260); Skvorcov — [SSRN 7704859](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7704859); a periodic "quarter-hour effect" in crypto futures (possible related calendar or flow effect, not read) — [arXiv 2607.09426](https://arxiv.org/pdf/2607.09426).
- A study on fee structure and order flow informativeness in crypto exists (not read). — [ResearchGate](https://www.researchgate.net/publication/404908318_Fee_Structure_and_Order_Flow_Informativeness_in_the_Cryptocurrency_Market)
- Failure reports (all OBI, BTC/USDT): [hpc-lob-imbalance](https://github.com/gianleonardosalvemini-tech/hpc-lob-imbalance) (edge 0.04-0.3 bp vs 1.7-5 bp fees); [market_microstructure_project](https://github.com/berkant1863-netizen/market_microstructure_project) (49/50 trades unprofitable after costs even with hindsight); [order-book-imbalance](https://github.com/RPala2703/order-book-imbalance) (baseline unprofitable).
- Whale-copy failure report: top-100 leaderboard copy at −13.6% over 14 months after fees [VENDOR] — [QuantumFlow](https://quantumflow.tech/learn/hyperliquid-whale-tracking/).

### Inferences
- Candidate setups for paper trading, ranked by prior plausibility (my assessment; none has a proven post-fee edge):
  1. Flow-reversal fade on 15 m taker-imbalance extremes (Rule C): has a recent preprint mechanism at a feasible horizon. Main risk: gross reversal < 9 bp.
  2. Skill-filtered wallet following via mark-outs (Q3 procedure): unique to Hyperliquid's transparency. Low prior given the vendor evidence; needs strict multiple-testing control.
  3. OFI/OBI as maker-entry timer or veto filter on a slower strategy (Rule B and filter): cannot stand alone, but may cut execution cost by 1-3 bp per trade.
  4. VPIN regime filter (stand aside or cut size): risk management, not alpha.
  5. Standalone taker OBI/OFI scalping (Rule A): include only as a negative control. Expect failure, per every source found.
- Backtest hygiene for all of them: charge 4.5 bp per taker side and 1.5 bp per maker side plus half-spread, model 0.5-2 s latency, use out-of-sample months, and for maker fills require price to trade through the quote (not just touch it) to avoid optimistic fill bias.

### Gaps
- No Hyperliquid-specific peer-reviewed microstructure predictability study was found.
- Kaiko/Tardis-based academic replications of OFI on BitMEX/Binance with explicit horizon tables could not be accessed (arXiv blocked).
