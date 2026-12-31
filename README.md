# Patoshi Addresses

Public keys for early Bitcoin blocks attributed to the Patoshi pattern: the original list of 21,953 blocks (version 1), a comparison of the three newer public lists (version 2), and every known spend.

Sergio Demian Lerner discovered the pattern in 2013: one early miner whose blocks share a fingerprint in their nonces and extra nonces. That miner is widely believed to be Satoshi Nakamoto. The pattern links blocks to one miner. It does not prove who that miner was or who holds the keys.

## Has Satoshi spent any bitcoin?

**Yes, but there is no good evidence of a spend since July 23, 2010.** About 99.9% of the rewards in the `consensus` set have never moved.

A "Satoshi spend" is a transaction that moves a block reward attributed to the Patoshi miner. The attribution is statistical, so confidence varies:

| Confidence | Spends |
|---|---|
| **High** | 19 rewards (950 BTC) in 8 transactions, January 2009 to July 2010 |
| **Probable** | 1 reward (block 18,522), July 23, 2010 |
| **Unclear** | 1 reward (block 48,395), June 2011 |
| **Probably other miners** | 28 rewards, 2009 to 2026. This includes the four that moved in December 2026 |

### List of spends

These are the high-confidence and probable spends. [`patoshi_spends.csv`](patoshi_spends.csv) has all 49 spent rewards, with full transaction IDs and a verdict for each.

| Date (UTC) | Rewards of blocks | BTC | Recipient | Transaction | Confidence |
|---|---|---|---|---|---|
| 2009-01-12 | 9 | 50 | Hal Finney, 10 BTC. The other 40 BTC returned to the same key | [`f4184fc5`](https://mempool.space/tx/f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16) | High |
| 2009-01-15 | 286 | 50 | Dustin Trammell, 25 BTC. The other 25 BTC returned to the same key | [`d71fd2f6`](https://mempool.space/tx/d71fd2f64c0b34465b7518d240c00e83f6a5b10138a7079d1252858fe7e6b577) | High |
| 2009-02-01 | 2,459, 2,485 | 100 | Nicholas Bohm, 100 BTC | [`7d73200e`](https://mempool.space/tx/7d73200eac9b66ea105fe63378c69f5d68663f925297117ed178deaddb6fc3d5) | High |
| 2009-02-02 | 688 | 50 | Intermediate transfer. 19.01 BTC then went to Nicholas Bohm | [`4b96658d`](https://mempool.space/tx/4b96658d39f7fd4241442e6dc9877c8ee0fe0d82477e6014e1681d1efe052c8d) | High |
| 2009-04-18 | 5,326 | 50 | Mike Hearn, 50 BTC | [`ea84d39e`](https://mempool.space/tx/ea84d39ef6f7b3b23fbf899e11a9bb18478a19413579a69f3005359da7a62c49) | High |
| 2010-05-17 | 10 rewards, see the CSV | 500 | Unknown, 500 BTC to `1PYYj...` | [`499d0f5d`](https://mempool.space/tx/499d0f5d452891ebe18a8c23cc0a554459a0ba3341ef021f3fae15926a977ffd) | High |
| 2010-05-17 | 877, 15,625 | 100 | Unknown, 100 BTC to `1H5wB...` | [`028ad2c8`](https://mempool.space/tx/028ad2c836163295e4723a49dd418ee8fb55a14613b1186675f01124b60fb763) | High |
| 2010-07-23 | 29,097 | 50 | Unknown, 50 BTC to `1LzLv...`. Not moved since | [`d3b94dce`](https://mempool.space/tx/d3b94dcede3cbb08c7c0fdd1889478baa5a0b482cd917f276fa07be702326385) | High |
| 2010-07-23 | 18,522 | 50 | Unknown, 50 BTC to `1EmLb...`. Not moved since | [`b98eabc1`](https://mempool.space/tx/b98eabc10cf29d23ab2079c9981795944df1c50d180e5efbf52a892d46e153e2) | Probable |

"BTC" is the value of the rewards that moved, not the amount paid.

### Why July 2010 is the last date

Early Bitcoin software chose coins in a fixed order. The reward that moved on July 23, 2010 was first in that order, out of 22,527 available Patoshi rewards. The payments to Hal Finney and Mike Hearn show the same pattern. This links the transfer to the same wallet. It does not prove who used it.

Satoshi's last message with a public copy is an email to Mike Hearn on April 23, 2011. [`LAST_ACTIVITY.md`](LAST_ACTIVITY.md) has the full timeline, evidence and limits.

### An old coin moved. Was it Satoshi?

1. **Find the block that created the coin.** A block explorer shows it as the height of the coinbase transaction.
2. **Look for that height** in the files of this repository, for example block 30,178:

   ```bash
   grep '^30178,' patoshi_v2.csv patoshi_v2_removed.csv patoshi_spends.csv
   ```

3. **Read the result:**
   - `consensus` in `patoshi_v2.csv`: all three newer lists agree. A new spend from this set would be the first since 2010.
   - `disputed` in `patoshi_v2.csv`: the lists do not agree. A spend is weak evidence.
   - In `patoshi_v2_removed.csv`, or in no file: probably another miner.
4. **Look at the other inputs.** Rewards spent together usually have one owner. Other miners' rewards in the same transaction point to another miner.

Most coins from 2009 and 2010 are not on these lists. An old coin is not, by itself, a Satoshi coin.

## Version 2

[`patoshi_v2.csv`](patoshi_v2.csv) has the 22,551 blocks that are on one or more of the three [newer lists](#other-lists), as of December 30, 2026:

| `status` | Blocks | BTC mined | Meaning |
|---|---|---|---|
| `consensus` | 22,302 | 1,115,102.49 | On all three newer lists |
| `disputed` | 249 | 12,450.00 | On one or two of them |

The columns `thorn`, `grogan`, `wicked` and `v1` show which lists have each block. Use the `consensus` rows if you want the safest set. The three lists are not fully independent, so agreement between them is strong evidence, not proof.

[`patoshi_v2_removed.csv`](patoshi_v2_removed.csv) has the 36 blocks of version 1 that are on none of the newer lists.

Compared with version 1, the consensus set adds 521 blocks and does not include 172. Of those 172, 136 are `disputed` and 36 are removed.

Every key, amount, block hash and transaction ID was read from a Bitcoin node. `build_v2.py` checks the proof of work, chain links and merkle root of the blocks that it reads.

## Version 1

- **Blocks**: 21,953, heights 3 to 49,973
- **Total mined**: 1,097,652.49 BTC (1,097,650 BTC in subsidies and 2.49 BTC in fees)
- **Format**: CSV with columns: Block Height, Output Index, Address/Pubkey, Amount (BTC), Script Type

The block heights are the array in Jameson Lopp's [`findPatoshiMiningStreaks.php`](https://github.com/jlopp/bitcoin-utils/blob/master/findPatoshiMiningStreaks.php), without changes. This repository adds the public key and amount for each block.

### Status of version 1

This is the original public list. It is kept unchanged because newer lists use it as a starting point or a comparison. For current work, use version 2, because version 1 has known limits:

- **It stops at block 49,973.** The newer lists continue the pattern to block 54,316 (May 3, 2010).
- **It probably contains false positives.** 36 of its blocks are on none of the three newer lists.
- **The rewards of four of those 36 blocks were spent in December 2026**: blocks 30,150, 30,169, 30,178 and 30,250. The newer research attributes them to other miners. A spend from a block on this list is not, by itself, evidence that Satoshi moved coins.

## Other lists

| List | Blocks | Shared with version 1 | Only in version 1 | Only there |
|---|---|---|---|---|
| **Version 1** | 21,953 | | | |
| [Alex Thorn, `satoshi-blocks`](https://github.com/intangiblecoins/satoshi-blocks) | 22,484 | 21,906 | 47 | 578 |
| [Conor Grogan, `satoshi-bitcoin-ledger`](https://github.com/jconorgrogan/satoshi-bitcoin-ledger) (main list) | 22,368 | 21,796 | 157 | 572 |
| [Wicked, Patoshi Pattern](https://wickedsmartbitcoin.com/patoshi_pattern) (updated list) | 22,488 | 21,901 | 52 | 587 |

Counts are as of December 30, 2026: `satoshi-blocks` 1.1.1 (commit `1d1a325`) and `satoshi-bitcoin-ledger` commit `ebdaaf8`. Wicked's counts come from the copy of that list's membership in `satoshi-blocks`.

- **Alex Thorn** started from this list and corrected it. The repository gives a dated reason for each change, a score for every block, a list of [open questions](https://github.com/intangiblecoins/satoshi-blocks/blob/main/data/open_questions.csv), and a verifier that can run against your own Bitcoin Core node.
- **Conor Grogan** rebuilt the ledger from mining data, with an offline verifier, an audit of early spends, and the block at which each nonce lane was retired. It includes a [block-by-block comparison with this list](https://github.com/jconorgrogan/satoshi-bitcoin-ledger/blob/main/data/bensig_reconciliation_diff.csv).
- **Wicked** publishes an interactive chart of the pattern.

## Original research

Sergio Demian Lerner:

- [The Well Deserved Fortune of Satoshi Nakamoto](https://bitslog.com/2013/04/17/the-well-deserved-fortune-of-satoshi-nakamoto/) (April 2013): the discovery
- [Satoshi's Fortune: a more accurate figure](https://bitslog.com/2013/04/24/satoshi-s-fortune-a-more-accurate-figure/) (April 2013)
- [A new mystery about Satoshi hidden in the Bitcoin block-chain](https://bitslog.com/2013/09/03/new-mystery-about-satoshi/) (September 2013): the nonce pattern
- [The Return of the Deniers and the Revenge of Patoshi](https://bitslog.com/2019/04/16/the-return-of-the-deniers-and-the-revenge-of-patoshi/) (2019)
- [The Patoshi Mining Machine](https://bitslog.com/2020/08/22/the-patoshi-mining-machine/) (2020)
- [SatoshiBlocks](https://satoshiblocks.info/): interactive chart of the early blocks

Jameson Lopp:

- [Was Satoshi a Greedy Miner?](https://blog.lopp.net/was-satoshi-a-greedy-miner/) (2022)

## Usage

The CSV files are ready to use. To build version 2 again, download `data/satoshi_blocks.csv` and `inputs/calibration.csv` from [`satoshi-blocks`](https://github.com/intangiblecoins/satoshi-blocks/tree/1d1a32558fbcf7c6c9b9b34955269eb5904d855b), then run:

```bash
python3 build_v2.py --node HOST:8333 --thorn satoshi_blocks.csv --calibration calibration.csv
```

The node must have the early blocks (not pruned). The script uses the P2P port, so it needs no RPC password.

To find the spends again, run this near the node, because it reads about 1 GB:

```bash
python3 find_spends.py --node HOST:8333
```

`extract_patoshi_addresses.py` shows how the version 1 rows were read from the mempool.space API. It needs the `requests` package and writes `patoshi_addresses.csv` by default.

**Known problem:** the block array in the script has only 6,183 of the 21,953 heights, so the script does not regenerate the full CSV.

## Files

- `patoshi_v2.csv` - Version 2: 22,551 blocks with their status
- `patoshi_v2_removed.csv` - The 36 version 1 blocks on none of the newer lists
- `patoshi_spends.csv` - The 49 spent rewards, with dates and a verdict
- `LAST_ACTIVITY.md` - Spends, timeline and confidence levels
- `find_spends.py` - Finds the spends from a Bitcoin node (Python standard library only)
- `build_v2.py` - Builds version 2 from a Bitcoin node (Python standard library only)
- `patoshi_pubkeys_COMPLETE.csv` - Version 1: the original 21,953 blocks
- `extract_patoshi_addresses.py` - Extraction script (partial block array, see above)
- `THIRD_PARTY.md` - Sources and license notices for version 2
- `LICENSE`, `LICENSE-DATA` - See below
- `README.md` - This file

## Credits

- **Sergio Demian Lerner** ([GitHub](https://github.com/SergioDemianLerner), [X](https://x.com/sdlerner)) - Discovered the Patoshi pattern
- **Kim Nilsson** - Identified the exact nonce boundaries, as [credited by Lerner](https://bitslog.com/2020/08/22/the-patoshi-mining-machine/)
- **Jameson Lopp** ([GitHub](https://github.com/jlopp), [X](https://x.com/lopp)) - Curated the block list used here
- **Alex Thorn** ([GitHub](https://github.com/intangiblecoins), [X](https://x.com/intangiblecoins)), **Conor Grogan** ([GitHub](https://github.com/jconorgrogan), [X](https://x.com/jconorgrogan)) and **Wicked** ([GitHub](https://github.com/w-s-bitcoin), [X](https://x.com/w_s_bitcoin)) - Published the newer lists that extend and correct this one
- **Eli Nagar** ([GitHub](https://github.com/elinagar)) - Found 19 blocks that were missing from `satoshi-blocks` 1.0.0, as [credited by Thorn](https://github.com/intangiblecoins/satoshi-blocks/issues/1)
- **mononaut** ([GitHub](https://github.com/mononaut), [X](https://x.com/mononautical)) - Publicly flagged the block 30,250 false alarm in December 2026

## License

Code: MIT ([LICENSE](LICENSE)). Data and documents: Creative Commons Attribution 4.0 ([LICENSE-DATA](LICENSE-DATA)). Version 2 uses other people's work under their own terms: see [THIRD_PARTY.md](THIRD_PARTY.md).
