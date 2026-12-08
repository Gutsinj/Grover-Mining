import hashlib
import random
from dataclasses import dataclass, field


def sha256(data):
    return hashlib.sha256(data).digest()


def leading_zero_bits(digest):
    count = 0
    for byte in digest:
        if byte == 0:
            count += 8
            continue
        count += 8 - byte.bit_length()
        break
    return count


def merkle_root(transactions):
    if not transactions:
        return sha256(b"").hex()
    level = [sha256(tx.encode()) for tx in transactions]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = [sha256(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0].hex()


@dataclass
class Block:
    index: int
    prev_hash: str
    transactions: list
    timestamp: int
    nonce: int = None
    root: str = field(init=False)

    def __post_init__(self):
        self.root = merkle_root(self.transactions)

    def header(self, nonce):
        return f"{self.index}|{self.prev_hash}|{self.root}|{self.timestamp}|{nonce}".encode()

    def hash(self, nonce=None):
        if nonce is None:
            nonce = self.nonce
        return sha256(self.header(nonce))


def is_valid(block, nonce, d):
    return leading_zero_bits(block.hash(nonce)) >= d


def valid_nonces(block, n, d):
    return [x for x in range(2**n) if is_valid(block, x, d)]


def mine_classical(block, n, d, rng=random):
    # random guesses with replacement, so every hash has the same chance p = M/N
    hashes = 0
    while True:
        nonce = rng.randrange(2**n)
        hashes += 1
        if is_valid(block, nonce, d):
            return nonce, hashes


def block_with_m(index, prev_hash, transactions, n, d, m, timestamp=0, max_tries=100000):
    # bump the timestamp until the header has exactly m valid nonces
    for t in range(timestamp, timestamp + max_tries):
        block = Block(index, prev_hash, transactions, t)
        if len(valid_nonces(block, n, d)) == m:
            return block
    raise ValueError("no header found with that many valid nonces")


class Blockchain:
    def __init__(self, n, d):
        self.n = n
        self.d = d
        genesis = Block(0, "0" * 64, ["genesis"], 0, nonce=0)
        self.blocks = [genesis]

    @property
    def tip(self):
        return self.blocks[-1]

    def next_block(self, transactions, timestamp):
        return Block(len(self.blocks), self.tip.hash().hex(), transactions, timestamp)

    def add(self, block):
        if block.prev_hash != self.tip.hash().hex():
            raise ValueError("block does not extend the tip")
        if not is_valid(block, block.nonce, self.d):
            raise ValueError("invalid proof of work")
        self.blocks.append(block)

    def verify(self):
        for prev, block in zip(self.blocks, self.blocks[1:]):
            if block.prev_hash != prev.hash().hex() or not is_valid(block, block.nonce, self.d):
                return False
        return True
