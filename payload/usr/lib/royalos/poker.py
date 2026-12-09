"""Mesin poker RoyalOS: dek, pembagian, evaluasi 5 kartu terbaik dari 7."""
import random
from collections import Counter
from itertools import combinations

RANKS = "23456789TJQKA"
SUITS = "shdc"
HAND_NAMES = ["High Card", "Pair", "Two Pair", "Three of a Kind", "Straight",
              "Flush", "Full House", "Four of a Kind", "Straight Flush", "Royal Flush"]
# Persentase performa game per peringkat (usulan, tabel 1.5.5) - dikalibrasi saat pengujian
PERF = [10, 25, 40, 50, 60, 70, 80, 90, 95, 100]


def new_deck(rng=None):
    deck = [r + s for r in RANKS for s in SUITS]
    (rng or random.SystemRandom()).shuffle(deck)
    return deck


def deal(rng=None):
    """4 pasang kartu (2 kartu) + 5 kartu tengah, semuanya unik."""
    d = new_deck(rng)
    return [d[i * 2:i * 2 + 2] for i in range(4)], d[8:13]


def eval5(cards):
    vals = sorted((RANKS.index(c[0]) + 2 for c in cards), reverse=True)
    flush = len({c[1] for c in cards}) == 1
    uniq = sorted(set(vals), reverse=True)
    high = None
    if len(uniq) == 5:
        if uniq[0] - uniq[4] == 4:
            high = uniq[0]
        elif uniq == [14, 5, 4, 3, 2]:  # wheel A-2-3-4-5
            high = 5
    groups = sorted(Counter(vals).items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    shape = [g[1] for g in groups]
    order = tuple(g[0] for g in groups)
    if high and flush:
        return (9 if high == 14 else 8, (high,))
    if shape == [4, 1]:
        return (7, order)
    if shape == [3, 2]:
        return (6, order)
    if flush:
        return (5, tuple(vals))
    if high:
        return (4, (high,))
    if shape == [3, 1, 1]:
        return (3, order)
    if shape == [2, 2, 1]:
        return (2, order)
    if shape == [2, 1, 1, 1]:
        return (1, order)
    return (0, tuple(vals))


def best_hand(pair, board):
    """Mengembalikan peringkat (0..9) kombinasi terbaik dari 7 kartu."""
    return max(eval5(c) for c in combinations(list(pair) + list(board), 5))[0]
