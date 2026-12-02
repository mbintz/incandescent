#!/usr/bin/env python3
"""
Collaborative Interleaved Decoded Quantum Interferometry (IDQI)
Full exact quantum statevector simulator, collaborative Hankel IRS decoder,
Fourier-flatness verifier, and publication figure generator.
"""

import math
from itertools import combinations, product
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ==============================================================================
# 1. FINITE FIELD ARITHMETIC: F_p (prime) AND F_8 = F_2[x]/(x^3 + x + 1)
# ==============================================================================

class GF8:
    """Exact arithmetic in F_8 = F_2[x]/(x^3 + x + 1), elements 0..7 as bitmasks."""
    q = 8
    # Precompute mul and inv tables
    mul_tab = np.zeros((8, 8), dtype=int)
    for _a in range(8):
        for _b in range(8):
            _res = 0
            _aa, _bb = _a, _b
            for _ in range(3):
                if _bb & 1:
                    _res ^= _aa
                _aa <<= 1
                if _aa & 8:
                    _aa ^= 0b1011  # x^3 + x + 1
                _bb >>= 1
            mul_tab[_a, _b] = _res

    inv_tab = np.zeros(8, dtype=int)
    for _a in range(1, 8):
        for _b in range(1, 8):
            if mul_tab[_a, _b] == 1:
                inv_tab[_a] = _b

    @classmethod
    def add(cls, a, b):
        return a ^ b

    @classmethod
    def sub(cls, a, b):
        return a ^ b

    @classmethod
    def neg(cls, a):
        return a

    @classmethod
    def mul(cls, a, b):
        return int(cls.mul_tab[a, b])

    @classmethod
    def pow(cls, a, e):
        res = 1
        base = int(a)
        while e > 0:
            if e & 1:
                res = int(cls.mul_tab[res, base])
            base = int(cls.mul_tab[base, base])
            e >>= 1
        return res

    @classmethod
    def trace(cls, a):
        # Tr_{F_8/F_2}(a) = a + a^2 + a^4
        a2 = int(cls.mul_tab[a, a])
        a4 = int(cls.mul_tab[a2, a2])
        return (a ^ a2 ^ a4) & 1


def solve_linear_gf8(A, b):
    rows, cols = A.shape
    M = np.concatenate([A.copy(), b.reshape(-1, 1).copy()], axis=1)
    r_idx = 0
    pivots = []
    mul_t = GF8.mul_tab
    inv_t = GF8.inv_tab
    for c in range(cols):
        piv = None
        for rr in range(r_idx, rows):
            if M[rr, c] != 0:
                piv = rr
                break
        if piv is None:
            continue
        if piv != r_idx:
            M[[r_idx, piv]] = M[[piv, r_idx]]
        iv = inv_t[M[r_idx, c]]
        M[r_idx] = mul_t[M[r_idx], iv]
        for rr in range(rows):
            if rr != r_idx and M[rr, c] != 0:
                fac = M[rr, c]
                M[rr] ^= mul_t[M[r_idx], fac]
        pivots.append(c)
        r_idx += 1
    for rr in range(r_idx, rows):
        if M[rr, cols] != 0:
            return "none", None
    if len(pivots) < cols:
        return "multiple", None
    return "unique", M[:cols, cols]


def collaborative_irs_decode_gf8(S_mat, max_t, alphas):
    r_ch, k_dim = S_mat.shape
    if np.all(S_mat == 0):
        return True, (), ()
    mul_t = GF8.mul_tab
    for t in range(1, max_t + 1):
        n_eq = r_ch * (k_dim - t)
        if n_eq < t:
            continue
        A = np.zeros((n_eq, t), dtype=int)
        b = np.zeros(n_eq, dtype=int)
        row = 0
        for c in range(r_ch):
            for a in range(k_dim - t):
                A[row] = S_mat[c, a:a + t]
                b[row] = S_mat[c, a + t]  # char 2: -x = x
                row += 1
        st, sol = solve_linear_gf8(A, b)
        if st != "unique":
            continue
        lam = [1] + [int(sol[t - 1 - j]) for j in range(t)]
        E = []
        for idx, al in enumerate(alphas):
            val = 0
            for d in range(t + 1):
                val = int(mul_t[val, al]) ^ lam[d]
            if val == 0:
                E.append(idx)
        if len(E) != t:
            continue
        V = np.array([[GF8.pow(int(alphas[i]), j) for i in E] for j in range(k_dim)], dtype=int)
        vals = np.zeros((t, r_ch), dtype=int)
        ok = True
        for c in range(r_ch):
            stc, xc = solve_linear_gf8(V, S_mat[c])
            if stc != "unique":
                ok = False
                break
            vals[:, c] = xc
        if not ok or any(np.all(vals[idx] == 0) for idx in range(t)):
            continue
        return True, tuple(E), tuple(tuple(int(v) for v in vals[idx]) for idx in range(t))
    return False, None, None


def solve_linear_mod_p(A, b, p, inv_tab):
    rows, cols = A.shape
    M = np.concatenate([A % p, (b % p).reshape(-1, 1)], axis=1).astype(np.int64)
    r_idx = 0
    pivots = []
    for c in range(cols):
        piv = None
        for rr in range(r_idx, rows):
            if M[rr, c] % p != 0:
                piv = rr
                break
        if piv is None:
            continue
        if piv != r_idx:
            M[[r_idx, piv]] = M[[piv, r_idx]]
        iv = inv_tab[int(M[r_idx, c] % p)]
        M[r_idx] = (M[r_idx] * iv) % p
        for rr in range(rows):
            if rr != r_idx and M[rr, c] != 0:
                M[rr] = (M[rr] - M[rr, c] * M[r_idx]) % p
        pivots.append(c)
        r_idx += 1
    for rr in range(r_idx, rows):
        if M[rr, cols] % p != 0:
            return "none", None
    if len(pivots) < cols:
        return "multiple", None
    return "unique", M[:cols, cols] % p


def collaborative_irs_decode_mod_p(S_mat, max_t, alphas, p, inv_tab):
    r_ch, k_dim = S_mat.shape
    if np.all(S_mat == 0):
        return True, (), ()
    for t in range(1, max_t + 1):
        n_eq = r_ch * (k_dim - t)
        if n_eq < t:
            continue
        A = np.zeros((n_eq, t), dtype=np.int64)
        b = np.zeros(n_eq, dtype=np.int64)
        row = 0
        for c in range(r_ch):
            for a in range(k_dim - t):
                A[row] = S_mat[c, a:a + t]
                b[row] = (-S_mat[c, a + t]) % p
                row += 1
        st, sol = solve_linear_mod_p(A, b, p, inv_tab)
        if st != "unique":
            continue
        lam = [1] + [int(sol[t - 1 - j]) for j in range(t)]
        E = []
        for idx, al in enumerate(alphas):
            val = 0
            for d in range(t + 1):
                val = (val * int(al) + lam[d]) % p
            if val == 0:
                E.append(idx)
        if len(E) != t:
            continue
        V = np.array([[pow(int(alphas[i]), j, p) for i in E] for j in range(k_dim)], dtype=np.int64)
        vals = np.zeros((t, r_ch), dtype=np.int64)
        ok = True
        for c in range(r_ch):
            stc, xc = solve_linear_mod_p(V, S_mat[c], p, inv_tab)
            if stc != "unique":
                ok = False
                break
            vals[:, c] = xc
        if not ok or any(np.all(vals[idx] == 0) for idx in range(t)):
            continue
        return True, tuple(E), tuple(tuple(int(v) for v in vals[idx]) for idx in range(t))
    return False, None, None


def ideal_tridiag(m, ell, rho):
    H = np.zeros((ell + 1, ell + 1))
    for t in range(ell + 1):
        H[t, t] = m * rho + t * (1.0 - 2.0 * rho)
        if t < ell:
            off = math.sqrt(rho * (1.0 - rho)) * math.sqrt((t + 1) * (m - t))
            H[t, t + 1] = off
            H[t + 1, t] = off
    evals, evecs = np.linalg.eigh(H)
    return float(evals[-1]), evecs[:, -1]


def fwht_inplace(a):
    r"""Exact unitary Walsh-Hadamard transform (H^{\otimes n}) on 1D array of length 2^n."""
    n = len(a)
    h = 1
    while h < n:
        a_view = a.reshape(-1, 2 * h)
        x = a_view[:, :h].copy()
        y = a_view[:, h:].copy()
        a_view[:, :h] = x + y
        a_view[:, h:] = x - y
        h <<= 1
    a /= math.sqrt(n)
    return a


# ==============================================================================
# 2. EXPERIMENT 1: EXACT 262,144-STATE HADAMARD-ONLY BENT-PREDICATE IDQI (F_8^2)
#    q=8, m=7, k=3, r=2 (18 qubits! Depth-1 Hadamard QFT! Exact kappa = 1.0000!)
# ==============================================================================

def run_gf8_bent_experiment():
    print("=" * 78)
    print("EXPERIMENT 1: EXACT 262,144-STATE (18-QUBIT) HADAMARD-ONLY BENT IDQI ON F_8^2")
    print("=" * 78)
    q, m, k, r = 8, 7, 3, 2
    alphas = np.arange(1, m + 1, dtype=int)  # all 7 nonzero elements of F_8
    rng = np.random.default_rng(2026)

    # Build Maiorana-McFarland bent predicates on F_8 x F_8:
    #   S_i = {(y0, y1) : Tr(y0 * pi_i(y1) + h_i(y1)) == 0}  (using inverse/nonlinear S-box pi_i)
    # Wait: Tr(x * pi(y)) = 0 for x=0 gives 0 for all y (size 8), and for each y with pi(y)!=0
    # half of x give 0 -> total size: if pi(y0)=0 at ONE y0 and h(y0)=0, size = 8 + 7*4 = 36 (bent: 32 + 4 = 36, rho = 36/64 = 9/16!).
    # Wait: if h(y0)=1 at the unique y0 where pi(y0)=0, size = 0 + 7*4 = 28 (bent: 32 - 4 = 28, rho = 28/64 = 7/16!).
    # Let's use size 28 (rho = 7/16 = 0.4375) for ALL i -> EXACTLY CONSTANT |hat_tg(u)|^2 = 1/63 (kappa = 1.000000!)
    # Check: Tr(y0 * pi_i(y1)) is bent on F_2^6! Every Walsh-Hadamard coeff of (-1)^f is +-1/8!
    # Therefore for centered tg = (ind - rho)/sqrt(rho(1-rho)), EVERY nonzero u in F_2^6 has
    # EXACTLY |hat_tg(u)|^2 = 1 / 63  (kappa = 1.000000000000)!!
    inds = []
    phi_vecs = []
    # Trace pairing on F_8: <u, y> = Tr(u * y) in F_2!
    # Note: in F_8 = F_2[x]/(x^3+x+1), let us verify the dual basis for Tr(u*y) so we can use FWHT directly!
    # Tr(1)=1, Tr(x)=0, Tr(x^2)=0, Tr(x^3)=Tr(x+1)=1, Tr(x^4)=0, Tr(x^5)=Tr(x^2+x+1)=1, Tr(x^6)=Tr(x^2+1)=1.
    # For a polynomial f(X) = c0 + c1 X + c2 X^2, Tr(u * f(alpha)) = Tr((u)*c0 + (u*alpha)*c1 + (u*alpha^2)*c2).
    # In bit-dot-product form: Tr(u * y) = bit_dot(T_mat @ u_bits, y_bits) where T_mat is invertible 3x3 over F_2!
    T_map = np.zeros(8, dtype=int)
    for u in range(8):
        # T_map[u] is the 3-bit vector v such that (v . y_bits) mod 2 == Tr(u * y) for all y in 0..7
        v = 0
        for bit in range(3):
            if GF8.trace(GF8.mul(u, 1 << bit)):
                v |= (1 << bit)
        T_map[u] = v
    assert len(set(T_map)) == 8  # invertible linear bijection on F_2^3!

    # Build exact 6-qubit Walsh-Hadamard matrix in Trace pairing: W_tr[u0, u1, y0, y1] = (-1)^(Tr(u0*y0) ^ Tr(u1*y1)) / 8
    rho = 28.0 / 64.0
    for i in range(m):
        # Nonlinear bijection pi_i on F_8: pi_i(y) = inv(y ^ a_i) ^ b_i (with inv(0)=0, classic AES-like cubic/inverse S-box!)
        a_sh = int(rng.integers(0, 8))
        b_sh = int(rng.integers(0, 8))
        h_tab = rng.integers(0, 2, size=8)
        pi_tab = [int(GF8.inv_tab[y ^ a_sh]) ^ b_sh for y in range(8)]
        # Enforce h_tab[y_zero] = 1 where pi_tab[y_zero] == 0 so exact size is 28 (rho = 28/64 = 7/16)
        y_zero = pi_tab.index(0)
        h_tab[y_zero] = 1
        ind = np.zeros((8, 8), dtype=float)
        for y0 in range(8):
            for y1 in range(8):
                bit = GF8.trace(GF8.mul(y0, pi_tab[y1])) ^ int(h_tab[y1])
                if bit == 0:
                    ind[y0, y1] = 1.0
        assert int(ind.sum()) == 28
        inds.append(ind)
        # Centered normalized function tg(y0, y1)
        tg = (ind - rho) / math.sqrt(rho * (1.0 - rho))
        # Compute Trace-Fourier transform: hat(u0, u1) = (1/64) sum_{y0, y1} tg(y0, y1) (-1)^{Tr(u0 y0 + u1 y1)}
        # Use bit-dot FWHT via T_map!
        arr = tg.reshape(64).copy()
        fwht_inplace(arr)
        arr /= 8.0  # now arr[(v0<<3)|v1] = (1/64) sum (-1)^{v0.y0 + v1.y1} tg(y0, y1), sum |arr|^2 = 1/64? Wait:
        # Check Parseval: sum_{y} tg(y)^2 = 64. Unitary FWHT preserves sum sq = 64. Dividing by 8 gives sum sq = 1!
        hat = np.zeros((8, 8), dtype=float)
        for u0 in range(8):
            v0 = T_map[u0]
            for u1 in range(8):
                v1 = T_map[u1]
                hat[u0, u1] = arr[(v0 << 3) | v1]
        assert abs(hat[0, 0]) < 1e-12
        assert abs(np.sum(hat**2) - 1.0) < 1e-12
        phi_vecs.append(hat)

    kappas = [float(np.max(h.ravel()[1:]**2) * 63.0) for h in phi_vecs]
    print(f"Maiorana-McFarland bent predicates on F_8^2: size=28/64 (rho={rho:.4f}), EXACT flatness kappa={max(kappas):.12f}")

    # Precompute Vandermonde H_RS (k x m) over F_8
    H_RS = np.array([[GF8.pow(int(alphas[i]), j) for i in range(m)] for j in range(k)], dtype=int)

    # Precompute exact score table for ALL 8^6 = 262,144 polynomial curves (c0,c1,c2,d0,d1,d2)!
    # Map 18-bit index idx = (c0<<15)|(c1<<12)|(c2<<9)|(d0<<6)|(d1<<3)|d2
    N_states = 8**6
    idx_all = np.arange(N_states, dtype=np.int32)
    c0 = (idx_all >> 15) & 7
    c1 = (idx_all >> 12) & 7
    c2 = (idx_all >> 9) & 7
    d0 = (idx_all >> 6) & 7
    d1 = (idx_all >> 3) & 7
    d2 = idx_all & 7
    mul_t = GF8.mul_tab
    scores = np.zeros(N_states, dtype=np.int32)
    for i in range(m):
        al = int(alphas[i])
        al2 = int(mul_t[al, al])
        y0 = c0 ^ mul_t[c1, al] ^ mul_t[c2, al2]
        y1 = d0 ^ mul_t[d1, al] ^ mul_t[d2, al2]
        scores += inds[i][y0, y1].astype(np.int32)

    class_interp = k + (m - k) * rho
    print(f"Exact landscape over all {N_states:,} curves: mean={scores.mean():.4f}, max={scores.max()}/{m}, count(max)={(scores==scores.max()).sum()}")
    print(f"Classical interpolation (k=3 exact + 4 random): {class_interp:.4f}/{m} ({class_interp/m*100:.2f}%)")

    # Note: in Trace pairing, phase for curve (c0,c1,c2,d0,d1,d2) and syndrome (s00,s01,s02,s10,s11,s12) is
    #   (-1)^{sum_{a,j} Tr(s_{a,j} * coeff_{a,j})} = (-1)^{sum_{a,j} bit_dot(T_map[s_{a,j}], coeff_{a,j})}!
    # So mapping each syndrome coord s -> T_map[s] and applying 18-qubit FWHT H^{\otimes 18} gives the EXACT quantum output state!
    nonzeros = [(a, b) for a in range(8) for b in range(8) if not (a == 0 and b == 0)]
    results = {}

    for ell in [1, 2]:
        lam_ideal, w = ideal_tridiag(m, ell, rho)
        synd_state = np.zeros(N_states, dtype=np.float64)
        good_prob = 0.0
        fail_prob = 0.0

        for t in range(ell + 1):
            wt = w[t] / math.sqrt(math.comb(m, t))
            if t == 0:
                synd_state[0] += wt
                good_prob += wt * wt
                continue
            for E in combinations(range(m), t):
                for vals in product(nonzeros, repeat=t):
                    amp = wt
                    for idx_pos, i_site in enumerate(E):
                        amp *= phi_vecs[i_site][vals[idx_pos][0], vals[idx_pos][1]]
                    p_err = amp * amp
                    S_mat = np.zeros((r, k), dtype=int)
                    for idx_pos, i_site in enumerate(E):
                        v0, v1 = vals[idx_pos]
                        for j in range(k):
                            h_ji = H_RS[j, i_site]
                            S_mat[0, j] ^= mul_t[v0, h_ji]
                            S_mat[1, j] ^= mul_t[v1, h_ji]
                    ok, dec_E, dec_vals = collaborative_irs_decode_gf8(S_mat, ell, alphas)
                    if ok and dec_E == E and dec_vals == vals:
                        v_idx = (
                            (T_map[S_mat[0, 0]] << 15)
                            | (T_map[S_mat[0, 1]] << 12)
                            | (T_map[S_mat[0, 2]] << 9)
                            | (T_map[S_mat[1, 0]] << 6)
                            | (T_map[S_mat[1, 1]] << 3)
                            | T_map[S_mat[1, 2]]
                        )
                        synd_state[v_idx] += amp
                        good_prob += p_err
                    else:
                        fail_prob += p_err

        # Apply exact 18-qubit Hadamard layer H^{\otimes 18}!
        psi_f = synd_state.copy()
        fwht_inplace(psi_f)
        probs = psi_f * psi_f
        probs_cond = probs / probs.sum()
        exp_score = float(np.sum(probs_cond * scores))
        score_hist = np.array([float(probs_cond[scores == s].sum()) for s in range(m + 1)])
        print(f"\n  ell = {ell} ({'Standard DQI <= k/2' if ell == 1 else 'IDQI SUPER-DISTANCE > k/2!!'}):")
        print(f"    Ideal tridiag E[score] : {lam_ideal:.4f}/{m} ({lam_ideal/m*100:.2f}%)")
        print(f"    EXACT quantum E[score] : {exp_score:.4f}/{m} ({exp_score/m*100:.2f}%)")
        print(f"    Unique-decode fidelity : {good_prob:.4f} (fail/coll mass = {fail_prob:.4f})")
        print(f"    P(score >= 6/7)        : {(score_hist[6]+score_hist[7])*100:.2f}%   |   P(PERFECT 7/7) = {score_hist[7]*100:.2f}%")
        results[ell] = {
            "ideal": lam_ideal,
            "exact": exp_score,
            "fidelity": good_prob,
            "hist": score_hist,
        }

    rand_hist = np.array([float((scores == s).mean()) for s in range(m + 1)])
    # Classical interpolation score distribution: k exact + Bin(m-k, rho)
    interp_hist = np.zeros(m + 1)
    for j in range(m - k + 1):
        interp_hist[k + j] = math.comb(m - k, j) * (rho**j) * ((1.0 - rho)**(m - k - j))
    results["rand_hist"] = rand_hist
    results["interp_hist"] = interp_hist
    results["class_interp"] = class_interp
    results["m"] = m
    return results


# ==============================================================================
# 3. EXPERIMENT 2: LARGE-SCALE COLLABORATIVE DECODING VERIFICATION (p=61, m=50)
# ==============================================================================

def run_large_scale_decoder_test():
    print("\n" + "=" * 78)
    print("EXPERIMENT 2: LARGE-SCALE COLLABORATIVE IRS DECODING (p=61, m=50, k=26)")
    print("=" * 78)
    p, m, k = 61, 50, 26
    inv_tab = [0] + [pow(x, p - 2, p) for x in range(1, p)]
    alphas = np.arange(1, m + 1, dtype=np.int64)
    H_RS = np.array([[pow(int(a), j, p) for a in alphas] for j in range(k)], dtype=np.int64)
    rows_out = []
    for r in [1, 2, 3, 5, 8]:
        t = (r * k) // (r + 1)
        rng = np.random.default_rng(700 + r)
        n_trials = 250
        succ = 0
        for _ in range(n_trials):
            E = np.sort(rng.choice(m, size=t, replace=False))
            vals = rng.integers(0, p, size=(t, r), dtype=np.int64)
            for idx in range(t):
                while np.all(vals[idx] == 0):
                    vals[idx] = rng.integers(0, p, size=r, dtype=np.int64)
            S_mat = (vals.T @ H_RS[:, E].T) % p
            n_eq = r * (k - t)
            A = np.zeros((n_eq, t), dtype=np.int64)
            b = np.zeros(n_eq, dtype=np.int64)
            row = 0
            for c in range(r):
                for a in range(k - t):
                    A[row] = S_mat[c, a:a + t]
                    b[row] = (-S_mat[c, a + t]) % p
                    row += 1
            st, sol = solve_linear_mod_p(A, b, p, inv_tab)
            if st != "unique":
                continue
            lam = [1] + [int(sol[t - 1 - j]) for j in range(t)]
            E_dec = []
            for idx_a, al in enumerate(alphas):
                v = 0
                for d in range(t + 1):
                    v = (v * int(al) + lam[d]) % p
                if v == 0:
                    E_dec.append(idx_a)
            if tuple(E_dec) == tuple(E):
                succ += 1
        lam_frac = t / m
        score = (math.sqrt(lam_frac * 0.5) + math.sqrt((1.0 - lam_frac) * 0.5))**2 if lam_frac <= 0.5 else 1.0
        Delta = r * (k - t) - t
        print(f"  r={r:2d}: t={t:2d}/{m} ({t/(k/2):.2f}x half-dist, Delta={Delta:2d}) | decode={succ}/{n_trials} ({succ/n_trials*100:.1f}%) | E[score]={score*100:.2f}%")
        rows_out.append((r, t, succ / n_trials, score))
    return rows_out


# ==============================================================================
# 4. GENERATE PUBLICATION-GRADE FIGURE (idqi_performance.png)
# ==============================================================================

def make_figure(gf8_res):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 10.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=220)

    # --- Panel A: Phase Diagram (Satisfaction Fraction vs Code Rate R, rho = 1/2) ---
    R = np.linspace(0.01, 0.99, 500)
    rho = 0.5

    def semi(lam):
        lam_c = np.minimum(lam, 1.0 - rho)
        return (np.sqrt(lam_c * (1.0 - rho)) + np.sqrt((1.0 - lam_c) * rho))**2

    s_interp = R + (1.0 - R) * rho
    s_dqi = semi(0.5 * R)
    s_gs = semi(1.0 - np.sqrt(1.0 - R))  # Guruswami-Sudan Johnson bound (arXiv:2607.14650)
    s_r2 = semi((2.0 / 3.0) * R)
    s_r3 = semi((3.0 / 4.0) * R)
    s_r5 = semi((5.0 / 6.0) * R)
    s_rinf = semi(R)

    ax1.fill_between(R, s_interp, s_rinf, color="#dbeafe", alpha=0.45, label="IDQI advantage over classical interpolation")
    ax1.plot(R, s_interp, "--", color="#64748b", lw=2.0, label="Classical interpolation  $(1+R)/2$")
    ax1.plot(R, s_dqi, "-", color="#2563eb", lw=2.2, label="Standard DQI  ($r=1$, $\\ell = R/2$)")
    ax1.plot(R, s_gs, ":", color="#7c3aed", lw=2.3, label="GS list-decoding (2607.14650, hits $1$ at $R=0.75$)")
    ax1.plot(R, s_r2, "-", color="#059669", lw=2.0, label="IDQI  ($r=2$, $\\ell = \\frac{2}{3}R$, hits $1$ at $R=0.75$)")
    ax1.plot(R, s_r3, "-", color="#d97706", lw=2.2, label="IDQI  ($r=3$, $\\ell = \\frac{3}{4}R$, hits $1$ at $R=0.67$)")
    ax1.plot(R, s_r5, "-", color="#dc2626", lw=2.4, label="IDQI  ($r=5$, $\\ell = \\frac{5}{6}R$, hits $1$ at $R=0.60$)")
    ax1.plot(R, s_rinf, "-.", color="#111827", lw=1.9, label="IDQI capacity limit  ($r\\to\\infty$, hits $1$ at $R=0.50$)")

    # Mark exact satisfaction thresholds
    for r_val, col in [(2, "#059669"), (3, "#d97706"), (5, "#dc2626")]:
        R_hit = (r_val + 1) / (2 * r_val)
        ax1.scatter([R_hit], [1.0], color=col, s=42, zorder=6)
    ax1.scatter([0.5], [1.0], color="#111827", s=45, zorder=6)

    ax1.set_xlim(0.0, 1.0)
    ax1.set_ylim(0.50, 1.025)
    ax1.set_xlabel("Primal RS Code Rate  $R = k / m$", fontweight="bold")
    ax1.set_ylabel("Expected Fraction of Satisfied Constraints ($\\rho = 1/2$)", fontweight="bold")
    ax1.set_title("A. Breaking Half-Distance & Johnson Barriers via IDQI", fontweight="bold", pad=10)
    ax1.grid(True, alpha=0.25)
    ax1.legend(loc="lower right", fontsize=8.3, frameon=True, framealpha=0.92)

    # --- Panel B: Exact 18-qubit (262,144-state) Bent-Predicate Simulation on F_8^2 ---
    m = gf8_res["m"]
    xs = np.arange(m + 1)
    width = 0.21
    ax2.bar(xs - 1.5 * width, gf8_res["rand_hist"] * 100, width, color="#94a3b8", label=f"Uniform random (mean {gf8_res['rand_hist']@xs:.2f}/7)")
    ax2.bar(xs - 0.5 * width, gf8_res["interp_hist"] * 100, width, color="#64748b", label=f"Classical interp. (mean {gf8_res['class_interp']:.2f}/7)")
    ax2.bar(xs + 0.5 * width, gf8_res[1]["hist"] * 100, width, color="#2563eb", label=f"Std DQI $\\ell=1$ (mean {gf8_res[1]['exact']:.2f}/7)")
    ax2.bar(xs + 1.5 * width, gf8_res[2]["hist"] * 100, width, color="#dc2626", label=f"IDQI $\\ell=2 > k/2$ (mean {gf8_res[2]['exact']:.2f}/7, fid {gf8_res[2]['fidelity']*100:.1f}%)")

    ax2.set_xticks(xs)
    ax2.set_xticklabels([f"{s}/7" for s in xs])
    ax2.set_xlabel("Satisfied Nonlinear Bent Constraints (out of $m = 7$)", fontweight="bold")
    ax2.set_ylabel("Exact Quantum Measurement Probability (%)", fontweight="bold")
    ax2.set_title("B. Exact 18-Qubit Hadamard-Only IDQI ($\\mathbb{F}_8^2$, $k=3$, $r=2$, $\\kappa=1$)", fontweight="bold", pad=10)
    ax2.grid(True, axis="y", alpha=0.25)
    ax2.legend(loc="upper left", fontsize=8.4, frameon=True, framealpha=0.92)

    plt.tight_layout()
    out_path = "/home/marcus/GitHub/mbintz/incandescent/idqi_performance.png"
    plt.savefig(out_path, dpi=220)
    print(f"\nSaved publication figure -> {out_path}")


if __name__ == "__main__":
    gf8_res = run_gf8_bent_experiment()
    run_large_scale_decoder_test()
    make_figure(gf8_res)
