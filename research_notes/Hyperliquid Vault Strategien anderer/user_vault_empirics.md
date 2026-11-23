# Hyperliquid User (Leader) Vaults: Empirics from the Depositor's Perspective

Research date: 2026-11-23. Context: our bot screens about 9,500 vaults, filters down to about 14, holds the top 4, and finds no predictive signal (|Spearman| <= 0.12).

## 1. Performance distribution, survivorship, how many lose money, median depositor outcome

### Takeaway
The only large-sample primary analysis is Bitquery (snapshot 2026-11-20, 9,478 vaults, 45,275 user-vault depositor wallets). It finds that **64% of user-vault depositor wallets are down**. The median wallet is down $8.58, and depositors as a group are down $32.3M all-time. Leaders as a group did even worse: down $49.8M after commissions. Over the same data, HLP depositors (94,626 wallets) are up $140.7M and only about 9% are down. User vaults as a category have been a negative-sum place for depositors, and the winners are a thin tail.

### Cited Findings
- Bitquery (Gaurav Agarwal), snapshot 2026-11-20 10:25 UTC. 9,478 vaults. User vaults: 45,275 wallets, 64% down, all-time depositor result −$32.3M. HLP: 94,626 depositors, about 9% down, +$140.7M. Excluded: HLP, its sub-vaults and the Liquidator vault. Leader stakes are counted with leaders, not depositors. — [Bitquery Investigations](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Outcome distribution (user vaults, all-time):
  - Lost $10k+: 859 wallets, −$42.0M
  - Lost $1k–10k: 3,952 wallets, −$12.6M
  - Lost $100–1k: 8,331 wallets, −$3.1M
  - Gained $100–1k: 1,481 wallets, +$4.6M
  - Gained $1k–10k: 332 wallets, +$19.7M
  - Among wallets with |result| >= $100, losers outnumber winners 13,142 to 1,813 (more than 7:1, not just the "more than 2:1" the article states). Losers lost $58.1M in total, winners gained $25.8M.
  - The 859 wallets that lost $10k+ carry 72% of all losses.
  - [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Wallets in both HLP and user vaults (17,929): 91% are ahead in HLP (+$24.6M), 62% are down in user vaults (−$3.3M). Same people, opposite results. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Diversification did not help: the share of wallets down rises with the number of vaults joined.

  | Vaults joined | Share down |
  |---|---|
  | 1 | 64% |
  | 2–3 | 64% |
  | 4–9 | 66% |
  | 10–49 | 72% |
  | 50+ | 79% |

  The article attributes part of the 50+ group to airdrop farmers. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Leaders: 2,965 leaders of vaults with depositors lost $55.9M on their own stakes and earned $6.1M in commission, for a net −$49.8M. Outcome groups:
  - 501 leaders: both leader and depositors ahead (leaders +$11.5M, depositors +$17.7M)
  - 465 leaders: leader ahead, depositors behind (leaders +$9.5M, depositors −$6.3M)
  - 1,750 leaders: both behind (leaders −$68.9M, depositors −$44.5M)
  - 172 leaders: leader behind, depositors ahead
  - [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors); summarized by [Coindoo, 2026-11-22](https://coindoo.com/hyperliquid-vaults-why-the-leader-can-win-while-you-lose/)
- Concentration of vault-level outcomes: 11 user vaults lost depositors more than $1M each, and 6 made them more than $1M. Sifu alone: 1,771 depositors, 80% down, −$3.04M, and its leader lost $20.87M (37% of all leader losses). — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Regime dependence: depositor losses grew from −$18.4M (Oct 27) to −$32.3M (Nov 20) while BTC fell about 23% ($79,960 to $61,612). The three worst November days for depositors were the three biggest BTC down days. Many user vaults are effectively long-beta. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Survivorship: about half of user-vault depositors have fully withdrawn, but their results are still counted. Wallets that fully withdrew before Oct 27 may be missing. The study does not split open from closed vaults. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Bitquery caveats:
  - Only net deposits are recorded, so the percentage of capital lost cannot be computed.
  - Open positions are marked at snapshot prices.
  - Gains still invested are shown before the 10% profit share, so they read up to 10% high.
  - A wallet is not necessarily one person.
  - HyperEVM vaults are not covered.
  - [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Growi.fi's own analysis (undated, vendor-authored):
  - Lifetime PnL distribution across vaults is "roughly normal with a slight skew toward negative".
  - Most vaults are 1–3 months old, with a second peak at about one year.
  - TVL is Pareto-distributed.
  - Flows distort TVL- and PnL-based statistics.
  - No survivorship or persistence test.
  - [Growi Deepnote](https://deepnote.com/app/growifi/Runnable-Analysis-of-HyperLiquid-Vaults-by-Growifi-team-9b252279-813d-49da-ac06-bf1701cfff07)

### Inferences
- A screened universe of about 14 out of 9,500 is fishing in the thin right tail of a distribution whose center is negative. "No signal predicts forward returns" is consistent with most measured past performance being luck plus beta.
- The Oct–Nov 2026 BTC drawdown drove a large part of recent depositor losses. Backtest windows that span this period will be dominated by market beta. Measuring vault returns relative to BTC/HYPE beta (alpha, not raw CAGR or Sharpe) is a natural next diagnostic.
- Holding 4 vaults does not diversify away the category's negative mean. Bitquery's breakdown by number of vaults joined shows more vaults did not mean better outcomes. That data is not a controlled test.

### Gaps
- No public study reports vault closure rates or vault-level (not wallet-level) survival curves.
- Bitquery's per-vault data is a single snapshot, and the authors say it "can't rank vaults over time".
- I found no Dune dashboard with closure or survivorship stats, though I did not search Dune exhaustively.

## 2. Performance persistence and return-chasing / capacity (TVL decay)

### Takeaway
No Hyperliquid-specific persistence or flow-performance study was found. The closest academic analogue is Kawai et al. (CHI 2024), based on Bybit and TraderWagon perp copy trading from Oct 2022 to Aug 2023. It finds that leaderboard rankings are "poorly correlated with future returns", over-weight recent performance of a single portfolio, and that leaders can close losing portfolios, which creates survivorship. Leaders bear no losses but share in profits. This matches our null result.

### Cited Findings
- Kawai, Soska, Routledge, Zetlin-Jones, Christin (CHI 2024). Data: Bybit and TraderWagon, perpetual-futures copy trading, Oct 2022 to Aug 2023. Findings:
  - Portfolio popularity is highly correlated with ranking.
  - "Neither of the ranking choices is directly correlated with long-term performance."
  - On Bybit, rankings reflect popularity more than performance and are "poorly correlated with future returns".
  - On TraderWagon, rankings over-emphasize the recent past performance of one portfolio rather than the trader's consistency.
  - Leaders "do not have to bear large financial risks to climb up the rankings".
  - Leaders close losing portfolios (one example was down 92%) and open new ones.
  - Top-20 overlap between 7-day and 30-day ROI rankings is only 44%.
  - [Kawai et al., CHI 2024 (PDF)](https://www.andrew.cmu.edu/user/nicolasc/publications/Kawai-CHI24.pdf)
- University of Vienna thesis: social trading (eToro, Wikifolio) cannot consistently be said to beat the S&P 500, and any outperformance may be chance. Invested capital size has a modest but significant effect on returns, and performance fees have no significant effect. — [univie thesis](https://utheses-gateway.univie.ac.at/api/document/get/file/73534) (snippet only; full text not read)
- Vendor claim, unverified: a "90-day study of over 100,000 copy-trading outcomes" across Binance, Bybit and MEXC found 97% of lead traders profitable but only 43.6% made profits for followers. The source is a KuCoin marketing blog and the underlying study is unnamed. — [KuCoin blog](https://www.kucoin.com/blog/is-crypto-copytrading-profitable-in-2026)
- Copy-trading leaderboards show only surviving traders, because losing portfolios get closed (anecdotal practitioner article). — [Habr](https://habr.com/ru/articles/808639/)
- Hyperliquid-specific anecdotes of decay:
  - Growi HF, a flagship "consistent" vault:
    - Live since 2024-07-10, TVL $10.56M (peak $13.95M).
    - Lifetime net return 73.7%, lifetime CAGR 26.2%.
    - Over the last year: net return −5.4%, Sharpe 0.13 (lifetime 0.88), 3-month Sharpe −1.23.
    - Max drawdown −32.4%, set within the last year.
    - Strategy tags: "martingale_like", "high_frequency_high_win_rate".
    - Data as of 2026-11-22. — [Trading Strategy: Growi HF](https://tradingstrategy.ai/trading-view/vaults/growi-hf)
  - Its sibling Growi HF-2 shows a 1-year net return of −52.1% and is flagged as possibly abandoned, down more than 95% from its peak (search-snippet data). — [Trading Strategy: Growi HF-2](https://tradingstrategy.ai/trading-view/vaults/growi-hf-2)

### Inferences
- Growi HF is the vault Growi's own study ranked #1 on Sharpe. Its Sharpe fell from about 0.88 lifetime to 0.13 over one year, and its max drawdown was set after it became popular. This is a single-case illustration of the TVL-growth / edge-decay pattern, not evidence of it.
- "Martingale-like / high win rate" strategies produce smooth equity curves, so they score highly on Sharpe and low-MaxDD screens until they blow up. A Sharpe-heavy score with a MaxDD < 15% filter structurally selects for this short-volatility / negative-skew profile. That is a plausible reason the screen has no forward signal.
- With a 1-day lockup, depositors can chase in and out freely. Return-chasing is plausible but unmeasured on Hyperliquid. The data to test it exists: per-vault deposit/withdrawal ledgers plus hourly vault snapshots (Bitquery or Chainstack APIs).

### Gaps
- No study found that tests rank persistence of Hyperliquid vaults, or the flow-performance relation (do inflows follow returns, and does TVL growth precede underperformance).
- The full CHI paper's quantitative persistence statistics (for example rank correlations) were not extracted; only qualitative conclusions were read.
- No peer-reviewed eToro persistence study was read in full.

## 3. Mechanics that matter for depositors

### Takeaway
- Fees: 10% profit share above a high-water mark, charged at withdrawal.
- Leader stake: the leader must hold at least 5% at all times. Deposits get blocked when the leader's share is near 5%.
- Lockup: 1 day for user vaults, 4 days for HLP.
- Closure: the leader can close the vault, which requires flattening positions; depositors then receive their share.
- Withdrawals larger than free margin force order cancellations and then 20%-step position closes, with slippage.
- Vaults can trade validator-operated perps only (no spot, no HIP-3).

### Cited Findings
- Leader terms:
  - 10% profit share.
  - A 10,000 USDC fee to create a vault, and a 100 USDC minimum initial deposit.
  - The leader must always hold at least 5% and cannot withdraw below that.
  - The description is immutable.
  - Vaults may trade validator-operated perps only; spot and HIP-3 perps are not allowed.
  - [HL docs: for vault leaders](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders)
  - Note: Coindoo links a "for-vault-leaders-legacy" page, which suggests the docs were reorganized recently. Re-check that the rules are current.
- Closing a vault: the leader uses "Close Vault"; all positions must be closed first, and depositors receive their share. — [HL docs](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders)
- Withdrawals when margin is insufficient:
  1. Margin-using open orders are cancelled, smallest margin first.
  2. Then 20% of positions are auto-closed, repeated until the withdrawal can be served.
  3. Leaders can opt for proportional closing on withdrawals.
  - [HL docs](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-leaders)
- Depositor terms:
  - Lockup is 1 day for user vaults and 4 days for HLP.
  - Example: a 10% stake in a vault that grew from 1,000 to 2,000 withdraws 190 after the profit share.
  - "There may be some slippage as you withdraw and open positions are closed."
  - [HL docs: for vault depositors](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/for-vault-depositors)
- High-water mark: the leader earns the fee only above the previous peak. — [Hyperdash Learn](https://hyperdash.com/learn/the-vault-system-on-hyperliquid-what-it-is-and-how-it-works)
- The profit share is taken at withdrawal, so unrealized gains overstate the net by up to 10%. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- HWM granularity: the official docs do not confirm a high-water mark. Their example implies the share is computed per depositor on that depositor's gain. Treat per-depositor vs vault-level HWM as unconfirmed.
- Deposits disabled: Trading Strategy flags vaults with "Deposits may be disabled… leader's share of capital is near the Hyperliquid minimum". New deposits would push the leader below 5%, so they are blocked. — [Trading Strategy listing](https://tradingstrategy.ai/trading-view/vaults/address/0x1e37a337ed460039d1b15bd3bc489de789768d5e) (search-snippet wording; the Growi HF page showed Deposit status "Open" on 2026-11-22: [link](https://tradingstrategy.ai/trading-view/vaults/growi-hf))
- Liquidation: the vault is a normal margined account, and losses pass through pro rata. HLP itself has absorbed manipulation losses:
  - POPCAT: about $3–5M loss — [Cointelegraph](https://cointelegraph.com/news/hyperliquid-hlp-popcat-attack-3m-wipeout)
  - March 2025 whale liquidation: about $4M loss — [The Block](https://www.theblock.co/news/markets/2025-03-12-hype-drop-hlp-vault-loss-hyperliquid-whale-liquidation-345866)

### Inferences
- **Our "leader stake >= 3%" filter is non-binding.** The protocol already forces at least 5%. The informative variants are:
  - a much higher threshold (for example >= 20–50%);
  - the leader stake in dollars, relative to the leader's total wallet;
  - leader stake trend: is the leader withdrawing down toward 5%?
- A leader share near 5% also predicts that deposits are disabled, so the bot may be unable to enter or top up a selected vault. A leader drifting toward 5% is also a soft exit signal.
- Weekly rebalancing with a 1-day lockup is feasible. Each exit pays slippage from forced position closes when the vault lacks free margin, and that slippage scales with our size relative to vault TVL. It is not modeled if the backtest uses NAV/PnL series only.
- On re-entry, the high-water mark is likely reset for our new deposit. Frequent rotation could mean paying the 10% share on gains that a buy-and-hold depositor would net against later losses. That depends on how the HWM is implemented per deposit, which is unconfirmed.

### Gaps
- No official doc text found on how the HWM is tracked per depositor, or on the exact rule that disables deposits. Both are inferred from third-party sites.
- Whether a leader can disable deposits manually, independent of the 5% rule, was not confirmed.

## 4. Criteria used by experienced depositors and analytics platforms

### Takeaway
Platforms converge on a common checklist:
- leader skin in the game;
- max drawdown as a floor for future drawdowns;
- the leader's actual leverage, checked at wallet level;
- full trade history (win rate, behavior in adverse markets);
- equity-curve shape;
- a moderate TVL band;
- asset focus.

Trading Strategy adds net-of-fee CAGR and Sharpe over several windows (lifetime, 1Y, 3M) and strategy tags such as "martingale_like". None of these platforms publishes evidence that its criteria predict returns.

### Cited Findings
- Hyperdash checklist:
  - confirm the leader's stake;
  - historical max DD "as a likely minimum" for future DD;
  - check typical leverage on the leader's individual wallet;
  - review full wallet history (win rate, consistency, adverse-market behavior);
  - look at equity-curve shape;
  - avoid both very small and very large TVL;
  - asset focus.
  - [Hyperdash Learn](https://hyperdash.com/learn/the-vault-system-on-hyperliquid-what-it-is-and-how-it-works)
- Trading Strategy (tradingstrategy.ai) vault pages show:
  - net and gross lifetime return;
  - CAGR and Sharpe by window (lifetime / 1Y / 3M);
  - max drawdown;
  - fee mode;
  - deposit and redemption status;
  - a protocol-level "CORE3" risk rating (CCC for Hyperliquid);
  - strategy tags (for example martingale_like, high_frequency_high_win_rate);
  - flags for possibly abandoned vaults (down more than 95% from peak).
  - [Trading Strategy: Growi HF](https://tradingstrategy.ai/trading-view/vaults/growi-hf)
- Growi's own selection filter: age >= 6 months (relaxed to 120 days for lack of candidates), TVL >= $20k, profitable lifetime, volatility < 100%, then rank by Sharpe. That is nearly identical to our bot's filter, and it is published by a vault manager that ranked itself first. — [Growi Deepnote](https://deepnote.com/app/growifi/Runnable-Analysis-of-HyperLiquid-Vaults-by-Growifi-team-9b252279-813d-49da-ac06-bf1701cfff07)
- The CHI paper argues that ROI or popularity leaderboards mislead, and that trader-level (not portfolio-level) consistency and risk-taking matter. — [Kawai et al.](https://www.andrew.cmu.edu/user/nicolasc/publications/Kawai-CHI24.pdf)
- Common advice is to look at drawdowns and TVL trends rather than headline returns (vendor and guide blogs; low evidentiary weight). — [Coindoo](https://coindoo.com/hyperliquid-vaults-why-the-leader-can-win-while-you-lose/), [Buildix](https://www.buildix.trade/blog/hyperliquid-vaults-analytics-hlp-top-traders-guide-2026)

### Inferences
- The publicly used criteria (Sharpe, DD, age, TVL, leader stake) are exactly what our backtest already found useless. Nothing in public sources offers a validated edge.
- The untested ideas with a theoretical basis are:
  - **Trade-level / strategy-type features:** skew, a martingale or averaging-down signature, leverage spikes, win-rate vs payoff ratio. These target the "smooth until blow-up" failure mode.
  - **Beta-adjusted returns:** alpha versus BTC/HYPE.
  - **Leader stake in dollars and its trend.**
  - **Flow features:** recent inflows as a negative signal, per the capacity hypothesis.
- A structural alternative for comparison is HLP: no profit share, positive outcomes for about 91% of depositors, a 4-day lockup. The bot's selected portfolio should at least beat HLP after costs.

### Gaps
- I could not retrieve the specific methodologies of HypurrScan, ASXN, Vaults.fyi or Coinmarketman/Hyperdash leaderboards for vault ranking. Nothing documented was found within this research budget.

## 5. Notable vaults: long, strong track records and blow-ups

### Takeaway
Few user vaults have multi-year positive records, and even the best show regime breaks. On all-time depositor dollars:
- Systemic Strategies HyperGrowth: +$6.02M for 6,056 depositors, though 34% of them are still down.
- Not In Employment Education or Training: +$1.50M.
- Long HYPE & BTC, Short Garbage: +$1.39M.

Growi HF has the longest well-documented record (since 2024-07), but its last year is negative.

Blow-ups:
- Sifu: −$3.04M for depositors, and its leader lost $20.87M.
- DOUBLETOP: −$1.80M.
- drkmttr: −$1.72M.
- Rektober: reportedly taken to $0.
- HypervaultFi: a $3.6M rug pull. It was not a HyperCore trading vault.

### Cited Findings
- Best by all-time depositor result:

  | Vault | Depositors | Share down | Depositor result | Leader result |
  |---|---|---|---|---|
  | Systemic Strategies HyperGrowth | 6,056 | 34% | +$6.02M | +$0.43M |
  | Not In Employment Education or Training | 1,051 | 28% | +$1.50M | +$0.21M |
  | Long HYPE & BTC, Short Garbage | 2,273 | 46% | +$1.39M | +$1.18M |

  Even in the best vaults, 28–46% of depositors are down, which reflects timing. — [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Worst by all-time depositor result:

  | Vault | Depositors | Share down | Depositor result | Leader result |
  |---|---|---|---|---|
  | Sifu | 1,771 | 80% | −$3.04M | −$20.87M |
  | Joseph | 12 | 75% | −$2.13M | −$0.13M |
  | Market Efficiency Assistance | 215 | 78% | −$1.83M | −$1.82M |
  | DOUBLETOP Vault | 1,292 | 83% | −$1.80M | −$0.10M |
  | drkmttr | 1,935 | 69% | −$1.72M | −$0.26M |
  | Stabilizer | 1,358 | 47% | −$1.26M | −$0.08M |

  [Bitquery](https://www.bitquery.io/investigations/hyperliquid-vaults-depositors)
- Growi HF data is in section 2 (live since 2024-07-10, lifetime CAGR 26.2%, 1Y −5.4%, max DD −32.4%, martingale-like tags). — [Trading Strategy](https://tradingstrategy.ai/trading-view/vaults/growi-hf); DefiLlama lists GrowiHF TVL at about $9.4M — [DefiLlama](https://defillama.com/protocol/growihf)
- Rektober: an influencer-run vault of about $1M "wrecked their depositors to $0" (date not shown in the snippet). — [Protos](https://protos.com/hyperliquid-lets-influencers-experience-blowing-up-a-fund)
- HypervaultFi: $3.6M outflows, social accounts deleted; reported as a rug pull, and losses were not compensated. — [Cryptopolitan](https://www.cryptopolitan.com/hypervaultfi-suspected-rug-pull-takes-3-6m/)

### Inferences
- The fact that 28–46% of depositors are down even in the best vaults shows that entry timing (chasing after runs) matters as much as vault selection. This is indirect support for the return-chasing hypothesis.
- "Long HYPE & BTC, Short Garbage" is a beta-heavy strategy. Its success is likely tied to HYPE's run and is not evidence of persistent skill.

### Gaps
- Current TVL, CAGR and drawdown for Systemic Strategies HyperGrowth were not fetched.
- No dated, sourced account of Sifu's blow-up timeline was found.
