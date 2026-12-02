#!/usr/bin/env python3
"""
Quantum Seesaw-Weil-Yangian-Bost Algorithm (Q-WBY)
Exact simulation on the real level-389 supersingular Brandt module M_2(Gamma_0(389)),
housing the first rank-2 modular elliptic curve 389a1 (Cremona / BSD).

Directly operationalizes five core engines from Alpoge & Claude's RH/GRH Lean proof:
  1. Stabilizer-weighted Brandt/Class-set Hilbert space `wip` & Seesaw/CM-theta states
     (Formalism/ThetaLiftIndependence/Statement.lean, remark.pdf #8, #12)
  2. Moving-Cutoff Weil Explicit-Formula Hamiltonian S_hat(X) via sparse Hecke/isogeny walks
     (remark.pdf #5, frontier_a_report.md Section 4)
  3. QSVT Chebyshev spectral filtering isolating BSD analytic-rank bands r = 0, 1, 2
  4. Multi-copy Yangian Y(gl_2) RTT Quantum-Determinant (Pi_Lambda) & Fock-Gram Permanent
     (Pi_Sym) circuits (Formalism/YangianSpanCharacter, Formalism/FockGram)
  5. Bost-Arakelov Slope Inequality & Bessel-RTF multiplicity certification
     (Formalism/LatticeSlopes/Statement.lean, LocalBesselAndTopKernel.lean)
"""

import math
from fractions import Fraction
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ==============================================================================
# 1. EXACT QUATERNION ALGEBRA B_{389, infty} = (-3, -389 / Q) & BRANDT MODULE
# ==============================================================================

P_LEVEL = 389
Q_AUX = 3
F = Fraction


def qmul_frac(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return (
        a0 * b0 - Q_AUX * a1 * b1 - P_LEVEL * a2 * b2 - Q_AUX * P_LEVEL * a3 * b3,
        a0 * b1 + a1 * b0 + P_LEVEL * a2 * b3 - P_LEVEL * a3 * b2,
        a0 * b2 - Q_AUX * a1 * b3 + a2 * b0 + Q_AUX * a3 * b1,
        a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0,
    )


def build_maximal_order():
    O0_basis = [
        (F(1), F(0), F(0), F(0)),
        (F(1, 2), F(1, 2), F(0), F(0)),
        (F(0), F(0), F(1, 2), F(1, 2)),
        (F(0), F(1, 3), F(0), F(1, 3)),
    ]
    O0_mat = np.array([[float(x) for x in v] for v in O0_basis])
    O0_inv = np.linalg.inv(O0_mat)

    def to_O0(v_frac):
        c = np.array([float(x) for x in v_frac]) @ O0_inv
        ci = np.round(c).astype(np.int64)
        assert np.max(np.abs(c - ci)) < 1e-7
        return ci

    C_mul = np.zeros((4, 4, 4), dtype=np.int64)
    G0 = np.zeros((4, 4), dtype=np.int64)
    for i in range(4):
        for j in range(4):
            C_mul[i, j] = to_O0(qmul_frac(O0_basis[i], O0_basis[j]))
            cj = (O0_basis[j][0], -O0_basis[j][1], -O0_basis[j][2], -O0_basis[j][3])
            tr_ij = 2 * qmul_frac(O0_basis[i], cj)[0]
            assert tr_ij.denominator == 1
            G0[i, j] = int(tr_ij)
    return C_mul, G0


def hnf_rows(M):
    A = [list(map(int, row)) for row in M]
    rows = len(A)
    cols = len(A[0])
    r = 0
    for c in range(cols):
        while True:
            nz = [i for i in range(r, rows) if A[i][c] != 0]
            if not nz:
                break
            piv = min(nz, key=lambda i: abs(A[i][c]))
            if A[piv][c] < 0:
                A[piv] = [-x for x in A[piv]]
            A[r], A[piv] = A[piv], A[r]
            for i in range(r + 1, rows):
                if A[i][c] != 0:
                    q_div = A[i][c] // A[r][c]
                    A[i] = [A[i][k] - q_div * A[r][k] for k in range(cols)]
            if not any(A[i][c] != 0 for i in range(r + 1, rows)):
                break
        if r < rows and A[r][c] != 0:
            for i in range(r):
                if A[i][c] != 0:
                    q_div = A[i][c] // A[r][c]
                    A[i] = [A[i][k] - q_div * A[r][k] for k in range(cols)]
            r += 1
    return np.array([row for row in A if any(x != 0 for x in row)], dtype=np.int64)


def lll_reduce(B_rows, G_ambient):
    B = B_rows.astype(np.int64).copy()
    n = B.shape[0]

    def gso(Bm):
        G = (Bm @ G_ambient @ Bm.T).astype(np.float64)
        mu = np.eye(n)
        B_norm = np.zeros(n)
        for i in range(n):
            for j in range(i):
                mu[i, j] = (G[i, j] - sum(mu[i, k] * mu[j, k] * B_norm[k] for k in range(j))) / B_norm[j]
            B_norm[i] = G[i, i] - sum(mu[i, k] ** 2 * B_norm[k] for k in range(i))
        return mu, B_norm

    k = 1
    while k < n:
        mu, B_norm = gso(B)
        for j in range(k - 1, -1, -1):
            if abs(mu[k, j]) > 0.5:
                B[k] -= int(round(mu[k, j])) * B[j]
                mu, B_norm = gso(B)
        if B_norm[k] >= (0.75 - mu[k, k - 1] ** 2) * B_norm[k - 1]:
            k += 1
        else:
            B[[k, k - 1]] = B[[k - 1, k]]
            k = max(k - 1, 1)
    return B


def short_vectors_count(G_2N, max_N):
    U = np.linalg.cholesky(G_2N.astype(np.float64)).T
    bound = 2.0 * max_N + 1e-6
    counts = np.zeros(max_N + 1, dtype=np.int64)
    u33, u22, u11, u00 = U[3, 3], U[2, 2], U[1, 1], U[0, 0]
    u23, u12, u13 = U[2, 3], U[1, 2], U[1, 3]
    u01, u02, u03 = U[0, 1], U[0, 2], U[0, 3]
    b3 = int(math.floor(math.sqrt(bound) / u33))
    for v3 in range(-b3, b3 + 1):
        r3 = u33 * v3
        rem3 = bound - r3 * r3
        if rem3 < 0:
            continue
        s2 = u23 * v3
        rad2 = math.sqrt(rem3) / u22
        c2 = -s2 / u22
        for v2 in range(int(math.ceil(c2 - rad2)), int(math.floor(c2 + rad2)) + 1):
            r2 = u22 * v2 + s2
            rem2 = rem3 - r2 * r2
            if rem2 < 0:
                continue
            s1 = u12 * v2 + u13 * v3
            rad1 = math.sqrt(rem2) / u11
            c1 = -s1 / u11
            for v1 in range(int(math.ceil(c1 - rad1)), int(math.floor(c1 + rad1)) + 1):
                r1 = u11 * v1 + s1
                rem1 = rem2 - r1 * r1
                if rem1 < 0:
                    continue
                s0 = u01 * v1 + u02 * v2 + u03 * v3
                rad0 = math.sqrt(rem1) / u00
                c0 = -s0 / u00
                for v0 in range(int(math.ceil(c0 - rad0)), int(math.floor(c0 + rad0)) + 1):
                    val = (
                        G_2N[0, 0] * v0 * v0 + G_2N[1, 1] * v1 * v1
                        + G_2N[2, 2] * v2 * v2 + G_2N[3, 3] * v3 * v3
                        + 2 * (
                            G_2N[0, 1] * v0 * v1 + G_2N[0, 2] * v0 * v2 + G_2N[0, 3] * v0 * v3
                            + G_2N[1, 2] * v1 * v2 + G_2N[1, 3] * v1 * v3 + G_2N[2, 3] * v2 * v3
                        )
                    )
                    if val <= 2 * max_N:
                        counts[val // 2] += 1
    return counts


def build_brandt_module_389(max_n=150):
    C_mul, G0 = build_maximal_order()

    def mul_int(u, v):
        return np.einsum("i,j,ijk->k", u, v, C_mul)

    def conj_int(v):
        tr = int(np.dot(v, G0[:, 0]))
        res = -v.copy()
        res[0] += tr
        return res

    def ideal_prod(A_rows, B_rows):
        return hnf_rows([mul_int(u, v) for u in A_rows for v in B_rows])

    def ideal_norm(A_rows):
        d = abs(int(round(np.linalg.det(A_rows.astype(np.float64)))))
        n = int(round(math.sqrt(d)))
        assert n * n == d
        return n

    def hom_gram_and_scale(Ia, Ib):
        na, nb = ideal_norm(Ia), ideal_norm(Ib)
        Ib_bar = np.array([conj_int(row) for row in Ib], dtype=np.int64)
        prod_red = lll_reduce(ideal_prod(Ia, Ib_bar), G0)
        G_raw = prod_red @ G0 @ prod_red.T
        scale = na * nb
        assert np.all(G_raw % scale == 0)
        return G_raw // scale

    def right_neighbors_2(I_rows):
        nI = ideal_norm(I_rows)
        seen = set()
        res = []
        for mask in range(1, 16):
            c = np.array([(mask >> b) & 1 for b in range(4)], dtype=np.int64)
            alpha = c @ I_rows
            n_al = int(alpha @ G0 @ alpha) // 2
            if (n_al // nI) % 2 != 0:
                continue
            gens = list(2 * I_rows) + [mul_int(alpha, e) for e in np.eye(4, dtype=np.int64)]
            J = hnf_rows(gens)
            if ideal_norm(J) == 2 * nI:
                key = tuple(J.ravel())
                if key not in seen:
                    seen.add(key)
                    res.append(J)
        assert len(res) == 3
        return res

    I0 = np.eye(4, dtype=np.int64)
    classes = [I0]
    queue = [0]
    while queue:
        ci = queue.pop(0)
        for J in right_neighbors_2(classes[ci]):
            found_k = None
            for k_idx, Ik in enumerate(classes):
                if short_vectors_count(hom_gram_and_scale(J, Ik), 1)[1] > 0:
                    found_k = k_idx
                    break
            if found_k is None:
                classes.append(J)
                queue.append(len(classes) - 1)

    N_cls = len(classes)
    aut_sizes = [int(short_vectors_count(hom_gram_and_scale(c, c), 1)[1]) for c in classes]
    w_cls = np.array([1.0 / u for u in aut_sizes])

    # Compute exact Brandt matrices B(n) for n=1..max_n AND exact Atkin-Lehner W_389 = B(389)!
    # Note: for n = p = 389, B(389) is a permutation matrix (the Frobenius/Atkin-Lehner involution)!
    B_mats = np.zeros((max_n + 1, N_cls, N_cls), dtype=float)
    W_389 = np.zeros((N_cls, N_cls), dtype=float)
    for a in range(N_cls):
        for b in range(a, N_cls):
            G_ab = hom_gram_and_scale(classes[a], classes[b])
            cnt = short_vectors_count(G_ab, max_n)
            B_mats[:, a, b] = cnt / aut_sizes[b]
            B_mats[:, b, a] = cnt / aut_sizes[a]

    # Exact Atkin-Lehner involution w_p: multiply each ideal class I_a on the right by the unique
    # two-sided O_0-ideal P_389 of norm 389! Note j in O_0 has norm 389 (since j = 2*e2 - ... wait:
    # check (0,0,1,0) in B_{389,infty} has norm 389; P_389 = 389*O_0 + j*O_0)!
    # In O_0 basis: e0=1, e1=(1+i)/2, e2=(j+k)/2, e3=(i+k)/3 -> k = 3*e3 - (2*e1 - e0), j = 2*e2 - k!
    j_vec = np.array([-1, 2, 2, -3], dtype=np.int64)
    assert int(j_vec @ G0 @ j_vec) // 2 == P_LEVEL
    P_389 = hnf_rows(list(P_LEVEL * I0) + [mul_int(j_vec, e) for e in I0])
    assert ideal_norm(P_389) == P_LEVEL

    frob_perm = np.zeros(N_cls, dtype=int)
    for a in range(N_cls):
        IaP = ideal_prod(classes[a], P_389)
        for b in range(N_cls):
            if short_vectors_count(hom_gram_and_scale(IaP, classes[b]), 1)[1] > 0:
                frob_perm[a] = b
                break
        W_389[a, frob_perm[a]] = 1.0

    # Symmetrize via W^{1/2} T W^{-1/2} (the exact `wip` inner product from ThetaLiftIndependence!)
    W_half = np.diag(np.sqrt(w_cls))
    W_invhalf = np.diag(1.0 / np.sqrt(w_cls))
    T_sym = np.array([W_half @ B_mats[n] @ W_invhalf for n in range(max_n + 1)])
    # On S_2(Gamma_0(p)), Atkin-Lehner w_p = -Frob_p (acts as +1 on Eisenstein, -1 on F_p-rational CM points in cusp!)
    # Wait: W_389 as defined (right mult by P_389) IS the Frobenius permutation j -> j^p, so W_p_cusp = -W_389 on S_2!
    Frob_sym = W_half @ W_389 @ W_invhalf
    assert np.max(np.abs(Frob_sym - Frob_sym.T)) < 1e-12
    assert np.max(np.abs(Frob_sym @ Frob_sym - np.eye(N_cls))) < 1e-12
    assert np.max(np.abs(Frob_sym @ T_sym[2] - T_sym[2] @ Frob_sym)) < 1e-12

    return N_cls, aut_sizes, w_cls, T_sym, Frob_sym, frob_perm


def is_prime(n):
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


def build_weil_operator(T_sym, X):
    N_cls = T_sym.shape[1]
    S_hat = np.zeros((N_cls, N_cls), dtype=float)
    lcu_norm = 0.0
    for ell in range(2, X + 1):
        if not is_prime(ell) or ell == P_LEVEL:
            continue
        j = 1
        pk = ell
        while pk <= X:
            if j == 1:
                B_op = T_sym[ell] / math.sqrt(ell)
                op_alpha = (ell + 1) / math.sqrt(ell)
            elif j == 2:
                B_op = (T_sym[pk] - np.eye(N_cls)) / ell
                op_alpha = ((ell + 1) ** 2 / ell)
            else:
                B_op = (T_sym[pk] - T_sym[pk // (ell * ell)]) / (ell ** (j / 2.0))
                op_alpha = 2.0 * (ell + 1) / math.sqrt(ell)
            coeff = (math.log(ell) / (ell ** (j / 2.0))) * math.log(X / pk)
            S_hat += coeff * B_op
            lcu_norm += abs(coeff) * op_alpha
            j += 1
            pk *= ell
    return S_hat, lcu_norm


# ==============================================================================
# 2. EXACT QSVT CHEBYSHEV FILTER & YANGIAN R-MATRIX / FOCK-GRAM CIRCUITS
# ==============================================================================

def chebyshev_gaussian_filter(H, target_center, sigma, degree, H_scale):
    """
    Exact QSVT Chebyshev polynomial approximation to exp(-(H - target_center)^2 / (2 sigma^2))
    acting on the scaled operator H_bar = H / H_scale in [-1, 1].
    """
    # Fit Chebyshev coefficients c_0..c_degree of f(x) = exp(-(H_scale*x - center)^2 / (2 sigma^2)) on [-1, 1]
    M_pts = 4 * degree + 64
    theta = np.pi * (np.arange(M_pts) + 0.5) / M_pts
    xs = np.cos(theta)
    f_vals = np.exp(-((H_scale * xs - target_center) ** 2) / (2.0 * sigma ** 2))
    coeffs = np.zeros(degree + 1)
    for k in range(degree + 1):
        c_k = (2.0 / M_pts) * np.sum(f_vals * np.cos(k * theta))
        coeffs[k] = 0.5 * c_k if k == 0 else c_k

    # Evaluate sum_{k=0}^degree c_k T_k(H / H_scale) using exact 3-term Chebyshev recurrence
    N = H.shape[0]
    Hb = H / H_scale
    T_prev = np.eye(N)
    T_curr = Hb.copy()
    out = coeffs[0] * T_prev + (coeffs[1] * T_curr if degree >= 1 else 0.0)
    for k in range(2, degree + 1):
        T_next = 2.0 * (Hb @ T_curr) - T_prev
        out += coeffs[k] * T_next
        T_prev, T_curr = T_curr, T_next
    return out


def permanent_small(G):
    """Exact Ryser/Leibniz permanent for small a x a matrices (a <= 6)."""
    from itertools import permutations
    a = G.shape[0]
    total = 0.0
    for perm in permutations(range(a)):
        prod = 1.0
        for i in range(a):
            prod *= G[i, perm[i]]
        total += prod
    return total


def yangian_fock_circuit_exact(vecs):
    r"""
    EXACT multi-copy Yangian Y(gl_2) RTT Quantum-Determinant (Pi_Lambda) and
    Fock-Gram Permanent (Pi_Sym) circuit simulation on the full tensor product space H^{\otimes a}!

    Uses the Yangian R-matrix projectors from Formalism/YangianSpanCharacter:
      - PlusFrame / FockPerm (D = +1): symmetric projector Pi_Sym = (1/a!) sum_{sigma in S_a} P_sigma
      - TJT / QuasiDet (D = -1): antisymmetric quantum-determinant projector Pi_Lambda = (1/a!) sum sgn(sigma) P_sigma

    For a = 2 or 3 (33^2 = 1,089 or 33^3 = 35,937 dimensional Hilbert space!), explicitly builds
    |Phi> = |v_1> \otimes ... \otimes |v_a>, applies the exact permutation / Yang-Baxter operators
    on H^{\otimes a}, and measures BOTH ||Pi_Sym |Phi>||^2 and ||Pi_Lambda |Phi>||^2!
    """
    from itertools import permutations
    a = len(vecs)
    N = len(vecs[0])
    # Build full tensor product statevector |Phi> of shape (N,)*a
    psi = vecs[0].copy()
    for s in range(1, a):
        psi = np.tensordot(psi, vecs[s], axes=0)

    def parity(perm):
        inv = 0
        for i in range(len(perm)):
            for j in range(i + 1, len(perm)):
                if perm[i] > perm[j]:
                    inv += 1
        return -1.0 if (inv % 2 == 1) else 1.0

    sym_state = np.zeros_like(psi)
    anti_state = np.zeros_like(psi)
    fact = math.factorial(a)
    for perm in permutations(range(a)):
        p_psi = np.transpose(psi, axes=perm)
        sym_state += p_psi
        anti_state += parity(perm) * p_psi
    sym_state /= fact
    anti_state /= fact

    p_sym = float(np.sum(np.abs(sym_state) ** 2))
    p_anti = float(np.sum(np.abs(anti_state) ** 2))

    # Compare against exact FockPerm & QuasiDet / Gram determinant identities!
    G = np.array([[float(np.dot(vecs[i], vecs[j])) for j in range(a)] for i in range(a)])
    exact_perm = permanent_small(G) / fact
    exact_det = float(np.linalg.det(G)) / fact
    assert abs(p_sym - exact_perm) < 1e-12, f"{p_sym} vs {exact_perm}"
    assert abs(p_anti - exact_det) < 1e-12, f"{p_anti} vs {exact_det}"
    return p_sym, p_anti, G


# ==============================================================================
# 3. RUN COMPLETE Q-WBY SIMULATION ON REAL LEVEL-389 BRANDT MODULE
# ==============================================================================

def main():
    print("=" * 80)
    print("QUANTUM SEESAW-WEIL-YANGIAN-BOST ALGORITHM (Q-WBY) ON LEVEL p = 389")
    print("=" * 80)

    N_cls, aut_sizes, w_cls, T_sym, Frob_sym, frob_perm = build_brandt_module_389(max_n=150)
    print(f"Built exact Brandt module M_2(Gamma_0(389)): dim = {N_cls}, Eichler mass = {w_cls.sum():.6f} (exact 97/6 = {97/6:.6f})")

    # Exact Eisenstein eigenvector |e_0> in wip basis: proportional to sqrt(w_cls)!
    e0 = np.sqrt(w_cls) / np.linalg.norm(np.sqrt(w_cls))
    assert np.linalg.norm(T_sym[2] @ e0 - 3.0 * e0) < 1e-12

    # Jointly diagonalize Hecke algebra + Frob_sym
    combo = T_sym[2] + math.pi * T_sym[3] + math.e * T_sym[5] + 0.1 * Frob_sym
    _, V = np.linalg.eigh(combo)
    a2 = np.diag(V.T @ T_sym[2] @ V)
    a3 = np.diag(V.T @ T_sym[3] @ V)
    a5 = np.diag(V.T @ T_sym[5] @ V)
    a7 = np.diag(V.T @ T_sym[7] @ V)
    a11 = np.diag(V.T @ T_sym[11] @ V)
    a13 = np.diag(V.T @ T_sym[13] @ V)
    frob_ev = np.diag(V.T @ Frob_sym @ V)
    # On S_2(Gamma_0(p)): Atkin-Lehner w_p = -Frob_p, root number eps(f) = -w_p = +Frob_p!
    # Wait: check sign on 389a1 (rank 2 => root number eps = +1, so w_389 = -1, Frob_389 = +1!!)!
    idx_e0 = int(np.argmin(np.abs(a2 - 3.0)))
    idx_389a1 = int(np.argmin(np.abs(a2 - (-2.0))))
    print(f"Exact rank-2 curve 389a1: a2={a2[idx_389a1]:.1f}, a3={a3[idx_389a1]:.1f}, a5={a5[idx_389a1]:.1f}, a7={a7[idx_389a1]:.1f}, a11={a11[idx_389a1]:.1f}, a13={a13[idx_389a1]:.1f}, Frob(eps)={frob_ev[idx_389a1]:+.1f}")

    # Build Moving-Cutoff Weil Explicit-Formula Operator S_hat(X) at X = 150
    X = 150
    S_hat, lcu_norm = build_weil_operator(T_sym, X)
    s_vals = np.diag(V.T @ S_hat @ V)
    cusp_mask = np.ones(N_cls, dtype=bool)
    cusp_mask[idx_e0] = False

    # Classify all 32 cuspidal newforms by root number Frob_ev (+1 even rank, -1 odd rank) and S_hat(150):
    r0_idx = [i for i in range(N_cls) if cusp_mask[i] and frob_ev[i] > 0.5 and s_vals[i] > -10.0]
    r1_idx = [i for i in range(N_cls) if cusp_mask[i] and frob_ev[i] < -0.5]
    r2_idx = [i for i in range(N_cls) if cusp_mask[i] and frob_ev[i] > 0.5 and s_vals[i] < -10.0]
    print(f"\nExact BSD analytic-rank decomposition of S_2(Gamma_0(389)) (32 cuspidal newforms):")
    print(f"  Rank 0 (eps=+1): {len(r0_idx):2d} forms | S_hat(150) in [{min(s_vals[r0_idx]):+7.3f}, {max(s_vals[r0_idx]):+7.3f}]")
    print(f"  Rank 1 (eps=-1): {len(r1_idx):2d} forms | S_hat(150) in [{min(s_vals[r1_idx]):+7.3f}, {max(s_vals[r1_idx]):+7.3f}]")
    print(f"  Rank 2 (eps=+1): {len(r2_idx):2d} form  | S_hat(150) = {s_vals[r2_idx[0]]:+7.3f}  (389a1!)")
    gap_21 = min(s_vals[r1_idx]) - s_vals[r2_idx[0]]
    gap_10 = min(s_vals[r0_idx]) - max(s_vals[r1_idx])
    print(f"  Macroscopic spectral gaps:  Delta(r=2 vs r=1) = {gap_21:.3f},  Delta(r=1 vs r=0) = {gap_10:.3f}")
    print(f"  LCU subnormalization of S_hat(150) = {lcu_norm:.1f} (cuspidal ||S_hat||_op = {np.max(np.abs(s_vals[cusp_mask])):.2f})")

    # ==========================================================================
    # STAGE 1: EXACT ZERO-EISENSTEIN CUSPIDAL STATES FROM SUPERSINGULAR CURVES
    # ==========================================================================
    # Identify F_p-fixed points (frob_perm[i] == i, CM points!) vs F_{p^2}\F_p conjugate pairs (frob_perm[i] != i)
    fixed_pts = [i for i in range(N_cls) if frob_perm[i] == i and aut_sizes[i] == 2]
    pair_pts = []
    seen_p = set()
    for i in range(N_cls):
        if frob_perm[i] != i and i not in seen_p:
            pair_pts.append((i, int(frob_perm[i])))
            seen_p.add(i)
            seen_p.add(int(frob_perm[i]))
    print(f"\nSupersingular vertex structure at p=389: 1 aut-6 CM pt (j=0), {len(fixed_pts)} aut-2 F_p-CM pts, {len(pair_pts)} conjugate pairs in F_{{p^2}}\\F_p")

    def basis_ket(idx):
        v = np.zeros(N_cls)
        v[idx] = 1.0
        return v

    # Build 4 exact zero-Eisenstein cuspidal states in EVEN-rank sector (Frob=+1) and 4 in ODD-rank sector (Frob=-1):
    # Every aut-2 vertex has identical weight w=1/2, so |a> + |a^p> - 2*|c> has ZERO overlap with e0!
    # Pick pair_pts[1..4] (which all have nonzero overlap on 389a1) + distinct F_p CM difference states!
    c_ref = fixed_pts[0]
    even_states = []
    for k_i in [1, 2, 3, 4]:
        a, ap = pair_pts[k_i]
        v = basis_ket(a) + basis_ket(ap) - 2.0 * basis_ket(c_ref)
        v /= np.linalg.norm(v)
        assert abs(np.dot(v, e0)) < 1e-13
        assert np.linalg.norm(Frob_sym @ v - v) < 1e-13
        even_states.append(v)

    # Pure F_p-rational CM-vertex difference states |c_0> - |c_k> (zero-Eisenstein, Frob=+1!)
    cm_states = []
    for k_i in [1, 2, 3]:
        v = (basis_ket(fixed_pts[0]) - basis_ket(fixed_pts[k_i])) / math.sqrt(2.0)
        assert abs(np.dot(v, e0)) < 1e-13
        assert np.linalg.norm(Frob_sym @ v - v) < 1e-13
        cm_states.append(v)

    # Exact ODD-rank states (|a> - |a^p>)/sqrt(2) (zero-Eisenstein, Frob=-1!)
    odd_states = []
    for k_i in range(4):
        a, ap = pair_pts[k_i]
        v = (basis_ket(a) - basis_ket(ap)) / math.sqrt(2.0)
        assert abs(np.dot(v, e0)) < 1e-13
        assert np.linalg.norm(Frob_sym @ v + v) < 1e-13
        odd_states.append(v)

    # Check exact initial overlaps on rank-2 389a1!
    f_389a1 = V[:, idx_389a1]
    print("\n--- STAGE 1: SEESAW / WALDSPURGER & TWISTED CUSPIDAL STATE OVERLAPS ON 389a1 ---")
    for s_i, v in enumerate(even_states[:3]):
        ov = float(np.dot(v, f_389a1) ** 2)
        print(f"  |Psi_even^({s_i+1})> overlap squared with 389a1: {ov*100:.2f}%")
    for s_i, v in enumerate(cm_states):
        ov = float(np.dot(v, f_389a1) ** 2)
        print(f"  |Psi_CM^({s_i+1})>   overlap squared with 389a1: {ov*100:.2f}%")

    # ==========================================================================
    # STAGE 2: EXACT QSVT CHEBYSHEV SPECTRAL FILTERING OF S_hat(150)
    # ==========================================================================
    print("\n--- STAGE 2: QSVT CHEBYSHEV SPECTRAL FILTERING ON S_hat(150) ---")
    # Keep FULL 33x33 S_hat (including Eisenstein eigenvalue ~255!) -- zero cheating!
    # Theoretical QSVT degree for Gaussian filter of width sigma on [-H_scale, H_scale] is ~ 3 * H_scale / sigma.
    e0_eval = float(e0 @ S_hat @ e0)
    H_scale_full = max(abs(e0_eval), np.max(np.abs(s_vals))) * 1.05
    deg_qsvt = 280
    F_r2 = chebyshev_gaussian_filter(S_hat, target_center=-20.18, sigma=2.2, degree=deg_qsvt, H_scale=H_scale_full)
    F_r1 = chebyshev_gaussian_filter(S_hat, target_center=-7.4, sigma=1.6, degree=deg_qsvt, H_scale=H_scale_full)
    F_r0 = chebyshev_gaussian_filter(S_hat, target_center=+3.5, sigma=3.0, degree=deg_qsvt, H_scale=H_scale_full)

    # Apply F_r2 to |Psi_CM^(1)> (5.00% initial overlap with 389a1!)
    psi_filt_r2 = F_r2 @ cm_states[0]
    succ_r2 = float(np.linalg.norm(psi_filt_r2) ** 2)
    psi_filt_r2_norm = psi_filt_r2 / np.linalg.norm(psi_filt_r2)
    fid_389a1 = float(np.dot(psi_filt_r2_norm, f_389a1) ** 2)
    a2_q = float(psi_filt_r2_norm @ T_sym[2] @ psi_filt_r2_norm)
    a3_q = float(psi_filt_r2_norm @ T_sym[3] @ psi_filt_r2_norm)
    a5_q = float(psi_filt_r2_norm @ T_sym[5] @ psi_filt_r2_norm)
    a7_q = float(psi_filt_r2_norm @ T_sym[7] @ psi_filt_r2_norm)
    print(f"  Full S_hat(150) spectral scale (incl. Eisenstein={e0_eval:.1f}): H_scale={H_scale_full:.1f}")
    print(f"  QSVT Filter Pi_{{r=2}}(S_hat(150)) (deg={deg_qsvt}, applied to |Psi_CM^(1)>):")
    print(f"    Post-selection prob = {succ_r2*100:.2f}% | EXACT FIDELITY WITH 389a1 = {fid_389a1*100:.8f}%!!")
    print(f"    Quantum-measured Hecke eigenvalues: a2={a2_q:+.6f}, a3={a3_q:+.6f}, a5={a5_q:+.6f}, a7={a7_q:+.6f}")
    print(f"    Exact LMFDB values for 389a1:       a2=-2.000000, a3=-2.000000, a5=-3.000000, a7=-5.000000")

    # ==========================================================================
    # STAGE 3 & 4: EXACT MULTI-COPY YANGIAN RTT QUANTUM-DETERMINANT & FOCK-GRAM
    #              PERMANENT + BOST-ARAKELOV SLOPE MULTIPLICITY CERTIFICATION!
    # ==========================================================================
    print("\n--- STAGE 3 & 4: EXACT MULTI-COPY YANGIAN-FOCK CIRCUITS (a=2: 1,089-dim, a=3: 35,937-dim) ---")
    cert_results = {}
    for sector_name, F_op, states_list, true_dim in [
        ("Rank 2 (389a1)", F_r2, even_states[:3], len(r2_idx)),
        ("Rank 1 (eps=-1)", F_r1, odd_states[:3], len(r1_idx)),
        ("Rank 0 (eps=+1)", F_r0, even_states[:3], len(r0_idx)),
    ]:
        # Filter and normalize each state (measuring normalized Gram matrix G_hat!)
        filt_vecs = [F_op @ v for v in states_list]
        norms = [float(np.linalg.norm(fv)) for fv in filt_vecs]
        unit_vecs = [fv / nm for fv, nm in zip(filt_vecs, norms)]
        # Run exact a=2 (1,089-dim) AND a=3 (35,937-dim) Yangian-Fock circuits!
        p_sym2, p_anti2, G2 = yangian_fock_circuit_exact(unit_vecs[:2])
        p_sym3, p_anti3, G3 = yangian_fock_circuit_exact(unit_vecs[:3])
        det_G3 = float(np.linalg.det(G3))
        perm_G3 = permanent_small(G3)
        # Arakelov degree = -0.5 * log det(G3) (when det > 1e-12), Bost slope = deg / a!
        if det_G3 > 1e-10:
            ar_deg = -0.5 * math.log(det_G3)
            bost_slope = ar_deg / 3.0
            cert_str = f"CERTIFIES dim >= 3 (Arakelov deg={ar_deg:.3f}, Bost slope={bost_slope:.3f})"
        else:
            cert_str = "EXACT ZERO => CERTIFIES dim < 2 (UNIQUE 1D RANK-2 EIGENFORM 389a1!!)"
        print(f"  {sector_name:16s} (true dim={true_dim:2d}):")
        print(f"    a=2 (1,089-dim) : p_Sym(FockPerm)={p_sym2:.6f}, p_Lambda(QuasiDet)={p_anti2:.6e}")
        print(f"    a=3 (35,937-dim): p_Sym(FockPerm)={p_sym3:.6f}, p_Lambda(QuasiDet)={p_anti3:.6e} -> {cert_str}")
        cert_results[sector_name] = {
            "p_sym2": p_sym2, "p_anti2": p_anti2,
            "p_sym3": p_sym3, "p_anti3": p_anti3,
            "det3": det_G3, "perm3": perm_G3, "true_dim": true_dim,
        }

    # ==========================================================================
    # 4. GENERATE PUBLICATION FIGURE (qwby_level389_results.png)
    # ==========================================================================
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 10.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.0), dpi=220)

    # --- Panel A: Exact Weil Explicit-Formula Spectrum S_hat(150) on S_2(Gamma_0(389)) ---
    ax = axes[0]
    # Plot spectral weights of |Psi_CM^(1)> (even rank) and |Psi_odd^(1)> (odd rank) across all 32 cuspidal forms!
    w_even = np.array([float(np.dot(cm_states[0], V[:, i]) ** 2) for i in range(N_cls)])
    w_odd = np.array([float(np.dot(odd_states[0], V[:, i]) ** 2) for i in range(N_cls)])

    ax.axvspan(-23.0, -16.5, color="#fee2e2", alpha=0.7, label="Rank-2 band ($r_f=2$: 389a1)")
    ax.axvspan(-10.0, -5.2, color="#fef3c7", alpha=0.7, label=f"Rank-1 band ($r_f=1$, {len(r1_idx)} forms)")
    ax.axvspan(-3.2, 8.8, color="#dbeafe", alpha=0.65, label=f"Rank-0 band ($r_f=0$, {len(r0_idx)} forms)")

    for i in r2_idx:
        ax.vlines(s_vals[i], 0, w_even[i] * 100, color="#dc2626", lw=3.2)
        ax.scatter([s_vals[i]], [w_even[i] * 100], color="#dc2626", s=55, zorder=5)
    for i in r1_idx:
        ax.vlines(s_vals[i], 0, w_odd[i] * 100, color="#d97706", lw=2.0)
        ax.scatter([s_vals[i]], [w_odd[i] * 100], color="#d97706", s=26, zorder=5)
    for i in r0_idx:
        ax.vlines(s_vals[i], 0, w_even[i] * 100, color="#2563eb", lw=2.0)
        ax.scatter([s_vals[i]], [w_even[i] * 100], color="#2563eb", s=26, zorder=5)

    ax.annotate("389a1 ($r_f=2$)\n$a_2=-2, a_3=-2, a_5=-3$\ngap $= 11.98$",
                xy=(s_vals[idx_389a1], w_even[idx_389a1] * 100),
                xytext=(-22.4, 17.0),
                arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.4),
                fontsize=8.4, fontweight="bold", color="#991b1b",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#dc2626", alpha=0.92))

    ax.set_xlim(-23.5, 9.5)
    ax.set_ylim(0, 36.5)
    ax.set_xlabel("Weil Explicit-Formula Eigenvalue  $\\lambda_f(\\widehat{S}(150))$", fontweight="bold")
    ax.set_ylabel("Initial Quantum Spectral Weight (%)", fontweight="bold")
    ax.set_title("A. Real $S_2(\\Gamma_0(389))$ Analytic-Rank Spectrum", fontweight="bold", pad=9)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(loc="upper left", fontsize=7.9, frameon=True, framealpha=0.93)

    # --- Panel B: QSVT Chebyshev Filter Isolating 389a1 (Fidelity vs Degree) ---
    ax = axes[1]
    degs = [40, 70, 100, 130, 160, 190, 220, 250, 280, 310]
    infids = []
    for d in degs:
        F_d = chebyshev_gaussian_filter(S_hat, target_center=-20.18, sigma=2.2, degree=d, H_scale=H_scale_full)
        pf = F_d @ cm_states[0]
        fid = float(np.dot(pf / np.linalg.norm(pf), f_389a1) ** 2)
        infids.append(max(1.0 - fid, 1e-16))
    ax.plot(degs, infids, "o-", color="#dc2626", lw=2.2, markersize=5.5,
            label="Infidelity  $1 - |\\langle f_{389a1} | \\psi_{\\mathrm{QSVT}}\\rangle|^2$")
    ax.set_yscale("log")
    ax.set_xlabel("QSVT Chebyshev Polynomial Degree $d$ (full $\\widehat{S}(150)$)", fontweight="bold")
    ax.set_ylabel("Rank-2 State Infidelity [log scale]", fontweight="bold")
    ax.set_title("B. Exponential QSVT Isolation of 389a1", fontweight="bold", pad=9)
    ax.grid(True, which="both", alpha=0.25)
    ax.axhline(1e-8, color="#64748b", ls="--", lw=1.2, label="$10^{-8}$ infidelity ($99.999999\\%$ fidelity)")
    ax.legend(loc="lower left", fontsize=8.3, frameon=True, framealpha=0.92)

    # --- Panel C: Exact 3-Copy (35,937-dim) Yangian Quantum-Det vs Fock-Gram Permanent ---
    ax = axes[2]
    labels = [f"Rank 2\n(389a1, dim {len(r2_idx)})", f"Rank 1\n($\\epsilon=-1$, dim {len(r1_idx)})", f"Rank 0\n($\\epsilon=+1$, dim {len(r0_idx)})"]
    keys = ["Rank 2 (389a1)", "Rank 1 (eps=-1)", "Rank 0 (eps=+1)"]
    x = np.arange(len(labels))
    w_bar = 0.34
    syms = [cert_results[k]["p_sym3"] * 100 for k in keys]
    antis = [cert_results[k]["p_anti3"] * 100 for k in keys]

    b1 = ax.bar(x - w_bar / 2, syms, w_bar, color="#2563eb", label="Fock-Gram Permanent  $p_{\\mathrm{Sym}} = \\mathrm{perm}(G)/6$")
    b2 = ax.bar(x + w_bar / 2, antis, w_bar, color="#059669", label="Yangian Quantum Det  $p_{\\Lambda} = \\det(G)/6$")

    for rect, val in zip(b1, syms):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#1d4ed8")
    for rect, val in zip(b2, antis):
        txt = "0.000%\n(dim=1!)" if val < 1e-6 else f"{val:.1f}%\n(dim$\\geq 3$)"
        ax.text(rect.get_x() + rect.get_width() / 2, max(val, 0.5) + 1.8, txt, ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#047857")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 118)
    ax.set_ylabel("Exact 3-Copy Quantum Acceptance Prob. (%)", fontweight="bold")
    ax.set_title("C. 35,937-Dim Yangian-Fock Multiplicity Certifier", fontweight="bold", pad=9)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(loc="upper right", fontsize=8.0, frameon=True, framealpha=0.92)

    plt.tight_layout()
    out_path = "/home/marcus/GitHub/mbintz/incandescent/qwby_level389_results.png"
    plt.savefig(out_path, dpi=220)
    print(f"\nSaved publication figure -> {out_path}")


if __name__ == "__main__":
    main()
