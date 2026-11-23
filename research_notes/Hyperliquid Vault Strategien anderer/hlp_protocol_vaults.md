# HLP (Hyperliquidity Provider) and protocol-level vaults as a money-making option

Research date: 2026-11-23. "API" below means the public Hyperliquid info endpoint (`POST https://api.hyperliquid.xyz/info`, `{"type":"vaultDetails","vaultAddress":"0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"}`), queried 2026-11-23. The yearly figures computed from it are my own calculations (method in the Inferences of section 2).

## 1. How does HLP make money, and what are the fees, lockup and caps?

### Takeaway
HLP is a community-owned vault. It runs several market-making strategies, acts as the backstop liquidator, lends USDC in Earn, and receives part of the protocol's trading fees. It charges no fee and no profit share (API: `leaderCommission = 0.0`). Deposits are locked for 4 days from your most recent deposit. User vaults, by comparison, pay their leader a 10% profit share. I found no documented deposit cap for HLP today.

### Cited Findings
- Official docs: HLP "provides liquidity through multiple market making strategies, performs liquidations, supplies USDC in Earn, and accrues a portion of trading fees". It is "fully community-owned" and depositors share its PnL — [Hyperliquid docs: Protocol vaults](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/protocol-vaults)
- Lockup: 4 days from the most recent deposit. The docs' example: a deposit on Sep 14 08:00 can be withdrawn on Sep 18 08:00 — [Hyperliquid docs: Protocol vaults](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/protocol-vaults)
- Fees: "fees are entirely directed to the community (HLP, the assistance fund, and deployers)". The docs give no fixed percentage for HLP. The Assistance Fund converts fees to HYPE, and that HYPE is burned. Spot and HIP-3 deployers can keep up to 50% of the fees their assets generate — [Hyperliquid docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)
- API (2026-11-23): `leaderCommission: 0.0`, `leaderFraction: 0.0025` (the leader holds about 0.25%), `apr: 0.168` (16.8%), `allowDeposits: true`, `isClosed: false`. Description: "provides liquidity … through multiple market making strategies, performs liquidations, and accrues platform fees" — Hyperliquid API (vaultDetails)
- HLP is a parent vault with 7 child vaults. API snapshot 2026-11-23 (allTime PnL is the API's figure for each child):
  - HLP Strategy X: about $100.9M account value, about $0.9M allTime PnL, APR 3.7%
  - HLP Liquidator 2: $30.0M, +$32.8M, APR 79.8%
  - HLP Liquidator: $1.0M, +$43.5M
  - HLP Strategy A: $3.2M, +$4.4M
  - HLP Strategy B: $3.0M, -$4.6M
  - HLP Liquidator 3: $1.0M, -$1.1M
  - HLP Liquidator 4: $1.0M, +$0.8M
  - Source: Hyperliquid API (vaultDetails per child address)
- CoinGecko (data as of 2026-06-30): there is "no performance fee", and profits and losses flow entirely to depositors. Its income sources are market-making spreads, funding capture and backstop liquidations — [CoinGecko: HLP vault analysis](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- User (leader) vaults: the leader gets a 10% profit share and must keep at least 5% of the vault. Creating a vault costs 10k USDC. On withdrawal, margin-using open orders are cancelled first; if margin is still short, 20% of positions are closed, repeatedly, until the withdrawal can be paid — [Hyperliquid docs: For vault leaders](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders)
- Conflicting source: Finestel says HLP's leader receives a 10% share of profits — [Finestel](https://finestel.com/blog/hyperliquid-vaults-explained/). This is contradicted by `leaderCommission = 0` in the API and by [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis) and [Eco](https://eco.com/support/en/articles/15197987-hyperliquid-vault-strategies-2026-hlp-and-user-vaults-explained), which list 0% fee

### Inferences
- Most of HLP's capital (about $101M of about $150M) sits in "Strategy X", whose APR is low (3.7%). Most of the realized PnL came from the liquidator sub-vaults. My reading: Strategy X is likely the low-yield base (market making and/or USDC Earn), and liquidations supply the large one-off gains. Nothing official confirms how Strategy X is used.
- For our bot, the 4-day lockup is shorter than our weekly rebalance cycle, so HLP fits as a weekly holding or as a place to park cash. One deposit blocks only the 4 days after it.

### Gaps
- No official fee share (in percent) that HLP receives today. The docs only name HLP as a recipient.
- No current deposit cap for HLP found in the docs. Historically there may have been caps, but I found no source.
- No official description of what each sub-strategy (A, B, X) does.

## 2. Historical returns, volatility, max drawdown and TVL

### Takeaway
HLP's returns have dropped sharply as it grew:
- 2023: about +83% (on a tiny TVL)
- 2024: about +79%
- 2025: about +19%
- 2026 YTD (to Nov 23): about +10%

The live APR shown on 2026-11-23 is 16.8%. Its worst all-time drawdown is about -5.8% (Nov/Dec 2023). Since 2024 no single sampled interval has lost more than -0.8%. TVL peaked at about $604M (Sep 2025) and is now about $150M, down from about $177M a month ago.

### Cited Findings
- API, allTime history (104 points, about weekly to multi-week spacing). Yearly figures are my own time-weighted calculation:

  | Year | Return | TVL start → end | Peak TVL |
  |---|---|---|---|
  | 2023 (from May) | +83% | about $0 → $11M | $13M |
  | 2024 | +79% | $24M → $356M | $356M |
  | 2025 | +19% | $402M → $355M | $604M |
  | 2026 YTD (to Nov 23) | +9.7% | $301M → $150M | $448M |

  Source: Hyperliquid API
- API: allTime cumulative PnL is +$141.1M (2026-11-23). Current account value is $149.9M. Last 30 days: PnL +$2.23M while account value fell from $177.0M to $149.9M (net outflows). Last 7 days: PnL +$180k — Hyperliquid API
- My own calculation on the API series: max drawdown -5.77%, trough 2023-11-15. Worst sampled intervals:
  - 2023-12-13: -4.4%
  - 2023-07-26: -4.2%
  - 2023-11-01: -4.1%
  - 2025-11-12: -0.80% (POPCAT)
  - 2025-03-12: -0.78% (ETH whale)
  - 2026-04-15: -0.51% (FARTCOIN)

  Source: Hyperliquid API
- A third-party figure of 5.68% max drawdown "as of September 3, 2026" agrees with my calculation — [search summary of datawallet/related](https://www.datawallet.com/crypto/hyperliquid-hlp-explained)
- VaultVision (2026-11-23 10:40 UTC) shows HLP at APR +16.8%, 30-day +1.5%, 90-day +2.5%, max drawdown 0.3%, risk score 12/100 (the lowest of the 22 vaults listed) — [VaultVision drawdown](https://vaultvision.tech/vaults/drawdown). The 0.3% drawdown is much smaller than the all-time -5.8% and probably covers a shorter window.
- CoinGecko (data to 2026-06-30):
  - Cumulative PnL $136.9M since May 2023
  - TVL peaked at $603.9M in Sep 2025 and was about $268.6M in June 2026
  - Over its life, TVL has cycled between about $150M and $600M
  - Two events (2025-10-10 and 2026-01-31) account for about 41% of all-time profit

  Source: [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- Community account: 2025 Q1–Q3 APR was "lower but stable", mostly 0.5–1.5% per month — [HL HUB on X](https://x.com/Hyperliquid_Hub/status/2021021681876402301). This is an opinion or summary, not audited.
- Explainer sites cite roughly 15–30% APR "across most quarterly windows" and 5–12% drawdowns in fast moves. These figures are repeated almost word for word across sites, so they are likely not independent — [Datawallet](https://www.datawallet.com/crypto/hyperliquid-hlp-explained), [Eco](https://eco.com/support/en/articles/15197987-hyperliquid-vault-strategies-2026-hlp-and-user-vaults-explained)
- A Medium risk-return analysis reportedly gives HLP max drawdown -6.6% vs -23% for BTC. This comes from a search snippet; the page itself returned 403 — [Medium, RyskyGeronimo](https://medium.com/@RyskyGeronimo/a-risk-return-analysis-of-hyperliquids-hlp-vault-7c164cd00a0d)

### Inferences
- Method: for each interval I took ΔPnL divided by the account value at the start of the interval, then chained the results. This removes the effect of deposits and withdrawals, but because the API series is coarse, intra-interval drawdowns are understated.
- The returns are "lumpy": a large share comes from rare liquidation events (Oct 10, 2025: about +10%; Jan 31, 2026: about +5.8%). Excluding those, 2026 would have been in the low single digits. Expected return without crash events is therefore well below the displayed APR.
- Returns per dollar are falling as TVL grows (2024 vs 2025), and outflows during 2026 have not visibly pushed returns back up.
- With a drawdown of about 1% or less since 2024 and roughly 10–20% a year, HLP is a low-volatility, "short-tail-risk" product: it makes small, steady gains and occasionally pays out big on liquidations. The underlying risk is a large manipulation or bad-debt event, as JELLY showed.

### Gaps
- No daily HLP series was pulled (the API only gives coarse allTime points), so I computed no Sharpe ratio or daily volatility.
- No DefiLlama, ASXN or Artemis time series retrieved.

## 3. Major incidents and losses, and their effect on HLP

### Takeaway
Every documented loss was under about 1% of TVL. The biggest danger, JELLY in March 2025, was defused by a validator delisting rather than by the market, which makes governance risk part of the profile. HLP's biggest gains came from crashes and liquidation waves. Cumulative PnL never went negative.

### Cited Findings
- **2025-03-12, ETH whale:** a roughly 50x ETH long (reports range from 113k to 175k ETH) withdrew collateral, and HLP took over the liquidation, losing about $4M (about 1% of about $451M TVL). The trader made about $1.8M. Hyperliquid cut max leverage to 40x for BTC and 25x for ETH and said "HLP is not a risk-free strategy" — [The Block](https://www.theblock.co/post/345866/hype-drop-hlp-vault-loss-hyperliquid-whale-liquidation), [The Defiant](https://thedefiant.io/news/defi/whale-s-nine-figure-eth-liquidation-costs-hyperliquid-usd4-million), [crypto.news](https://crypto.news/hyperliquid-will-adjust-leverage-limits-for-btc-and-eth-after-the-recent-50x-eth-liquidation-event/)
- **2025-03-26, JELLYJELLY:** a short squeeze pushed a liquidated short into HLP. Unrealized loss reached about $12M (estimates $12–20M). Validators delisted the contract and settled it at a favourable price, and the Hyper Foundation reimbursed most affected users. Critics included Arthur Hayes ("Let's stop pretending Hyperliquid is decentralized") and Bitget's CEO — [The Block](https://www.theblock.co/news/defi/2025-03-26-hyperliquid-delists-jellyjelly-memecoin-amid-whale-manipulation-fiasco-348314), [Cointelegraph](https://cointelegraph.com/news/timeline-jelly-token-exploit-hyperliquid). According to CoinGecko, the position was ultimately closed at about +$703k profit for HLP — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- **2025-08, XPL pre-market:** a whale-driven squeeze on the XPL pre-market perp, after which Hyperliquid announced new safeguards — [The Block](https://www.theblock.co/amp/post/368486/hyperliquid-new-safeguards-following-whale-driven-xpl-pre-market-liquidations). I found no source quantifying an HLP loss; the losses fell mainly on traders.
- **2025-10-10, market-wide crash:** HLP made about $40–41.5M (about +10% in under 48 hours) as backstop liquidator. Cross-margin ADL (auto-deleveraging) triggered for the first time in over two years — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis), [The Defiant](https://thedefiant.io/newsletter/defi-daily/the-ultimate-10-10-crash-autopsy), [Galaxy Research](https://www.galaxy.com/insights/research/cryptos-flash-crash-liquidation-binance-adl-auto-deleveraging)
- **2025-11-12, POPCAT:** an attacker spread about $3M over 19 wallets to build a roughly $30M long, propped it up with a fake buy wall of about $20M, then pulled the wall. HLP took about $4.9M of bad debt (under 1% of TVL). Deposits and withdrawals were briefly paused (the Arbitrum bridge) — [The Block](https://www.theblock.co/news/defi/2025-11-12-hyperliquid-pauses-deposits-withdrawals-popcat-trading-scheme-speculation-378606), [Cointelegraph](https://cointelegraph.com/news/hyperliquid-hlp-popcat-attack-3m-wipeout), [The Defiant](https://thedefiant.io/large-popcat-trades-result-in-usd5-million-loss-for-hyperliquid-vault)
- **2026-01-31, ETH long liquidation (Garrett Jin):** about +$15M for HLP (+5.8% from a single event) — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- **2026-04, FARTCOIN:** an attacker built a roughly $15M long across 4 wallets, and HLP lost about $1.2–1.5M — [Phemex](https://phemex.com/news/article/hyperliquid-hlp-incurs-12m-loss-from-fartcoin-position-manipulation-71932), [smartcontractshacking](https://smartcontractshacking.com/hacks/hyperliquid-hack-2026) (secondary sources, no official post-mortem). The API shows -0.51% for the interval ending 2026-04-15 — Hyperliquid API
- The API shows the incidents as dips of -0.80% (2025-11-12) and -0.78% (2025-03-12) at interval level — Hyperliquid API

### Inferences
- The pattern is that attackers repeatedly target thin altcoin perps where HLP inherits the liquidation: ETH, JELLY, POPCAT, FARTCOIN. Each time, the protocol responded with parameter changes (leverage, OI caps) or governance (delisting). On HLP, the risk is protocol design and governance, not the skill of a trader.
- The asymmetry so far has been positive: market-wide liquidation waves bring large gains, and targeted manipulations bring small losses. That can flip if a JELLY-style case is ever allowed to settle at market price.

### Gaps
- No official Hyperliquid post-mortem for FARTCOIN 2026.
- No reliably sourced events after April 2026 found. The API shows no interval worse than -0.51% in 2026.

## 4. HLP vs user (leader) vaults: risk-adjusted comparison

### Takeaway
On 2026-11-23, HLP has the lowest risk and drawdown in VaultVision's list of 22 vaults while placing 7th by APR. The median vault in that list has a negative APR (about -4.9%) and about 13% max drawdown. I found no rigorous published study of median or survivorship-adjusted returns for user vaults.

### Cited Findings
- VaultVision (2026-11-23):
  - HLP: APR 16.8% (7th of 22), max drawdown 0.3%, risk 12/100 (lowest), TVL $149.9M (about 77% of the $193.4M listed)
  - Median of the list: APR about -4.9% and max drawdown about 13.3% (both computed by the fetch tool from the table); median risk score 58/100

  Source: [VaultVision](https://vaultvision.tech/vaults/drawdown)
- Growi.fi analysis: Growi HF has the highest Sharpe ratio, and "several strong vaults" are competitive. No median figures — [Deepnote / Growi.fi](https://deepnote.com/app/growifi/Analysis-of-HyperLiquid-Vaults-by-Growifi-team-068ab19f-5133-4a52-89c1-e42ecc39f1f7)
- Chaos Labs: even vaults with strong long-term performance can spend months underwater depending on entry timing (opinion and analysis) — [Chaos Labs](https://chaoslabs.xyz/posts/yield-as-a-risk-signal-part-ii)
- User vaults pay 10% of profits to the leader, and the leader keeps at least 5% of the vault. HLP has 0% fee and a 4-day lockup — [Hyperliquid docs](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders); Hyperliquid API

### Inferences (opinion)
- For our bot (top 4 of about 14 filtered user vaults, weekly), HLP is the natural benchmark. A user-vault portfolio should beat HLP by enough to justify about 13% median drawdown and the 10% profit share, measured weekly and net of fees. If the bot does not do so after drawdown, HLP-only is the better choice.
- Cash parking: when fewer than 4 vaults pass the filter, put the free slots in HLP instead of USDC. Effect: lower volatility, about 10–17% p.a., and a 4-day lockup that fits the weekly cycle.
- Core holding: a fixed share (e.g., 25–50%) in HLP would smooth the curve and lower total drawdown. The concentration risk is that HLP's tail risk (manipulation, governance) correlates with the whole Hyperliquid platform, the same as for every user vault. HLP does not diversify against platform risk.
- Add HLP to the paper-trading backtest as a 5th candidate or a separate benchmark series, using the same API data (`vaultDetails`, address `0xdfc2…f303`). Do not rely on the displayed APR alone, because event gains distort it.

### Gaps
- No survivorship-bias-free study (including closed vaults) of median user-vault returns found.
- I did not run a direct Sharpe comparison of HLP against our 14 filtered vaults. It can be calculated with the bot's own data.

## 5. Other protocol and ecosystem vaults on Hyperliquid and HyperEVM

### Takeaway
Besides HLP, the only protocol vaults are HLP's own child vaults (Strategy A, B and X, and Liquidator 1–4). These are not separate products for depositors. On HyperEVM there are lending and curator vaults (Felix/Morpho, HyperLend, Hyperbeat, Harmonix). They are young, with 0.5–8% USDC yields and no multi-year track record.

### Cited Findings
- HLP has 7 child vaults (Strategy A, B, X; Liquidator, Liquidator 2, 3, 4) that report under the parent — Hyperliquid API (`relationship.type = parent`)
- Felix: launched April 2025, Morpho-based vaults. Its USDC vault showed about 7.9% 24-hour APY. Returns follow utilization and borrower demand — [Harvest](https://www.harvest.finance/usdc-morpho-felix-hyperevm), [Morpho forum](https://forum.morpho.org/t/introducing-felix-vaults/2047), [Messari](https://messari.io/report/felix-and-hyperlend-hyperliquid-lending-ecosystem)
- Hyperbeat: 3 vaults, about $27.6M TVL, USDC Midas vault about 2.3% APY. Another source gives conflicting figures ($3.3M, 0.12%) — [Trading Strategy](https://tradingstrategy.ai/vaults/curators/hyperbeat), [Stakingrewards](https://www.stakingrewards.com/defi/0x057ced81348d57aad579a672d521d7b4396e8a61)
- HyperLend: described as the largest lending protocol on HyperEVM, built on Aave's codebase — [perp.wiki](https://perp.wiki/compare/hyperbeat-vs-hyperlend)
- Harvest tracks 7 HyperEVM strategies with 24-hour APYs from 0.57% to 8.04% (median 5.59%) — [Harvest](https://harvest.finance/hyperevm)

### Inferences
- None of the HyperEVM vaults is a realistic HLP alternative for our purpose. They are lending yields (lower, utilization-driven) with additional smart-contract and bridge risk, and they cannot be represented in the bot's vault universe on HyperCore.
- The USDC "Earn" lending that HLP itself supplies to is the closest thing to a risk-free parking rate on HyperCore. I did not research its rate.

### Gaps
- No reliable multi-year return history for any HyperEVM vault.
- I did not check the current HyperCore "Earn" USDC rate.
