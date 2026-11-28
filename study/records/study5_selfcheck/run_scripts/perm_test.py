"""Exact two-sided permutation test on the difference in mean recall (plan section 5).
usage: python3 perm_test.py <a1,a2,...> <b1,b2,...>   prints mean A, mean B, difference, splits, p.
p = share of all splits of the pooled values into groups of the same sizes whose absolute
difference in means is at least the observed one."""
import sys
from itertools import combinations

def perm(a, b):
    pool = a + b; n, na = len(pool), len(a); tot = sum(pool)
    obs = abs(sum(a) / na - sum(b) / len(b)); hit = cnt = 0
    for idx in combinations(range(n), na):
        sa = sum(pool[i] for i in idx)
        cnt += 1
        if abs(sa / na - (tot - sa) / (n - na)) >= obs - 1e-12: hit += 1
    return sum(a) / na, sum(b) / len(b), cnt, hit / cnt

if __name__ == "__main__":
    if len(sys.argv) == 1:      # self-check
        assert perm([1, 1, 1], [0, 0, 0])[2:] == (20, 0.1)          # only the 2 extreme splits of 20
        assert perm([0.5] * 10, [0.5] * 10)[2:] == (184756, 1.0)
        print("self-check ok"); sys.exit()
    a = [float(x) for x in sys.argv[1].split(",")]; b = [float(x) for x in sys.argv[2].split(",")]
    ma, mb, cnt, p = perm(a, b)
    print(f"n_A={len(a)} n_B={len(b)} mean_A={ma:.4f} mean_B={mb:.4f} diff_A_minus_B={ma-mb:+.4f} splits={cnt} p={p:.6f}")
