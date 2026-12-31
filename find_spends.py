#!/usr/bin/env python3
"""
Find when the rewards in patoshi_v2.csv and patoshi_v2_removed.csv were spent.

Reads every block from 0 to --scan-to from a Bitcoin node over the P2P protocol, plus
the later blocks in LATER, where other lists report a spend. It checks proof of work,
chain links and merkle roots. It does not prove that the other rewards are unspent after
--scan-to: ask your own node for that (gettxout).

Client versions before July 25, 2010 chose coins in a fixed order (SelectCoins in main.cpp):
- For one coin, they took the first in transaction ID order that had the exact value, or
  the smallest value above it. `id_rank` is the position of the reward in that order,
  among the version 2 rewards that were unspent and mature. A rank of 1 is a match.
- For several coins, they used the coins in memory order. After a restart that order
  follows the ID bytes in reverse. `tail_rank` is the position in that order.

Usage:
    python3 find_spends.py --node HOST:8333
"""

import argparse
import struct
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from time import sleep

import build_v2 as b

LATER = [270395, 415954, 445315, 446626, 467891, 479599, 480180, 492919, 498031,
         978871, 978939, 979072, 979184]
# Rewards of the 2009 payments to people who have confirmed or published them.
DOCUMENTED = {9, 286, 688, 2459, 2485, 5326}
# Not proven by coin order. See "Block 18,522" in LAST_ACTIVITY.md.
PROBABLE = {18522}
MATURITY = 120
WORKERS = 2


def transactions(block):
    """Yield (txid, inputs, number of outputs), and check the merkle root."""
    n, i = b.varint(block, 80)
    layer = []
    for _ in range(n):
        start = i
        count, i = b.varint(block, i + 4)
        inputs = []
        for _ in range(count):
            inputs.append((block[i:i + 32], struct.unpack("<I", block[i + 32:i + 36])[0]))
            size, i = b.varint(block, i + 36)
            i += size + 4
        i, outs = b.tx_end(block, start)
        txid = b.sha256d(block[start:i])
        layer.append(txid)
        yield txid, inputs, len(outs)
    while len(layer) > 1:
        layer = layer + layer[-1:] if len(layer) % 2 else layer
        layer = [b.sha256d(layer[k] + layer[k + 1]) for k in range(0, len(layer), 2)]
    if layer[0] != block[36:68] or i != len(block):
        raise ValueError("bad merkle root or block length")


def scan(address, blocks, rewards):
    """Return the spends of `rewards` in `blocks`, a list of (height, hash)."""
    found, peer, failures, k = [], None, 0, 0
    while k < len(blocks):
        part = blocks[k:k + 200]
        want = {h: height for height, h in part}
        spends = []
        try:
            peer = peer or b.Peer(*address)
            peer.send("getdata", b.enc_varint(len(want)) + b"".join(struct.pack("<I", 2) + h for h in want))
            while want:
                block = peer.wait("block")
                height = want.pop(b.sha256d(block[:80]), None)
                if height is None:
                    continue
                time = struct.unpack("<I", block[68:72])[0]
                for txid, inputs, outs in transactions(block):
                    hits = [rewards[p] for p, n in inputs if n == 0 and p in rewards]
                    for reward in hits:
                        spends.append((height, time, txid[::-1].hex(), reward, len(inputs),
                                       len(inputs) - len(hits), outs))
        except OSError:
            failures += 1
            if failures > 20:
                raise
            peer = None
            sleep(1)
            continue
        failures = 0
        found += spends
        k += len(part)
    return found


def main():
    p = argparse.ArgumentParser(description="Find when the listed rewards were spent")
    p.add_argument("--node", required=True, help="HOST:PORT of a full node's P2P port")
    p.add_argument("--scan-to", type=int, default=160000)
    a = p.parse_args()

    v2 = {int(r["height"]): r for r in b.read_csv("patoshi_v2.csv")}
    removed = {int(r["height"]): r for r in b.read_csv("patoshi_v2_removed.csv")}
    ids = {h: r["coinbase_txid"] for h, r in {**v2, **removed}.items()}
    rewards = {bytes.fromhex(t)[::-1]: h for h, t in ids.items()}

    host, port = a.node.rsplit(":", 1)
    address = (host, int(port))
    b.LAST = max(LATER)
    hashes = b.fetch_headers(address)
    heights = list(range(a.scan_to + 1)) + [h for h in LATER if h > a.scan_to]
    blocks = [(h, hashes[h]) for h in heights]
    parts = [blocks[k:k + 2000] for k in range(0, len(blocks), 2000)]
    spends = []
    with ProcessPoolExecutor(WORKERS) as pool:
        for part in pool.map(scan, [address] * len(parts), parts, [rewards] * len(parts)):
            spends += part
    spends.sort()
    print(f"read {len(blocks)} blocks, found {len(spends)} spent rewards")

    spent_in = {s[3]: (s[0], s[2]) for s in spends}
    by_tx = {}
    for s in spends:
        by_tx.setdefault((s[0], s[2]), []).append(s)
    rows = []
    for (height, txid), group in sorted(by_tx.items()):
        coins = [h for h in v2 if h <= height - MATURITY
                 and (h not in spent_in or spent_in[h][0] > height or spent_in[h] == (height, txid))]
        by_id = {h: n for n, h in enumerate(sorted(coins, key=ids.get), 1)}
        by_tail = {h: n for n, h in enumerate(
            sorted(coins, key=lambda h: bytes.fromhex(ids[h])[::-1], reverse=True), 1)}
        mine = [s[3] for s in group]
        single = len(mine) == 1 and by_id.get(mine[0]) == 1
        several = len(mine) > 1 and all(by_tail.get(h, 10**9) <= 20 for h in mine)
        for _, time, _, h, inputs, others, outs in group:
            if h in DOCUMENTED:
                verdict = "documented"
            elif others == 0 and (single or several):
                verdict = "wallet_order"
            elif h in PROBABLE:
                verdict = "probable"
            elif h in v2 and others == 0:
                verdict = "unclear"
            else:
                verdict = "other_miner"
            rows.append({
                "height": h, "status": v2[h]["status"] if h in v2 else "removed",
                "spent_height": height,
                "spent_utc": datetime.fromtimestamp(time, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "spent_txid": txid, "inputs": inputs, "other_inputs": others, "outputs": outs,
                "coins": len(coins), "id_rank": by_id.get(h, ""), "tail_rank": by_tail.get(h, ""),
                "verdict": verdict})
    b.write_csv("patoshi_spends.csv", list(rows[0]), rows)


if __name__ == "__main__":
    main()
