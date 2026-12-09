import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "payload", "usr", "lib", "royalos"))
from poker import *

def H(s): return s.split()
assert best_hand(H("As Ks"), H("Qs Js Ts 2d 3c")) == 9
assert best_hand(H("9s 8s"), H("7s 6s 5s 2d 3c")) == 8
assert best_hand(H("9s 9h"), H("9d 9c 5s 2d 3c")) == 7
assert best_hand(H("9s 9h"), H("9d 5c 5s 2d 3c")) == 6
assert best_hand(H("As 9s"), H("2s 6s Ks 2d 3c")) == 5
assert best_hand(H("As 2d"), H("3s 4h 5c Kd Kc")) == 4   # wheel
assert best_hand(H("9s 9h"), H("9d 5c 4s 2d 3c")) == 3
assert best_hand(H("9s 9h"), H("5d 5c Ks 2d 3c")) == 2
assert best_hand(H("9s 9h"), H("Ad 5c Ks 2d 3c")) == 1
assert best_hand(H("9s 7h"), H("Ad 5c Ks 2d 3c")) == 0
d = new_deck(); assert len(set(d)) == 52
p, b = deal(); assert len({c for x in p for c in x} | set(b)) == 13
print("Unit test evaluasi: OK")

def pre(pr):
    a, b = sorted((RANKS.index(c[0]) for c in pr), reverse=True)
    return (100 + a if a == b else a + b / 13 + (3 if pr[0][1] == pr[1][1] else 0) + (2 if a - b <= 2 else 0))

rng = random.Random(1); N = 40000
cnt = [0] * 10; rand_sum = best_sum = 0
for _ in range(N):
    pairs, board = deal(rng)
    cats = [best_hand(x, board) for x in pairs]
    cnt[cats[0]] += 1                      # pasangan acak (= peluang poker asli)
    rand_sum += PERF[cats[0]]
    best_sum += PERF[cats[max(range(4), key=lambda i: pre(pairs[i]))]]
print("Distribusi (pilih acak):")
for i in range(9, -1, -1):
    print(f"  {HAND_NAMES[i]:16s} {cnt[i]/N*100:6.2f}%")
print(f"Rata-rata performa, pilih acak     : {rand_sum/N:.1f}%")
print(f"Rata-rata performa, pilih heuristik: {best_sum/N:.1f}%")
