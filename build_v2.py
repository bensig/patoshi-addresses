#!/usr/bin/env python3
"""
Build version 2 of the Patoshi list.

Block data comes from a Bitcoin node over the P2P protocol, so no RPC password,
REST setting or transaction index is necessary. For every block the script checks
the proof of work, the link to the previous block and the merkle root.

List membership comes from two files of
https://github.com/intangiblecoins/satoshi-blocks (commit 1d1a325, CC BY 4.0):
data/satoshi_blocks.csv and inputs/calibration.csv.

Usage:
    python3 build_v2.py --node HOST:8333 --thorn satoshi_blocks.csv --calibration calibration.csv
"""

import argparse
import csv
import hashlib
import os
import socket
import struct
import time

MAGIC = bytes.fromhex("f9beb4d9")
GENESIS = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"
LAST = 55000
BATCH = 500


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def varint(b, i):
    n = b[i]
    if n < 0xFD:
        return n, i + 1
    size = {0xFD: 2, 0xFE: 4, 0xFF: 8}[n]
    return int.from_bytes(b[i + 1:i + 1 + size], "little"), i + 1 + size


def enc_varint(n):
    return bytes([n]) if n < 0xFD else b"\xfd" + struct.pack("<H", n)


class Peer:
    def __init__(self, host, port):
        self.sock = socket.create_connection((host, port), timeout=30)
        self.stream = self.sock.makefile("rb")
        addr = bytes(26)
        self.send("version", struct.pack("<iQq", 70015, 0, int(time.time())) + addr + addr
                  + os.urandom(8) + b"\x00" + struct.pack("<i?", 0, False))
        self.wait("verack")
        self.send("verack")

    def send(self, cmd, payload=b""):
        self.sock.sendall(MAGIC + cmd.encode().ljust(12, b"\0") + struct.pack("<I", len(payload))
                          + sha256d(payload)[:4] + payload)

    def wait(self, *wanted):
        while True:
            head = self.stream.read(24)
            if len(head) != 24 or head[:4] != MAGIC:
                raise ConnectionError("the node closed the connection or sent bad data")
            cmd = head[4:16].rstrip(b"\0").decode()
            payload = self.stream.read(struct.unpack("<I", head[16:20])[0])
            if sha256d(payload)[:4] != head[20:24]:
                raise ConnectionError("bad message checksum")
            if cmd == "ping":
                self.send("pong", payload)
            elif cmd == "notfound":
                raise LookupError("the node does not have a requested block")
            if cmd in wanted:
                return payload


def fetch_headers(address):
    """Read the headers up to LAST. If the connection fails, connect again and continue."""
    hashes, peer, failures = [bytes.fromhex(GENESIS)[::-1]], None, 0
    while len(hashes) <= LAST:
        try:
            peer = peer or Peer(*address)
            peer.send("getheaders", struct.pack("<I", 70015) + b"\x01" + hashes[-1] + bytes(32))
            msg = peer.wait("headers")
        except OSError:
            failures += 1
            if failures > 20:
                raise
            peer = None
            time.sleep(1)
            continue
        failures = 0
        n, i = varint(msg, 0)
        if not n:
            raise LookupError("the node sent no more headers")
        for _ in range(n):
            header = msg[i:i + 80]
            i += 81
            h = sha256d(header)
            if header[4:36] != hashes[-1]:
                raise ValueError(f"block {len(hashes)} does not link to its parent")
            bits = struct.unpack("<I", header[72:76])[0]
            if int.from_bytes(h, "little") > (bits & 0xFFFFFF) << (8 * ((bits >> 24) - 3)):
                raise ValueError(f"block {len(hashes)} has no valid proof of work")
            hashes.append(h)
    return hashes[:LAST + 1]


def tx_end(b, i):
    """Return the end offset of the transaction at i, and its outputs. Pre-SegWit only."""
    i += 4
    n, i = varint(b, i)
    for _ in range(n):
        size, i = varint(b, i + 36)
        i += size + 4
    n, i = varint(b, i)
    outs = []
    for _ in range(n):
        value = struct.unpack("<q", b[i:i + 8])[0]
        size, i = varint(b, i + 8)
        outs.append((value, b[i:i + size]))
        i += size
    return i + 4, outs


def read_coinbase(block, height):
    n, i = varint(block, 80)
    txids, coinbase = [], None
    for _ in range(n):
        end, outs = tx_end(block, i)
        txids.append(sha256d(block[i:end]))
        coinbase = coinbase or outs
        i = end
    layer = txids
    while len(layer) > 1:
        layer = layer + layer[-1:] if len(layer) % 2 else layer
        layer = [sha256d(layer[k] + layer[k + 1]) for k in range(0, len(layer), 2)]
    if layer[0] != block[36:68] or i != len(block):
        raise ValueError(f"block {height}: bad merkle root or length")
    if len(coinbase) != 1:
        raise ValueError(f"block {height}: expected one coinbase output")
    value, script = coinbase[0]
    if not (len(script) == 67 and script[0] == 65 and script[-1] == 0xAC):
        raise ValueError(f"block {height}: the reward is not pay-to-public-key")
    return {"coinbase_txid": txids[0][::-1].hex(), "vout": 0, "pubkey": script[1:66].hex(),
            "amount_btc": f"{value // 10**8}.{value % 10**8:08d}"}


def fetch_blocks(address, hashes, heights):
    """Read the blocks in batches. If the connection fails, connect again and continue."""
    rows, peer, failures = {}, None, 0
    while len(rows) < len(heights):
        todo = [h for h in heights if h not in rows][:BATCH]
        want = {hashes[h]: h for h in todo}
        try:
            peer = peer or Peer(*address)
            peer.send("getdata", enc_varint(len(want)) + b"".join(struct.pack("<I", 2) + h for h in want))
            while want:
                block = peer.wait("block")
                height = want.pop(sha256d(block[:80]), None)
                if height is not None:
                    rows[height] = {"height": height, "block_hash": hashes[height][::-1].hex(),
                                    **read_coinbase(block, height)}
                    failures = 0
        except OSError as e:
            failures += 1
            if failures > 5:
                raise
            print(f"connection failed after {len(rows)} blocks ({e}); connecting again")
            peer = None
            time.sleep(2 * failures)
    return rows


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{path}: {len(rows)} rows")


def main():
    p = argparse.ArgumentParser(description="Build version 2 of the Patoshi list")
    p.add_argument("--node", required=True, help="HOST:PORT of a full node's P2P port")
    p.add_argument("--v1", default="patoshi_pubkeys_COMPLETE.csv")
    p.add_argument("--thorn", required=True, help="satoshi_blocks.csv")
    p.add_argument("--calibration", required=True, help="calibration.csv")
    a = p.parse_args()

    v1 = {int(r["Block Height"]): r["Address/Pubkey"] for r in read_csv(a.v1)}
    cal = read_csv(a.calibration)
    lists = {
        "thorn": {int(r["height"]) for r in read_csv(a.thorn)},
        "grogan": {int(r["height"]) for r in cal if r["grogan"] in ("high", "med")},
        "wicked": {int(r["height"]) for r in cal if r["wicked"] == "1"},
    }
    newer = set().union(*lists.values())

    host, port = a.node.rsplit(":", 1)
    address = (host, int(port))
    hashes = fetch_headers(address)
    rows = fetch_blocks(address, hashes, sorted(newer | v1.keys()))

    bad = [h for h, key in v1.items() if rows[h]["pubkey"] != key.lower()]
    if bad:
        raise ValueError(f"version 1 keys that differ from the chain: {bad}")

    for h, r in rows.items():
        r.update({name: int(h in blocks) for name, blocks in lists.items()}, v1=int(h in v1))
        r["status"] = "consensus" if all(h in b for b in lists.values()) else "disputed"
    base = ["height", "block_hash", "coinbase_txid", "vout", "pubkey", "amount_btc"]
    write_csv("patoshi_v2.csv", base + ["status", "thorn", "grogan", "wicked", "v1"],
              [rows[h] for h in sorted(newer)])
    write_csv("patoshi_v2_removed.csv", base,
              [{k: rows[h][k] for k in base} for h in sorted(v1.keys() - newer)])


if __name__ == "__main__":
    main()
