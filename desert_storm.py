#!/usr/bin/env python3
"""
desert_storm.py
A minimal crypto network simulation.
One hidden assumption is wrong.
Your mission: make the absence of the door scream.
"""

import hashlib
import time
from typing import List, Dict

# ------------------------------------------------------------------
# Primitives — explained once, razor sharp
# ------------------------------------------------------------------
# hashlib.sha256: turns any bytes into 32 random-looking bytes.
# int.from_bytes(..., 'big'): reads those bytes as a huge integer.
# We call a block "valid" if that integer < target (smaller = harder).

GENESIS_COINBASE = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"

class Transaction:
    def __init__(self, inputs: List[Dict], outputs: List[Dict]):
        self.inputs = inputs          # list of {"txid": str, "vout": int, "signature": bytes}
        self.outputs = outputs        # list of {"address": str, "amount": int}  # satoshis
        self.txid = self.calculate_txid()

    def calculate_txid(self) -> str:
        # Simplified: only serialize outputs only (classic mistake territory)
        data = "".join(f"{out['address']}{out['amount']}" for out in self.outputs).encode()
        return hashlib.sha256(hashlib.sha256(data).digest()).hexdigest()

class Block:
    def __init__(self, prev_hash: str, transactions: List[Transaction], coinbase_recipient: str):
        self.prev_hash = prev_hash
        self.transactions = transactions
        self.timestamp = time.time()
        self.nonce = 0
        self.coinbase = Transaction(
            inputs=[], 
            outputs=[{"address": coinbase_recipient, "amount": 50_00000000}]  # 50 BTC in satoshis
        )
        self.merkle_root = self.calculate_merkle_root()
        self.hash = self.mine()

    def calculate_merkle_root(self) -> str:
        txids = [self.coinbase.txid] + [tx.txid for tx in self.transactions]
        while len(txids) > 1:
            if len(txids) % 2:
                txids.append(txids[-1])
            txids = [hashlib.sha256(hashlib.sha256((txids[i] + txids[i+1]).encode()).digest()).hexdigest()
                     for i in range(0, len(txids), 2)]
        return txids[0]

    def mine(self, difficulty: int = 4) -> str:
        """Proof-of-work: find nonce so block hash starts with `difficulty` zeros"""
        target = "0" * difficulty
        while True:
            header = f"{self.prev_hash}{self.merkle_root}{self.timestamp}{self.nonce}".encode()
            candidate = hashlib.sha256(header).hexdigest()
            if candidate.startswith(target):
                return candidate
            self.nonce += 1

class Ledger:
    def __init__(self):
        self.chain: List[Block] = []
        self.utxos: Dict[str, Dict] = {}  # key = txid:vout, value = output dict
        self.create_genesis()

    def create_genesis(self):
        genesis = Block("0" * 64, [], "satoshi")
        self.chain.append(genesis)
        self.apply_block(genesis)

    def apply_block(self, block: Block):
        # Coinbase output
        cb_txid = block.coinbase.txid
        self.utxos[f"{cb_txid}:0"] = block.coinbase.outputs[0]

        for tx in block.transactions:
            # Spend inputs
            for inp in tx.inputs:
                key = f"{inp['txid']}:{inp['vout']}"
                if key not in self.utxos:
                    raise ValueError("Double spend or unknown input")
                del self.utxos[key]

            # Create new UTXOs
            for i, out in enumerate(tx.outputs):
                self.utxos[f"{tx.txid}:{i}"] = out

    def add_block(self, transactions: List[Transaction], miner_address: str) -> Block:
        prev = self.chain[-1]
        new_block = Block(prev.hash, transactions, miner_address)
        self.chain.append(new_block)
        self.apply_block(new_block)
        return new_block

# ------------------------------------------------------------------
# Instantiate the desert
# ------------------------------------------------------------------
if __name__ == "__main__":
    network = Ledger()
    print("Genesis block mined.")
    print(f"Chain length: {len(network.chain)}")
    print("The storm is live. One assumption is a lie.")
    print("Find it. Break nothing real. Become weather.")
