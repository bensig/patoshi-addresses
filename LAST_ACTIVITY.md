# Spends and last known activity

**Short answer:** the last on-chain activity that the evidence links to Satoshi is from **July 23, 2010**. The last message with a public copy is from **April 23, 2011**. No later activity has good evidence.

All times are UTC unless noted. Block times are set by miners, so they can be wrong by minutes or more. The confidence levels are our judgment, not a calculation.

## Timeline

| Date | Event | Confidence that it was Satoshi |
|---|---|---|
| 2010-05-03 13:17 | Last block with the Patoshi pattern (54,316) | High |
| 2010-05-17 22:04 and 23:07 | 12 rewards spent, 600 BTC | Very high for the same wallet |
| **2010-07-23 03:17** | **Reward of block 29,097 spent, 50 BTC** | **Very high for the same wallet** |
| 2010-07-23 04:12 | Reward of block 18,522 spent, 50 BTC | Probable |
| 2010-12-12 18:22 | [Last forum post](https://bitcointalk.org/index.php?topic=2228.msg29479#msg29479). The [account](https://bitcointalk.org/index.php?action=profile;u=3) was last active on 2010-12-13 16:45 | Very high |
| 2011-02-22 19:49 | [Last email to Martti Malmi](https://mmalmi.github.io/satoshi/), also sent to Gavin Andresen | High |
| **2011-04-23** | **[Last email to Mike Hearn](https://plan99.net/~mike/satoshi-emails/thread5.html): "I've moved on to other things."** (3:40 PM, time zone not shown) | **High** |
| 2011-04-26 | [Last emails to Gavin Andresen](https://bitcoinmagazine.com/technical/what-happened-when-bitcoin-creator-satoshi-nakamoto-disappeared), from private records. We found no public copy | Medium to high |
| 2014-03-07 | [P2P Foundation post](https://satoshi.nakamotoinstitute.org/posts/p2pfoundation/4/): "I am not Dorian Nakamoto." The account was compromised in September 2014 | Low |

"Same wallet" is not the same as "same person". Satoshi's own payments in 2009 connect the wallet to Satoshi, but another person could have used the wallet later. We have no evidence of that.

## The spends

[`patoshi_spends.csv`](patoshi_spends.csv) has all 49 spent rewards from version 2 and the removed blocks:

| `verdict` | Rewards | Spent | Meaning |
|---|---|---|---|
| `documented` | 6 | January to April 2009 | Payments attributed to Hal Finney, Dustin Trammell, Nicholas Bohm and Mike Hearn, including one intermediate transfer |
| `wallet_order` | 13 | May and July 2010 | The coins that the original client would choose from the Patoshi wallet |
| `probable` | 1 | July 2010 | Block 18,522, see below |
| `unclear` | 1 | June 2011 | Block 48,395, see below |
| `other_miner` | 28 | 2009 to 2026 | Spent with rewards that are not on the list, or the block is on none of the newer lists |

The 22,302 `consensus` blocks have 19 spent rewards (950 BTC). These are exactly the `documented` and `wallet_order` rows. The other 22,283 rewards were unspent at block 982,359 (December 30, 2026).

## How the wallet can be recognized

The first Bitcoin clients chose coins in a fixed order. The code is `SelectCoins` in `main.cpp`, for example in [v0.3.0](https://github.com/bitcoin/bitcoin/blob/v0.3.0/main.cpp).

**One coin.** To send an exact 50 BTC, or less when no smaller coins were sufficient, the client took the first suitable reward in transaction ID order. We ranked each spent reward among all version 2 rewards that were unspent and mature at that time:

| Reward | Spent | Position | Coins available |
|---|---|---|---|
| 9 | 2009-01-12, to Hal Finney | 1 | 49 |
| 286 | 2009-01-15, to Dustin Trammell | 1 | 371 |
| 688 | 2009-02-02 | 1 | 2,151 |
| 5,326 | 2009-04-18, to Mike Hearn | 1 | 8,666 |
| **29,097** | **2010-07-23** | **1** | **22,527** |

A random reward has a chance of about 1 in 22,500 to match in the last case. The four earlier matches include payments that Satoshi is known to have made. We conclude that the same wallet made the July 2010 transfer.

**Several coins.** For larger amounts, the client made a random choice from the start of a list in memory order. After a restart, that order follows the bytes of the transaction ID in reverse. All 12 rewards spent on May 17, 2010 are in the first 18 of about 22,500 in that order. The two rewards sent to Nicholas Bohm in February 2009 do not show this order. The method does not explain them, but other payments connect them to the same wallet.

None of the 13 `disputed` rewards marked `other_miner` matches either order.

## Block 18,522

This reward was spent 55 minutes after the reward of block 29,097. It is on two of the three newer lists, and it does **not** match the old order (position 12,519). There are two reasons why it is probably from the same person:

1. **The transfers are a pair.** Each has one input and one output of 50 BTC, and neither output has moved. From July 16 to July 27, 2010 (blocks 68,400 to 70,600), these are the only two transfers of one whole reward from the first 55,000 blocks to one output.
2. **The client was changing at that time.** Satoshi added a random shuffle to `SelectCoins`. It is not in the code of [July 17](https://github.com/bitcoin/bitcoin/commit/ae922a36a4), and it is in the code of [July 25](https://github.com/bitcoin/bitcoin/commit/3b7cd5d89a). A transfer in the old order, then one in random order, is what a test of that change would look like.

The test explanation is an inference. The last on-chain date is July 23, 2010 with or without this block.

## Block 48,395

This `disputed` reward was spent alone on June 7, 2011. The shuffle was then in use, so the order test cannot decide. Only one of the three newer lists has the block, and its score in `satoshi-blocks` is 0.41. We do not count it as Satoshi's activity.

## Later claims

- **2014:** [A report in 2025](https://www.theblock.co/post/339214/satoshi-bitcoin-2014) said that a wallet connected to Satoshi was possibly active until 2014. It is based on the address `1PYYj...`, which received the 500 BTC in May 2010. Who controlled that address is not known. No `consensus` reward was spent after July 2010.
- **December 2026:** the four rewards spent in December 2026 are from blocks that are on none of the three newer lists.

## Limits

- `find_spends.py` read all blocks to 160,000 (December 2011) from our own Bitcoin node, and the 13 later blocks with known spends.
- For other spends after December 2011, we rely on the unspent check in `satoshi-blocks`, which reads every reward from a node at block 982,359. Its set of spent rewards is identical to ours.
- An unspent reward does not show that the owner is inactive. Lost keys look the same.
- Activity with coins that are not on the lists cannot be seen here.

## Credits

Conor Grogan's [spend audit](https://github.com/jconorgrogan/satoshi-bitcoin-ledger/blob/main/docs/SPEND_AUDIT.md) first listed these spends. It identified the 2009 recipients, and noted the order of the May 2010 rewards and the low transaction ID of block 29,097's reward. We checked each spend on the chain, and added the comparison with the client code.
