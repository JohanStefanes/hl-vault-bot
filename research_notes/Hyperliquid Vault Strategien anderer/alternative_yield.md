# Alternative yield on Hyperliquid (besides picking user vaults)

Research date: 2026-11-23. Rates move fast; every number carries its own date. Many figures come from vendor or marketing pages and are flagged as such.

## 1. Funding-rate / basis arbitrage (spot long + perp short, cross-exchange)

### Takeaway
On Hyperliquid, funding has a built-in floor of about 10.95% a year paid to shorts (the 0.01%/8h interest component). In calm markets BTC and HYPE sit right at that floor, and many alts are negative (Nov 22, 2026 snapshot). Realistic gross carry is 10-16% on the hedged notional. Net on total capital is far lower: about 5-7% at 1x after fees, and less at $250 because fees take a bigger share. Funding can flip negative for weeks on alts.

### Cited Findings
- Funding mechanics: F = average premium index + clamp(interest − premium, ±0.05%). The interest component is 0.01% per 8h (0.00125%/h), paid hourly, with a cap of 0.5%/hour. The docs state "11.6% APR to shorts", but 0.00125% × 8760 ≈ 10.95%, so the doc figure looks inconsistent. The doc's worked example (0.95%) also exceeds its stated cap. — [Hyperliquid docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)
- Live snapshot from Nov 22, 2026, Hyperliquid annualized funding: BTC +10.9%, HYPE +10.9%, ETH −7.2%, SOL +1.3%, XRP −1.4%, DOGE −5.9%, BNB −2.2%, ADA −37.6%, LINK +8.7%, NEAR +0.7%. Cross-exchange averages: BTC +9.0%, ETH −1.4%. The +10.9% readings equal the interest-rate floor, meaning premium ≈ 0. — [DeFi Rate latest snapshot](https://defirate.com/perps/snapshot/latest/)
- Earlier cross-exchange snapshot (Oct 17, 2026, five-exchange average, per search snippet): BTC ≈ +9.4%, ETH +5.1%, HYPE +13.2% annualized. The archived page no longer shows the data. — [DeFi Rate (search snippet)](https://defirate.com/perp/snapshot/2026-10-17T2214/)
- Q3 2025: funding was positive more than 92% of the time, and average funding "consistently hovers around a baseline of 0.01%/8h" (≈11%/yr). BitMEX rates its own funding as more stable than Binance's and Hyperliquid's. BitMEX is a competitor of Hyperliquid. — [BitMEX Q3 2025 derivatives report (search snippet)](https://www.bitmex.com/blog/2025q3-derivatives-report)
- Coin Metrics (June 16, 2026): average HL BTC funding is 0.00135% (per hour, ≈11.8%/yr), about 0.01 bp above Deribit. Since Jan 2026, HL BTC funding has been 1.95x more volatile than Binance's and 3.32x more volatile than Deribit's. — [Coin Metrics SOTN #368](https://coinmetrics.substack.com/p/state-of-the-network-issue-368)
- Cross-exchange arb (short BitMEX / long Hyperliquid), H1 2025: about 15.6% annualized on SOL and 15.7% on AVAX, unlevered and gross of costs. Vendor source. — [BitMEX blog (search snippet)](https://www.bitmex.com/blog/harvest-funding-payments-on-hyperliquid)
- BitMEX also promotes funding arb on HIP-3 equity/TradFi perps on Hyperliquid, with a headline of "361.6%". I could not open the articles (404), so this is unverified and likely a spike period. — [BitMEX: equity perp arb](https://www.bitmex.com/en/blog/equity-perp-arbitrage); [BitMEX: carry trade is dead](https://www.bitmex.com/blog/crypto-carry-trade-death)
- Fees at base tier (no volume): perps taker 0.045% / maker 0.015%; spot taker 0.070% / maker 0.040%. Staking discounts: >10 HYPE gets −5%, >100 HYPE gets −10%. — [Hyperliquid docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)
- Practical guide (OneKey, Apr 29, 2026): risks are perp-leg liquidation before spot gains can serve as margin, funding reversal (set an exit floor), one-leg fills, and smart-contract risk. It calls "several thousand USDC" a practical minimum because of fees. Its example says 0.05%/h ≈ 43.8%/yr; that is wrong (0.05% × 8760 ≈ 438%). — [OneKey guide](https://onekey.so/blog/ecosystem/hyperliquid-funding-rate-arbitrage-20260429/)
- Chainstack's guide recommends watching predicted funding and testing with small positions. — [Chainstack docs](https://docs.chainstack.com/docs/hyperliquid-funding-rate-arbitrage)

### Inferences
- My fee math for $250: half spot, half short at 1x, so $125 notional earns funding. Round-trip taker fees ≈ (0.07 + 0.045) × 2 ≈ 0.23% of the notional. At an 11% floor that is about 1 week of carry. Net ≈ 11% × 125 / 250 ≈ 5.5%/yr on total capital, before rebalancing costs. Using the spot as collateral (portfolio margin, if available for that asset) could roughly double that toward 10%, but adds liquidation coupling.
- Most positive carry above the floor comes from short-lived spikes in volatile, often HIP-3 or newly listed, assets. To capture it, a bot must rotate, and each rotation pays fees again. At $250 that is marginal.
- Spot availability on HyperCore is limited to listed spot tokens (HYPE, wrapped BTC/ETH/SOL, etc.), so many perps with high funding cannot be hedged on-venue.
- This is fully automatable with the Hyperliquid Python SDK: info endpoints for funding and predicted funding, and exchange endpoints for spot and perp orders. That is the same tooling the bot already uses.

### Gaps
- No independent, audited time series of realized net carry by period (2024 / 2025 / 2026) for HL BTC/ETH/HYPE. Pull it from the API (`fundingHistory`) to get real numbers.
- HL minimum order notional and current portfolio-margin collateral rules not verified here.
- I could not open the HIP-3 equity-perp funding articles.

## 2. Packaged delta-neutral products (Liminal, Harmonix, Hyperbeat, Ethena-like)

### Takeaway
These packaged delta-neutral products advertise or have realized about 8-15% (Liminal xTokens: mid-teens historically, about 9-11.5% later; Harmonix: 8-15%, marketing). They just pass funding through, minus fees, and add smart-contract and operator risk. They make sense as a deposit target, not as a strategy to build ourselves at $250.

### Cited Findings
- Liminal: xTokens are a share of a pooled position that holds spot (later LSTs) and shorts perps. Yield is directly correlated with funding. — [Liminal docs](https://docs.liminal.money/tokenized/how-it-works)
- Liminal TVL went above $90M on Aug 10, 2025. Later newsletters cite about $73M and about $60M (dates unclear). — [The Defiant](https://thedefiant.io/news/defi/liminal-tvl-surpasses-usd90-million); [GLC Research](https://glcresearch.beehiiv.com/p/liminal-s-future-think-bigger)
- Liminal APY: about 15% mid-teens (Nansen, older) and about 14% over 90 days (GLC, older). Rootdata cites 25% for xHYPE and 10% for limUSD, then about 11.5% / 11% / 9% for xHYPE / xBTC / another after Portfolio Margin. A DefiLlama HL pool snapshot showed 29.97% APY on $6.4M TVL. These conflict and are undated; treat them as ranges. — [Rootdata](https://www.rootdata.com/projects/detail/Liminal?k=MTc3NDc%3D); [DefiLlama pool](https://defillama.com/yields/pool/84e38fd1-024f-4107-a1fc-0ae8bfc1b195); [Nansen (moved)](https://research.nansen.ai/articles/liminal-capturing-real-yield-via-funding-rate-arbitrage)
- Harmonix USDC-HYPE delta-neutral vault (HyperCore) holds 50% spot HYPE and 50% HYPE short at 1x. It marketed 8-15% APY plus points. Its own risk page warns that a borrow-APY spike can turn PnL negative. — [Harmonix docs](https://harmonix-finance.gitbook.io/harmonix-docs/product-harmonix-finance/overview-strategies/hyperliquid-usdc-hype-delta-neutral-vault); [Harmonix risk](https://harmonix-finance.gitbook.io/harmonix-docs/security-and-risk)
- Hyperbeat: an aggregator shows 3 vaults with $27.6M TVL and **−5.6% APY over the last 30 days** (all vaults combined). The beHYPE product is ~2.2% staking yield plus points. — [tradingstrategy.ai Hyperbeat](https://tradingstrategy.ai/vaults/curators/hyperbeat); [DefiLlama Hyperbeat](https://defillama.com/protocol/hyperbeat)
- Ethena-style sUSDe yield is "explicitly regime-dependent": above T-bills in risk-on markets and near risk-free in risk-off markets. Principal can trade at a discount under stress, and unstaking takes 7 days. — [Chaos Labs, Feb 5, 2026](https://chaoslabs.xyz/posts/yield-as-a-risk-signal-part-ii)

### Inferences
- Packaged funding products converge to about the HL funding floor (~11% on notional), minus fees and the capital split, which lands near 8-12%. Headline numbers above 20% come from short spike windows.
- A negative 30-day APY (Hyperbeat) shows that "delta-neutral" can lose money: funding flips, hedging costs, depegs.

### Gaps
- No live Nov 2026 APY/TVL for Liminal, Harmonix or Hyperbeat. Check the DefiLlama yields page directly.
- Felix and Kinetiq structured or delta-neutral products were not researched in detail.

## 3. HYPE staking and liquid staking (kHYPE, stHYPE)

### Takeaway
Native HYPE staking pays only about 2.1-2.4% APR, in HYPE. kHYPE and stHYPE pass that through, roughly 2.0-2.4%. The return is dominated by HYPE price risk, so this is not a USDC yield. It is relevant only if we want HYPE exposure or a fee discount.

### Cited Findings
- The reward rate is inversely proportional to √(total staked). At 400M HYPE staked it is ≈2.37%/yr. Rewards accrue every minute and are distributed daily. Delegations have a 1-day lockup; moving stake to spot takes a 7-day queue (max 5 pending withdrawals). No automatic slashing (reserved for double-signing). Validator commission cannot be raised above 1% after the fact. — [Hyperliquid docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- Live validator APR ≈ 2.1-2.2% (2026 guide). Commissions of up to about 5% reduce net yield. — [DEXTools staking guide 2026](https://www.dextools.io/tutorials/how-to-stake-hype-hyperliquid-staking-guide-2026); Kraken offers up to 2.2% APY — [Kraken blog](https://blog.kraken.com/product/staking/announcing-hype-staking)
- kHYPE (Kinetiq) is non-rebasing. 1 kHYPE ≈ 1.0183 HYPE on May 19, 2026. It may trade below intrinsic value during heavy withdrawals; no slashing today. — [Yearn curation: kHYPE](https://curation.yearn.fi/report/kinetiq-khype/)
- stHYPE (Valantis) net APY 1.99%. AUM fell 23% in 30 days ($42M outflow) per Staking Rewards (undated snapshot). Valantis acquired StakedHYPE; kHYPE is the market leader, ahead of stHYPE by more than $1B. — [Staking Rewards stHYPE](https://www.stakingrewards.com/defi/0xffaa4a3d97fe9107cef8a3f48c069f577ff76cc1); [The Block](https://www.theblock.co/post/367418/valantis-acquires-stakedhype-a-liquid-staking-platform-on-hyperliquid); [Nansen stHYPE risk disclosures](https://academy.nansen.ai/articles/7537598-risk-disclosures-valantis-sthype-staking-vault)
- Staking >10 HYPE gives a 5% trading-fee discount; >100 HYPE gives 10%. — [Hyperliquid docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)

### Inferences
- With $250, staking yields about $5/yr plus full HYPE beta. It only makes sense combined with a short HYPE perp, which turns it into delta-neutral: about 2% staking plus the funding floor on notional. That is roughly what Liminal xHYPE does.
- Staking can be automated via the SDK (`token_delegate` / staking actions), but the 7-day queue makes it unsuitable as a cash buffer.

### Gaps
- No live Nov 2026 total-staked figure, so the current exact APR is unconfirmed.

## 4. HyperEVM lending (USDC baseline)

### Takeaway
USDC supply on Felix (Morpho vaults) was around 7.8-9.9% in mid-2026. HyperLend's current rate was not found; a guide's generic range is 3-8%. That is the "risk-free-ish" hurdle on HyperEVM, still carrying smart-contract, oracle and bad-debt risk. Any vault-picking strategy should beat about 8% with low drawdown to be worth it.

### Cited Findings
- Felix USDC (Morpho): 24h APY 7.93%, 30-day average 7.93% (page dated about June 2026). — [Harvest Finance](https://www.harvest.finance/usdc-morpho-felix-hyperevm)
- Felix USDC Frontier vault: 9.40% net APY on $34.1M TVL. Standard Felix USDC: 7.82% on $10.4M. Another undated snapshot shows 9.88%. — [Morpho terminal: Hyperliquid L1](https://morpho-terminal.vercel.app/chains/hyperliquid%20l1); [DefiLlama pool](https://defillama.com/yields/pool/9d21c8a0-4ea9-4585-81a7-e3d09ab24a45)
- HyperLend: USDC "historically 3-8% APY" (guide, not live data). Exact rates sit behind Blockworks' paywall. — [hyperliquidguide](https://hyperliquidguide.pages.dev/guides/trading/lending-borrowing-guide); [Blockworks HyperLend rates](https://blockworks.com/analytics/hyperlend/hyperlend-interest-rates)
- Messari covers both Felix and HyperLend as the core HL lending ecosystem. — [Messari](https://messari.io/report/felix-and-hyperlend-hyperliquid-lending-ecosystem)
- Context (June 2026): Circle/Coinbase share about 90% of USDC reserve yield on Hyperliquid with the protocol, so that yield flows to HYPE buybacks, not to USDC holders. — [Coin Metrics SOTN #368](https://coinmetrics.substack.com/p/state-of-the-network-issue-368)
- Chaos Labs treats plain USDC lending (Aave) as smooth yield with no principal volatility; the risk sits in contracts and book health. — [Chaos Labs](https://chaoslabs.xyz/posts/yield-as-a-risk-signal-part-ii)

### Inferences
- The USDC must be bridged from HyperCore to HyperEVM, and the bot would need EVM transactions (web3.py) rather than the HL SDK alone. That is moderate extra work.
- At $250, 8% is about $20/yr. It is a better hurdle-rate benchmark than a strategy.

### Gaps
- No live Nov 2026 HyperLend or Felix supply rate. Check the DefiLlama yields page filtered by chain "Hyperliquid L1".
- Whether HyperCore now offers native USDC lending/earn (portfolio margin) at a quoted rate was not verified.

## 5. Market-making / liquidator vaults (HLP)

### Takeaway
HLP is the protocol's own MM and liquidation vault. It has earned about 15-30% APR in good quarters and about 7% in recent months (mid-2026), with 5-12% drawdowns and no performance fee. Its Sharpe is decaying (5.45 to 2.89). Profits are lumpy: liquidation-cascade days such as Oct 10, 2025 bring big gains, and manipulation events (JELLYJELLY, POPCAT) bring losses. It is the obvious "passive" alternative or benchmark for a vault picker.

### Cited Findings
- HLP earns from MM spreads on 100+ perps, funding, and backstop liquidations. No performance fee; 100% of PnL goes to depositors. Cumulative PnL $136.9M since May 2023 (as of June 30, 2026). TVL peaked at $603.9M (Sep 2025) and was about $268.6M in June 2026. — [CoinGecko HLP analysis, Jul 2, 2026](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis)
- Event returns: Oct 10, 2025 crash added about $41.5M (about +10% in under 48h); Jan 31, 2026 liquidation added about $15M (+5.8%). Losses: JELLYJELLY (Mar 26, 2025) peaked at $12-13.5M unrealized but closed +$0.7M after a forced delisting; POPCAT (Nov 12, 2025) left about $4.9M bad debt (<1% TVL); a Fartcoin incident in Apr 2026 had no figures given. — [CoinGecko](https://www.coingecko.com/learn/hyperliquid-hlp-vault-analysis); [The Block, Mar 2025](https://www.theblock.co/post/345866/hype-drop-hlp-vault-loss-hyperliquid-whale-liquidation)
- APR: historical quarterly range about 15-30% with 5-12% drawdowns, and about 7% over recent months. — [Datawallet](https://www.datawallet.com/de/crypto/hyperliquid-hlp-explained); [Eco (cites DefiLlama)](https://eco.com/support/en/articles/15197987-hyperliquid-vault-strategies-2026-hlp-and-user-vaults-explained). About 22% net APR over 12 months to Q2 2026 — [DEXTools](https://www.dextools.io/news/what-is-hyperliquid-hlp-vault-strategy-guide-2026). These sources conflict on the recent period.
- Chaos Labs (Feb 5, 2026): HLP/LLP/oLP drawdowns of 5-9%, underwater since about the 10/10 shock. ASXN Sharpe 2.89 since inception, down from 5.45 in early 2025; average daily return about 0.23% (ASXN). "MM vaults are risk assets with a structural edge." — [Chaos Labs](https://chaoslabs.xyz/posts/yield-as-a-risk-signal-part-ii)

### Inferences
- HLP is a one-call deposit via the SDK (`vault_transfer` to the HLP address 0xdfc24b077bc1425ad1dea75bcb6f8158e10df303), the same mechanism the bot already uses for user vaults. That makes it trivially automatable and the natural default or benchmark allocation.
- The "0.23% average daily return" figure looks implausibly high next to the 7-30% APR figures (0.23% × 365 ≈ 84%). It may be a unit or definition issue, so don't rely on it.

### Gaps
- No clean monthly HLP APR series for 2024-2026. Pull it from `vaultDetails` portfolio history ourselves.
- HLP deposit lockup (user vaults have 1 day; HLP was 4 days historically) not confirmed from a current source.

## 6. Comparison with user-vault picking and automation feasibility

### Takeaway
At $250, the low-effort hurdle rates are Felix USDC at about 8%, HLP at about 7-20% with 5-12% drawdowns, and delta-neutral carry at about 5-10% net on capital. Vault picking only pays if it beats HLP after drawdowns. HLP deposits and HL-native funding carry can both be automated with the existing Python SDK; HyperEVM lending and LSTs need EVM tooling.

### Cited Findings
- (Synthesized from the sources above; summary table below, numbers dated and sourced in sections 1-5.)

| Strategy | Typical return (dated) | Main risks / drawdown | Min. capital in practice | Automatable with HL SDK |
|---|---|---|---|---|
| HLP deposit | ~7% recent to 15-30% good quarters; ~22% trailing 12m to Q2 2026 (conflicting) | 5-12% DD; manipulation events; lumpy | Any (vault deposit) | Yes, `vault_transfer` |
| HL funding carry (spot + short perp) | Floor ~10.95% on notional; BTC/HYPE at floor Nov 2026; alts often negative | Funding flips, liquidation of short leg, fees, spot availability | Guides say several thousand USDC; at $250 net ~5% | Yes (info + exchange endpoints) |
| Cross-exchange funding arb | ~15-16% gross (SOL/AVAX, H1 2025, BitMEX) | Two venues, transfer delays, CEX custody | Higher; two accounts | Partly (needs CEX API) |
| Packaged delta-neutral (Liminal, Harmonix) | ~8-15%, some periods negative (Hyperbeat −5.6% 30d) | Contract and operator risk, funding regime | Low | Deposit via EVM, not SDK |
| HYPE staking / kHYPE / stHYPE | ~2.0-2.4% in HYPE | Full HYPE price risk, 7-day queue, LST discount | Low | Staking: yes; LSTs: EVM |
| HyperEVM USDC lending (Felix/HyperLend) | ~7.8-9.9% (Felix, mid-2026); HyperLend 3-8% generic | Contract, oracle, bad debt | Low | EVM (web3), not HL SDK |

### Inferences
- The cheapest improvement to the bot: treat HLP (and possibly Felix USDC) as the "cash/benchmark" allocation. Only rotate into user vaults when the expected excess return after drawdowns beats HLP. This reuses existing deposit code.
- A self-run funding-carry module is the next most feasible addition, but at $250 the fee drag and half-capital hedging leave about $12-15/yr. It is worth paper-trading via `fundingHistory` first and going live only above about $2-5k.
- Liquidator/MM strategies beyond HLP (running our own MM bot) are not realistic at this size.

### Gaps
- No source directly compares realized returns of the top user vaults with HLP over 2024-2026. Our own backtest data is the best source here.
