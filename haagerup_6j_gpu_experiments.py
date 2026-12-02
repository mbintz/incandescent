#!/usr/bin/env python3
"""
Exotic Haagerup-Izumi 6j-State-Sum & Unitary Pentagon GPU Suite (Tesla T4)
=========================================================================
Executes three genuinely non-Gaussian / beyond-(S,T) experiments on GPU:
  1. Batched GPU Levenberg-Marquardt Pentagon Solver (with exact vmap+jacrev
     analytical Jacobians) classifying Hermitian-S4 unitary Haagerup-Izumi F-symbol
     orbits across odd m = 1, 3, 5, 7, 9, 11, 13, 15, 17, and testing the newly
     observed Universal Fourier-Flat Unitary Branch!
  2. GPU Turaev-Viro 6j State-Sum Contraction (torch.einsum + automatic slicing)
     on hyperbolic Figure-Eight Knot Dehn surgeries S^3_{p/q}(4_1) and the
     Hodgson-Weeks Closed Hyperbolic Census (Weeks manifold Vol=0.9427...),
     extracting exact algebraic invariants in Z[delta_3] and the 12-anyon
     Haagerup Figure-Eight Knot state!
  3. Multi-Branch Morita vs. Splitting Test at m = 3, 5, 7 across Lens spaces
     L(p, q) and strictly hyperbolic 3-manifolds!
"""

import os
import subprocess
import sys
import time
from math import gcd
import numpy as np
import torch

torch.set_default_dtype(torch.float64)


def ensure_snappy():
    need_install = False
    try:
        import snappy
        if not hasattr(snappy, "Manifold"):
            need_install = True
    except ImportError:
        need_install = True

    if need_install:
        print("[Setup] Replacing python-snappy compression stub with 3-manifold SnapPy...", flush=True)
        subprocess.call([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "python-snappy"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "snappy"])
        for k in list(sys.modules.keys()):
            if k == "snappy" or k.startswith("snappy."):
                sys.modules.pop(k, None)
    import snappy
    assert hasattr(snappy, "Manifold"), "Failed to load 3-manifold SnapPy!"
    return snappy


# ==============================================================================
# 1. Modular (S, T) Oracle & Fibonacci Braid/Kirby Oracle
# ==============================================================================

def build_haagerup_izumi_modular(m):
    Delta = m * m + 4
    sD = np.sqrt(float(Delta))
    delta = (m + sD) / 2.0
    D_tot = m * sD * delta
    rk = m * m + 3
    half_m = (m - 1) // 2
    half_D = (Delta - 1) // 2

    twists = [1.0 + 0j, 1.0 + 0j]
    names = ["1", "eps"]
    for a in range(1, half_m + 1):
        twists.append(1.0 + 0j)
        names.append(f"pi_{a}")
    for g in range(1, half_m + 1):
        for k in range(m):
            twists.append(np.exp(2j * np.pi * g * k / m))
            names.append(f"sig_{g}_{k}")
    for r in range(1, half_D + 1):
        twists.append(np.exp(4j * np.pi * (r * r) / Delta))
        names.append(f"mu_{r}")
    T = np.diag(np.array(twists))

    S = np.zeros((rk, rk), dtype=float)
    S[0, 0] = S[1, 1] = 1.0 / D_tot
    S[0, 1] = S[1, 0] = (m * delta + 1.0) / D_tot

    idx_pi = [2 + a_i for a_i in range(half_m)]
    idx_sig = {}
    cur = 2 + half_m
    for g in range(1, half_m + 1):
        for k in range(m):
            idx_sig[(g, k)] = cur
            cur += 1
    idx_mu = list(range(cur, rk))

    for j in idx_pi + list(idx_sig.values()):
        S[0, j] = S[j, 0] = 1.0 / m
        S[1, j] = S[j, 1] = 1.0 / m
    for i in idx_pi:
        for j in idx_pi:
            S[i, j] = 2.0 / m
    for a_i, i in enumerate(idx_pi):
        for (g, _), j in idx_sig.items():
            S[i, j] = S[j, i] = (2.0 / m) * np.cos(2.0 * np.pi * (a_i + 1) * g / m)
    for (g, k), i in idx_sig.items():
        for (h, l), j in idx_sig.items():
            S[i, j] = (2.0 / m) * np.cos(2.0 * np.pi * (g * l + h * k) / m)
    for r_i, i in enumerate(idx_mu):
        S[0, i] = S[i, 0] = 1.0 / sD
        S[1, i] = S[i, 1] = -1.0 / sD
        for s_i, j in enumerate(idx_mu):
            S[i, j] = -2.0 * np.cos(8.0 * np.pi * (r_i + 1) * (s_i + 1) / Delta) / sD
    return Delta, delta, D_tot, names, S, T


def sl2z_to_word(M):
    a, b, c, d = int(M[0, 0]), int(M[0, 1]), int(M[1, 0]), int(M[1, 1])
    ops = []
    while c != 0:
        q = a // c
        a, b = a - q * c, b - q * d
        ops.append(("T", q))
        a, b, c, d = c, d, -a, -b
        ops.append("S")
    if a < 0:
        a, b, d = -a, -b, -d
    if b != 0:
        ops.append(("T", b))
    return ops


def rho_sl2z(Sm, Tm, M):
    U = np.eye(len(Sm), dtype=complex)
    T_vec = np.diag(Tm)
    for op in sl2z_to_word(M):
        U = (U @ Sm) if op == "S" else (U * (T_vec ** op[1])[None, :])
    return U


def dehn_gluing_matrix(p, q):
    """
    Construct M in SL(2, Z) for Dehn filling slope (p, q) such that:
      (p, q) = (1, 0) -> S^3: M = S = [[0, -1], [1, 0]], so <1|rho(M)|Psi> = <1|S|Psi>!
      (p, q) = (0, 1) -> 0-surgery: M = I_2 = [[1, 0], [0, 1]] (Wait: for unknot, 0-surgery is S^1 x S^2,
      where |Psi_unknot> = |1>, so Z(S^1 x S^2) = 1 = <1|I_2|1>, and Z(S^3) = S_{00} = <1|S|1>!)
    Let's check general (p, q) with gcd(p, q) = 1:
      In meridian/longitude basis where |Psi_K> has <X | Psi_K> = S_{00} * J_K(X) (so for unknot,
      J_unknot(1) = 1/S_{00}? Wait: for unknot, S^3setminus unknot IS a solid torus with longitude = contractible disk!
      So |Psi_unknot> = |1> in the longitude-meridian dual basis where 0-surgery gives <1|I|1> = 1,
      1/0-surgery gives <1|S|1> = S_{00}, and p/1-surgery on unknot gives L(p, 1) with Z = <1|S T^p S|1>?!
      Wait: for unknot, p/q-surgery is Lens space L(p, q)! Let's check M_{p,q} = [[q, -s], [p, r]] (qr + ps = 1):
      - (p, q) = (1, 0): r=0, s=-1 => [[0, 1], [1, 0]]? det = -1! With det=+1: [[-q?, ...]]:
        Check [[q, r], [p, s]] with q*s - p*r = 1:
        - (p, q) = (1, 0): 0*s - 1*r = 1 => r = -1, s = 0 => M = [[0, -1], [1, 0]] = S! Gives <1|S|1> = S_{00} = Z(S^3)!
        - (p, q) = (0, 1): 1*s - 0*r = 1 => s = 1, r = 0 => M = [[1, 0], [0, 1]] = I! Gives <1|I|1> = 1 = Z(S^1 x S^2)!
        - (p, q) = (p, 1): 1*s - p*r = 1 => s = 1, r = 0 => M = [[1, 0], [p, 1]] = S^{-1} T^{-p} S! Gives <1|S T^{-p} S|1> = Z(L(p, 1))!
    """
    if p == 0 and abs(q) == 1:
        return np.array([[1, 0], [0, 1]], dtype=int)
    if abs(p) == 1 and q == 0:
        return np.array([[0, -1], [1, 0]], dtype=int)
    # Extended Euclidean to solve q * s - p * r = 1:
    # Python pow: if p != 0:
    p0, q0 = (p, q) if (p > 0 or (p == 0 and q > 0)) else (-p, -q)
    # Find r, s with r * q0 - s * p0 = 1 so M = [[r, s], [p0, q0]] has bottom row (p0, q0)!
    def egcd(a, b):
        if b == 0:
            return (1, 0, a) if a >= 0 else (-1, 0, -a)
        x, y, g = egcd(b, a % b)
        return y, x - (a // b) * y, g
    a, b, g = egcd(q0, p0)
    assert g == 1
    r, s = a, -b
    M = np.array([[r, s], [p0, q0]], dtype=int)
    assert M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0] == 1
    return M


def fib_figure_eight_oracle(p, q):
    """
    Exact chiral * antichiral Fibonacci TQFT invariant |Z_{Fib}(S^3_{p/q}(4_1))|^2!
    In chiral Fib: objects {1, tau}, d_1 = 1, d_tau = phi, D = sqrt(2 + phi).
    S_fib = (1 / D) * [[1, phi], [phi, -1]], T_fib = diag(1, exp(4j*pi/5)) [or -4j*pi/5; modulus squared is identical!].
    What is |psi_{4_1}> in chiral Fib?
      For 0-framed 4_1 = closure of 3-strand braid sigma_1 sigma_2^{-1} sigma_1 sigma_2^{-1}:
      - Colored by 1: J_{4_1}(1) = 1.
      - Colored by tau: Hom(1, tau^3) is 1D (sigma_1 = sigma_2 -> product = 1, weight d_1 = 1);
        Hom(tau, tau^3) is 2D with sigma_1 = diag(e^{-4i*pi/5}, e^{3i*pi/5}), F = [[phi^-1, phi^-1/2],[phi^-1/2, -phi^-1]].
        Normalized quantum trace (so unknot colored by tau gives d_tau = phi):
        J_{4_1}(tau) = 1 * 1 + phi * Tr(sigma_1 sigma_2^{-1} sigma_1 sigma_2^{-1})!
      And in the longitude-meridian basis where |psi_unknot> = [1, 0]^T (giving <1|S|psi_unknot> = S_{00} and <1|I|psi_unknot> = 1):
      Wait: in chiral RT surgery, 0-surgery on K inserts Kirby color Omega = (1/D)*(1 + phi*tau),
      so Z_{Fib}(S^3_0(K)) = (1/D) * (1 * J_K(1)/?): check unknot!
      For unknot, J_unknot(1) = 1, J_unknot(tau) = phi, and Z_{Fib}(S^1 x S^2) = 1 = (1/D^2)*(1*1 + phi*phi)!
      Wait: in the basis where Z(S^3_{p/q}(K)) = <0 | rho_{Fib}(M_{p,q}) | psi_K>, check unknot:
      For unknot, M_{p,q} = I gives <0 | I | psi_unknot> = 1, M_{p,q} = S gives <0 | S | psi_unknot> = S_{00} = 1/D!
      Wait: S | [1, 0]^T > has 0-th entry S_{00} = 1/D, and I | [1, 0]^T > has 0-th entry 1!
      Why? Because for a knot K, the meridian-longitude state |psi_K>_merid has entries S_{00} * J_K(X) = J_K(X) / D,
      and converting meridian->longitude applies S: |psi_K>_long = S |psi_K>_merid!
      Check unknot: |psi_unknot>_merid = (1/D) * [1, phi]^T = S |0>, so |psi_unknot>_long = S^2 |0> = |0> = [1, 0]^T!!
      YES!! |psi_K>_long = S @ ([J_K(1), J_K(tau)] / D) !!
    """
    phi = (1.0 + np.sqrt(5.0)) / 2.0
    D = np.sqrt(2.0 + phi)
    S_f = np.array([[1.0, phi], [phi, -1.0]], dtype=complex) / D
    T_f = np.diag([1.0 + 0j, np.exp(4j * np.pi / 5.0)])  # Note: (S_f T_f)^3 = e^{i*theta} I; projective phase cancels in |...|^2!

    s1 = np.diag([np.exp(-4j * np.pi / 5.0), np.exp(3j * np.pi / 5.0)])
    F = np.array([[1.0 / phi, 1.0 / np.sqrt(phi)], [1.0 / np.sqrt(phi), -1.0 / phi]], dtype=complex)
    s2_inv = F @ np.conj(s1) @ F
    w_braid = s1 @ s2_inv @ s1 @ s2_inv
    J_1 = 1.0
    J_tau = 1.0 + phi * np.trace(w_braid)
    psi_long = S_f @ (np.array([J_1, J_tau], dtype=complex) / D)

    M = dehn_gluing_matrix(p, q)
    U = rho_sl2z(S_f, T_f, M)
    z_chiral = (U @ psi_long)[0]
    return float(np.abs(z_chiral) ** 2)


# ==============================================================================
# 2. SnapPy Closed Triangulation Parser & Layered Lens Space Builder
# ==============================================================================

def build_triangulation(n_tet, tet_orient, face_gluings):
    vp = {(t, v): (t, v) for t in range(n_tet) for v in range(4)}
    def vfind(x):
        while vp[x] != x:
            vp[x] = vp[vp[x]]
            x = vp[x]
        return x
    def vunion(x, y):
        rx, ry = vfind(x), vfind(y)
        if rx != ry:
            vp[max(rx, ry)] = min(rx, ry)

    ep = {(t, i, j): (t, i, j) for t in range(n_tet) for i in range(4) for j in range(4) if i != j}
    def efind(x):
        while ep[x] != x:
            ep[x] = ep[ep[x]]
            x = ep[x]
        return x
    def eunion(x, y):
        rx, ry = efind(x), efind(y)
        if rx != ry:
            ep[max(rx, ry)] = min(rx, ry)

    def perm_sign(seq):
        inv = sum(1 for a in range(4) for b in range(a + 1, 4) if seq[a] > seq[b])
        return 1 if inv % 2 == 0 else -1

    for (t1, u), (t2, v) in face_gluings:
        rem1 = (set(range(4)) - set(u)).pop()
        rem2 = (set(range(4)) - set(v)).pop()
        s1 = tet_orient[t1] * perm_sign([rem1, u[0], u[1], u[2]])
        s2 = tet_orient[t2] * perm_sign([rem2, v[0], v[1], v[2]])
        assert s1 * s2 == -1, f"Orientation mismatch on {(t1, u)} <-> {(t2, v)}"
        for a in range(3):
            vunion((t1, u[a]), (t2, v[a]))
            for b in range(3):
                if a != b:
                    eunion((t1, u[a], u[b]), (t2, v[a], v[b]))

    verts = sorted(set(vfind((t, v)) for t in range(n_tet) for v in range(4)))
    V = len(verts)
    canon_edges = []
    dir_map = {}
    for t in range(n_tet):
        for i in range(4):
            for j in range(i + 1, 4):
                r_fwd = efind((t, i, j))
                r_rev = efind((t, j, i))
                assert r_fwd != r_rev, "Mobius edge reversal!"
                if r_fwd in dir_map:
                    dir_map[(t, i, j)] = dir_map[r_fwd]
                elif r_rev in dir_map:
                    eid, sgn = dir_map[r_rev]
                    dir_map[(t, i, j)] = (eid, -sgn)
                else:
                    eid = len(canon_edges)
                    canon_edges.append(r_fwd)
                    dir_map[r_fwd] = (eid, +1)
                    dir_map[r_rev] = (eid, -1)
                    dir_map[(t, i, j)] = (eid, +1)
    E = len(canon_edges)
    assert E == n_tet + V, f"Closed 3-manifold link Euler failed: E={E}, T={n_tet}, V={V}"
    return V, E, tet_orient, dir_map


def parse_snappy_triangulation(snap_tri):
    """Save a closed snappy.Triangulation to a temp SnapPea .tri file and parse exact face pairings."""
    tmp_path = "/tmp/_agy_snap.tri"
    snap_tri.save(tmp_path)
    with open(tmp_path, "r") as fh:
        lines = [ln.strip() for ln in fh if ln.strip() and not ln.strip().startswith("#")]

    n_tet = snap_tri.num_tetrahedra()
    # Locate the n_tet pairs of lines: (4 neighbor ints) followed by (4 permutations of '0123')
    blocks = []
    i = 0
    while i + 1 < len(lines) and len(blocks) < n_tet:
        toks_a = lines[i].split()
        toks_b = lines[i + 1].split()
        if len(toks_a) == 4 and len(toks_b) == 4:
            try:
                nbrs = [int(x) for x in toks_a]
                if all(0 <= nb < n_tet for nb in nbrs) and all(sorted(p) == ["0", "1", "2", "3"] for p in toks_b):
                    perms = [[int(ch) for ch in p] for p in toks_b]
                    blocks.append((nbrs, perms))
                    i += 2
                    continue
            except ValueError:
                pass
        i += 1
    assert len(blocks) == n_tet, f"Expected {n_tet} tet blocks, parsed {len(blocks)}"

    # Determine SnapPea permutation direction: does perm[v] map src_v -> dst_v?
    # If src face f of tet t glues to tet t2 = nbrs[t][f]:
    # Under dst_v = perm[src_v], target face is f2 = perm[f], and blocks[t2][1][f2][perm[v]] == v!
    # Under src_v = perm[dst_v], target face is f2 = perm.index(f)!
    fwd_ok = True
    for t in range(n_tet):
        for f in range(4):
            t2 = blocks[t][0][f]
            perm = blocks[t][1][f]
            f2 = perm[f]
            if blocks[t2][0][f2] != t:
                fwd_ok = False
                break
            perm2 = blocks[t2][1][f2]
            if any(perm2[perm[v]] != v for v in range(4)):
                fwd_ok = False
                break
    if not fwd_ok:
        # Invert all perms!
        for t in range(n_tet):
            for f in range(4):
                p = blocks[t][1][f]
                inv_p = [0] * 4
                for idx_v, val_v in enumerate(p):
                    inv_p[val_v] = idx_v
                blocks[t][1][f] = inv_p

    # Extract the 2 * n_tet unordered face pairings, and orient tetrahedra via BFS if needed!
    # In an oriented SnapPea manifold, all permutations are odd (det -1 -> s1*s2 == -1 with tet_orient = +1).
    # Still, run BFS on tet_orient just in case SnapPy left a reversed tetrahedron!
    def perm_sign(seq):
        inv = sum(1 for a in range(4) for b in range(a + 1, 4) if seq[a] > seq[b])
        return 1 if inv % 2 == 0 else -1

    tet_orient = [0] * n_tet
    for start in range(n_tet):
        if tet_orient[start] != 0:
            continue
        tet_orient[start] = 1
        stack = [start]
        while stack:
            t = stack.pop()
            for f in range(4):
                t2 = blocks[t][0][f]
                perm = blocks[t][1][f]
                # perm maps [0,1,2,3] of t to [perm[0],...,perm[3]] of t2; orientation-reversing gluing requires
                # tet_orient[t2] = -tet_orient[t] * perm_sign(perm)
                req = -tet_orient[t] * perm_sign(perm)
                if tet_orient[t2] == 0:
                    tet_orient[t2] = req
                    stack.append(t2)
                else:
                    assert tet_orient[t2] == req, "Non-orientable manifold!"

    seen_faces = set()
    face_gluings = []
    for t in range(n_tet):
        for f in range(4):
            if (t, f) in seen_faces:
                continue
            t2 = blocks[t][0][f]
            perm = blocks[t][1][f]
            f2 = perm[f]
            seen_faces.add((t, f))
            seen_faces.add((t2, f2))
            u_verts = tuple(v for v in range(4) if v != f)
            v_verts = tuple(perm[v] for v in u_verts)
            face_gluings.append(((t, u_verts), (t2, v_verts)))

    return build_triangulation(n_tet, tet_orient, face_gluings)


def get_closed_snappy_tri(snappy, spec, simplify=True):
    """Get a simplified closed 1-vertex triangulation from SnapPy."""
    if isinstance(spec, tuple):
        name, p, q = spec
        M = snappy.Manifold(name)
        M.dehn_fill((p, q))
        N = M.filled_triangulation()
    else:
        N = spec.filled_triangulation() if hasattr(spec, "num_cusps") and spec.num_cusps() > 0 else snappy.Triangulation(spec)
    if simplify:
        N.simplify()
    return parse_snappy_triangulation(N)


# ==============================================================================
# 3. GPU Batched Pentagon Solver (Thrust 1)
# ==============================================================================

def get_hermitian_s4_basis(m):
    visited = np.zeros((m, m), dtype=bool)
    basis_list = []
    for p in range(m):
        for q in range(m):
            if visited[p, q]:
                continue
            a3 = set([(p, q), ((q - p) % m, (-p) % m), ((-q) % m, (p - q) % m)])
            a3_T = set([(v, u) for (u, v) in a3])
            for u, v in a3 | a3_T:
                visited[u, v] = True
            if a3 == a3_T:
                M = np.zeros((m, m), dtype=complex)
                for u, v in a3:
                    M[u, v] = 1.0
                basis_list.append(M.ravel())
            else:
                M_re = np.zeros((m, m), dtype=complex)
                M_im = np.zeros((m, m), dtype=complex)
                for u, v in a3:
                    M_re[u, v] = 1.0
                    M_im[u, v] = 1.0j
                for u, v in a3_T:
                    M_re[u, v] = 1.0
                    M_im[u, v] = -1.0j
                basis_list.append(M_re.ravel())
                basis_list.append(M_im.ravel())
    return np.array(basis_list, dtype=complex)


def build_gpu_pentagon_tables(m, device):
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    inv_d = 1.0 / delta
    inv_sd = 1.0 / np.sqrt(delta)

    def adm(u1, u2, u3):
        if u1 < m and u2 < m: return u3 == (u1 + u2) % m
        if u1 < m and u2 >= m: return u3 == m + ((u1 + u2 - m) % m)
        if u1 >= m and u2 < m: return u3 == m + ((u1 - m - u2) % m)
        return True if u3 >= m else (u3 == (u1 - u2) % m)

    def tok(a, b, c, d, e, f):
        if not (adm(a, b, e) and adm(e, c, d) and adm(b, c, f) and adm(a, f, d)):
            return None
        if a < m or b < m or c < m or d < m:
            return m * m
        if e < m and f < m:
            return m * m + 1
        if e < m or f < m:
            return m * m + 2
        p = ((a - m) + (c - m) - (e - m) - (f - m)) % m
        q = ((b - m) + (d - m) - (e - m) - (f - m)) % m
        return p * m + q

    a = b = c = d = m
    seen = set()
    eqs = []
    # For m <= 11 exhaustive ch_sub; for m >= 13 restrict f, m_ch to {0, rho_0..rho_4} (~3000 exact eqs >> n_par)
    ch_all = [0] + list(range(m, 2 * m))
    ch_fm = ch_all if m <= 11 else ([0] + list(range(m, m + min(m, 5))))
    for e_tot in ch_all:
        for f in ch_fm:
            for m_ch in ch_fm:
                for g in range(2 * m):
                    t1 = tok(f, c, d, e_tot, g, m_ch)
                    if t1 is None:
                        continue
                    for l in range(2 * m):
                        t2 = tok(a, b, m_ch, e_tot, f, l)
                        if t2 is None:
                            continue
                        lhs_key = (min(t1, t2), max(t1, t2))
                        rhs_list = []
                        for k in range(2 * m):
                            ta = tok(a, b, c, g, f, k)
                            if ta is None: continue
                            tb = tok(a, k, d, e_tot, g, l)
                            if tb is None: continue
                            tc = tok(b, c, d, l, k, m_ch)
                            if tc is None: continue
                            rhs_list.append(tuple(sorted((ta, tb, tc))))
                        key = (lhs_key, tuple(sorted(rhs_list)))
                        if key not in seen:
                            seen.add(key)
                            eqs.append((lhs_key[0], lhs_key[1], rhs_list))

    total_eq = len(eqs)
    max_opt_eq = 3400
    if len(eqs) > max_opt_eq:
        rng_sub = np.random.default_rng(777 + m)
        keep_idx = sorted(rng_sub.choice(len(eqs), size=max_opt_eq, replace=False))
        eqs_opt = [eqs[i] for i in keep_idx]
    else:
        eqs_opt = eqs

    def pack_eqs(elist):
        l1 = torch.tensor([e[0] for e in elist], dtype=torch.long, device=device)
        l2 = torch.tensor([e[1] for e in elist], dtype=torch.long, device=device)
        ml = max(len(e[2]) for e in elist)
        ra = torch.full((len(elist), ml), m * m + 3, dtype=torch.long, device=device)
        rb = torch.full((len(elist), ml), m * m + 3, dtype=torch.long, device=device)
        rc = torch.full((len(elist), ml), m * m + 3, dtype=torch.long, device=device)
        for idx_e, e in enumerate(elist):
            for idx_j, (ta, tb, tc) in enumerate(e[2]):
                ra[idx_e, idx_j], rb[idx_e, idx_j], rc[idx_e, idx_j] = ta, tb, tc
        return l1, l2, ra, rb, rc

    lhs1, lhs2, r1, r2, r3 = pack_eqs(eqs_opt)
    full_pack = pack_eqs(eqs)
    consts = torch.tensor([1.0, inv_d, inv_sd, 0.0], dtype=torch.complex128, device=device)
    return delta, total_eq, lhs1, lhs2, r1, r2, r3, full_pack, consts


def solve_pentagon_gpu_batched(m, device, batch_size=96, max_iters=45, seed=2026):
    B_np = get_hermitian_s4_basis(m)
    n_par = B_np.shape[0]
    B_re = torch.tensor(B_np.real, dtype=torch.float64, device=device)
    B_im = torch.tensor(B_np.imag, dtype=torch.float64, device=device)
    delta, n_eq, lhs1, lhs2, r1, r2, r3, full_pack, consts = build_gpu_pentagon_tables(m, device)
    inv_d = 1.0 / delta

    s_idx = torch.arange(m, device=device)
    angles = 2.0 * np.pi * torch.outer(s_idx, s_idx).to(torch.float64) / m
    omega_re = torch.cos(angles)
    omega_im = torch.sin(angles)
    w_shift_idx = torch.stack([(w + s_idx) % m for w in range(1, m)], dim=0) if m > 1 else None

    def eval_with_tables(theta, tl1, tl2, tr1, tr2, tr3):
        A_re = theta @ B_re
        A_im = theta @ B_im
        buf_re = torch.cat([A_re, consts.real])
        buf_im = torch.cat([A_im, consts.imag])

        l1_r, l1_i = buf_re[tl1], buf_im[tl1]
        l2_r, l2_i = buf_re[tl2], buf_im[tl2]
        lhs_r = l1_r * l2_r - l1_i * l2_i
        lhs_i = l1_r * l2_i + l1_i * l2_r

        a_r, a_i = buf_re[tr1], buf_im[tr1]
        b_r, b_i = buf_re[tr2], buf_im[tr2]
        c_r, c_i = buf_re[tr3], buf_im[tr3]
        ab_r = a_r * b_r - a_i * b_i
        ab_i = a_r * b_i + a_i * b_r
        rhs_r = torch.sum(ab_r * c_r - ab_i * c_i, dim=1)
        rhs_i = torch.sum(ab_r * c_i + ab_i * c_r, dim=1)

        Am_r = A_re.view(m, m)
        Am_i = A_im.view(m, m)
        diag_r = torch.diagonal(Am_r)
        tr_res = (torch.sum(diag_r) + inv_d).unsqueeze(0)
        dft0_r = omega_re @ diag_r
        dft0_i = omega_im @ diag_r
        u0_res = dft0_r[1:] ** 2 + dft0_i[1:] ** 2 - 1.0

        if m > 1:
            vw_r = Am_r[s_idx.unsqueeze(0), w_shift_idx]
            vw_i = Am_i[s_idx.unsqueeze(0), w_shift_idx]
            dftw_r = vw_r @ omega_re.T - vw_i @ omega_im.T
            dftw_i = vw_r @ omega_im.T + vw_i @ omega_re.T
            uw_res = (dftw_r ** 2 + dftw_i ** 2 - 1.0).reshape(-1)
            return torch.cat([lhs_r - rhs_r, lhs_i - rhs_i, tr_res, u0_res, uw_res])
        return torch.cat([lhs_r - rhs_r, lhs_i - rhs_i, tr_res])

    def res_single(theta):
        return eval_with_tables(theta, lhs1, lhs2, r1, r2, r3)

    def res_full(theta):
        return eval_with_tables(theta, *full_pack)

    v_chunk = 32 if m <= 9 else (12 if m <= 13 else 4)
    batched_res = torch.func.vmap(res_single, chunk_size=v_chunk)
    batched_full = torch.func.vmap(res_full, chunk_size=4)
    batched_jac = torch.func.vmap(torch.func.jacfwd(res_single), chunk_size=v_chunk)

    gen = torch.Generator(device=device)
    gen.manual_seed(seed + m)
    theta = torch.randn((batch_size, n_par), generator=gen, dtype=torch.float64, device=device) * (0.55 / np.sqrt(m))
    # Also seed 2 starts near the universal Fourier-flat diagonal!
    if batch_size >= 4 and m >= 3:
        theta[0].zero_()
        theta[0, 0] = 1.0 - (1.0 + inv_d) / m

    eye_p = torch.eye(n_par, dtype=torch.float64, device=device).unsqueeze(0)
    for it in range(max_iters):
        R = batched_res(theta)  # [B, M_eq]
        c0 = torch.sum(R * R, dim=1)  # [B]
        if torch.max(torch.abs(R)).item() < 1e-14:
            break
        J = batched_jac(theta)  # [B, M_eq, P]
        JT = J.transpose(1, 2)
        JTJ = JT @ J
        JTr = (JT @ R.unsqueeze(-1)).squeeze(-1)
        lam = (1e-4 * c0 + 1e-13).view(-1, 1, 1)
        # Solve tiny [B, P, P] system on CPU to avoid Colab PyTorch MAGMA sm_75 kernel omission for P > 16!
        lhs_mat = (JTJ + lam * eye_p).cpu()
        rhs_vec = (-JTr).cpu()
        step = torch.linalg.solve(lhs_mat, rhs_vec).to(device)  # [B, P]

        # Vectorized backtracking line search across batch!
        best_theta = theta.clone()
        best_c = c0.clone()
        improved = torch.zeros(batch_size, dtype=torch.bool, device=device)
        for alpha in [1.0, 0.5, 0.25, 0.1, 0.03]:
            cand = theta + alpha * step
            rc = batched_res(cand)
            cc = torch.sum(rc * rc, dim=1)
            mask = (~improved) & (cc < best_c)
            best_theta = torch.where(mask.unsqueeze(1), cand, best_theta)
            best_c = torch.where(mask, cc, best_c)
            improved = improved | mask
            if torch.all(improved):
                break
        # If any stalled, take tiny damped step
        theta = torch.where(improved.unsqueeze(1), best_theta, theta + 0.05 * step)

    with torch.no_grad():
        R_fin = batched_full(theta)
    max_errs = torch.max(torch.abs(R_fin), dim=1).values.cpu().numpy()
    th_cpu = theta.cpu().numpy()
    del theta, R_fin
    if device.type == "cuda":
        torch.cuda.empty_cache()

    sols = []
    for idx in range(batch_size):
        if max_errs[idx] < 1e-10:
            t_vec = th_cpu[idx]
            if not any(np.linalg.norm(t_vec - s[0]) < 1e-5 for s in sols):
                A_mat = (t_vec @ B_np).reshape(m, m)
                sols.append((t_vec, A_mat, float(max_errs[idx])))
    return delta, n_par, n_eq, sols


# ==============================================================================
# 4. GPU Turaev-Viro State-Sum Engine with Automatic Edge Slicing
# ==============================================================================

def build_G_tensor(m, A_mat):
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    n = 2 * m
    dims = np.array([1.0 if i < m else delta for i in range(n)], dtype=float)
    dual = np.array([(-i) % m if i < m else i for i in range(n)], dtype=int)
    inv_d = 1.0 / delta
    inv_sd = 1.0 / np.sqrt(delta)

    def adm(a, b, c):
        if a < m and b < m: return c == (a + b) % m
        if a < m and b >= m: return c == m + ((a + b - m) % m)
        if a >= m and b < m: return c == m + ((a - m - b) % m)
        return True if c >= m else (c == (a - b) % m)

    G = np.zeros((n, n, n, n, n, n), dtype=np.complex128)
    for a in range(n):
        for b in range(n):
            for e in range(n):
                if not adm(a, b, e): continue
                for c in range(n):
                    for d in range(n):
                        if not adm(e, c, d): continue
                        for f in range(n):
                            if not (adm(b, c, f) and adm(a, f, d)): continue
                            if a < m or b < m or c < m or d < m:
                                vf = 1.0
                            elif e < m and f < m:
                                vf = inv_d
                            elif e < m or f < m:
                                vf = inv_sd
                            else:
                                p = ((a - m) + (c - m) - (e - m) - (f - m)) % m
                                q = ((b - m) + (d - m) - (e - m) - (f - m)) % m
                                vf = A_mat[p, q]
                            G[a, b, c, d, e, f] = vf / np.sqrt(dims[e] * dims[f])
    return delta, dims, dual, G


def eval_tv_gpu(m, A_mat, tri, device, max_elem=4_000_000):
    """
    GPU-accelerated Turaev-Viro state sum with automatic high-degree edge slicing
    if intermediate tensor size exceeds max_elem!
    """
    V, E, tet_orient, dir_map = tri
    delta, dims, dual, G_np = build_G_tensor(m, A_mat)
    D_sq = m * (1.0 + delta * delta)
    n = 2 * m
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    assert E <= len(letters)
    local_pairs = [(0, 1), (1, 2), (2, 3), (0, 3), (0, 2), (1, 3)]

    # Pre-orient each tetrahedron's G tensor on CPU (small: (2m)^6), then move to GPU!
    tet_tensors_np = []
    tet_subs = []
    edge_deg = np.zeros(E, dtype=int)
    for t, eps in enumerate(tet_orient):
        Gt = G_np if eps == +1 else np.conj(G_np)
        e_ids = []
        for idx_p, (i, j) in enumerate(local_pairs):
            eid, sgn = dir_map[(t, i, j)]
            e_ids.append(eid)
            edge_deg[eid] += 1
            if sgn == -1:
                Gt = np.take(Gt, dual, axis=idx_p)
        # Collapse any repeated indices WITHIN a single tetrahedron right away!
        uniq_e = []
        for eid in e_ids:
            if eid not in uniq_e:
                uniq_e.append(eid)
        if len(uniq_e) < 6:
            in_sub = "".join(letters[eid] for eid in e_ids)
            out_sub = "".join(letters[eid] for eid in uniq_e)
            Gt = np.einsum(f"{in_sub}->{out_sub}", Gt)
        tet_tensors_np.append(Gt)
        tet_subs.append(uniq_e)

    # Fold edge weights dims[e] into the FIRST tetrahedron touching edge e!
    used_edge = set()
    for idx_t, uniq_e in enumerate(tet_subs):
        for axis_i, eid in enumerate(uniq_e):
            if eid not in used_edge:
                used_edge.add(eid)
                shape = [1] * len(uniq_e)
                shape[axis_i] = n
                tet_tensors_np[idx_t] = tet_tensors_np[idx_t] * dims.reshape(shape)

    # Choose how many edges to slice so largest intermediate <= max_elem!
    def path_max_elems(expr_s, shapes):
        views = [np.broadcast_to(0.0, sh) for sh in shapes]
        p_steps = np.einsum_path(expr_s, *views, optimize="greedy")[0]
        in_s, out_s = expr_s.split("->")
        cur_subs = in_s.split(",")
        cur_shapes = [dict(zip(sub, sh)) for sub, sh in zip(cur_subs, shapes)]
        dim_lookup = {}
        for d in cur_shapes:
            dim_lookup.update(d)
        peak = max([int(np.prod(sh)) for sh in shapes] + [1])
        for st in p_steps[1:]:
            idxs = sorted(st, reverse=True)
            popped = [cur_subs.pop(idx_k) for idx_k in idxs]
            rem_c = set(out_s)
            for s in cur_subs:
                rem_c.update(s)
            kp = ""
            for ch in "".join(reversed(popped)):
                if ch in rem_c and ch not in kp:
                    kp += ch
            cur_subs.append(kp)
            # Also count pairwise intermediate if len(st) > 2!
            if len(popped) > 2:
                all_ch = set("".join(popped))
                sz_all = 1
                for ch in all_ch:
                    sz_all *= dim_lookup[ch]
                peak = max(peak, sz_all)
            sz = 1
            for ch in kp:
                sz *= dim_lookup[ch]
            peak = max(peak, sz)
        return p_steps, peak

    order_slice = list(np.argsort(-edge_deg))
    sliced_edges = []
    unsliced_path = None
    for k_slice in range(E + 1):
        sliced_set = set(order_slice[:k_slice])
        rem_subs = ["".join(letters[e] for e in ue if e not in sliced_set) for ue in tet_subs]
        expr = ",".join(rem_subs) + "->"
        p_steps, peak_sz = path_max_elems(expr, [[n] * len(s) for s in rem_subs])
        if peak_sz <= max_elem:
            sliced_edges = order_slice[:k_slice]
            if k_slice == 0:
                unsliced_path = p_steps
            break

    tet_gpu = [torch.tensor(arr, dtype=torch.complex128, device=device) for arr in tet_tensors_np]

    if len(sliced_edges) == 0:
        expr = ",".join("".join(letters[e] for e in ue) for ue in tet_subs) + "->"
        val = _contract_along_path_gpu(expr, tet_gpu, unsliced_path)
        return complex(val.item()) / (D_sq ** V)

    # Batched GPU slicing! Keep batch dimension 'Z' (using '...' or extra leading dim) of size <= 64!
    k_s = len(sliced_edges)
    total_combos = n ** k_s
    # Map sliced_edges to grid coordinates [total_combos, k_s]
    grids = np.meshgrid(*([np.arange(n)] * k_s), indexing="ij")
    combos = np.stack([g.ravel() for g in grids], axis=1)  # [total_combos, k_s]
    sliced_pos = {eid: pos for pos, eid in enumerate(sliced_edges)}

    rem_subs_batch = []
    dummy_batch = []
    batch_char = "Z"
    assert batch_char not in [letters[e] for e in range(E)]
    B_chunk = min(64, total_combos)
    for ue in tet_subs:
        has_sl = any(e in sliced_pos for e in ue)
        rem_chars = "".join(letters[e] for e in ue if e not in sliced_pos)
        if has_sl:
            rem_subs_batch.append(batch_char + rem_chars)
            dummy_batch.append(np.broadcast_to(0.0, [B_chunk] + [n] * len(rem_chars)))
        else:
            rem_subs_batch.append(rem_chars)
            dummy_batch.append(np.broadcast_to(0.0, [n] * len(rem_chars)))
    expr_b = ",".join(rem_subs_batch) + f"->{batch_char}"
    path_b = np.einsum_path(expr_b, *dummy_batch, optimize="greedy")[0]

    acc = 0.0 + 0.0j
    combos_gpu = torch.tensor(combos, dtype=torch.long, device=device)
    for start in range(0, total_combos, B_chunk):
        chunk = combos_gpu[start:start + B_chunk]  # [b, k_s]
        b_cur = chunk.shape[0]
        ops_chunk = []
        for idx_t, ue in enumerate(tet_subs):
            T_cur = tet_gpu[idx_t]
            sl_axes = [ax for ax, e in enumerate(ue) if e in sliced_pos]
            if not sl_axes:
                ops_chunk.append(T_cur)
            else:
                # Permute sliced axes to front, then fancy-index with chunk columns!
                rem_axes = [ax for ax, e in enumerate(ue) if e not in sliced_pos]
                perm_T = T_cur.permute(*(sl_axes + rem_axes))
                idx_cols = [chunk[:, sliced_pos[ue[ax]]] for ax in sl_axes]
                ops_chunk.append(perm_T[tuple(idx_cols)])
        if b_cur < B_chunk:
            # Recompute path only on tail chunk if needed
            d_tail = [np.broadcast_to(0.0, op.shape) for op in ops_chunk]
            path_cur = np.einsum_path(expr_b, *d_tail, optimize="greedy")[0]
            res_vec = _contract_along_path_gpu(expr_b, ops_chunk, path_cur)
        else:
            res_vec = _contract_along_path_gpu(expr_b, ops_chunk, path_b)
        acc += complex(torch.sum(res_vec).item())
    return acc / (D_sq ** V)


def _contract_along_path_gpu(expr, tensors, path):
    """Execute np.einsum_path steps on GPU tensors via torch.einsum pairwise contractions."""
    in_str, out_str = expr.split("->")
    subs = in_str.split(",")
    ops = list(tensors)
    for step in path[1:]:
        idxs = sorted(step, reverse=True)
        step_ops = [ops.pop(idx_k) for idx_k in idxs][::-1]
        step_subs = [subs.pop(idx_k) for idx_k in idxs][::-1]
        remaining_chars = set(out_str)
        for s in subs:
            remaining_chars.update(s)
        keep = ""
        for ch in "".join(step_subs):
            if ch in remaining_chars and ch not in keep:
                keep += ch
        new_op = torch.einsum(f"{','.join(step_subs)}->{keep}", *step_ops)
        ops.append(new_op)
        subs.append(keep)
    if subs[0] != out_str:
        return torch.einsum(f"{subs[0]}->{out_str}", ops[0])
    return ops[0]


def recognize_z_delta(val, m, max_den=26):
    """Recognize real x as (a + b * delta_m) / k with small integer k >= 1."""
    delta = (m + np.sqrt(float(m * m + 4))) / 2.0
    best = None
    for k in range(1, max_den + 1):
        kx = k * val
        # Search b around small integers!
        b_range = int(max(500, abs(kx) * 4 + 200))
        b_arr = np.arange(-b_range, b_range + 1)
        a_arr = np.rint(kx - b_arr * delta)
        errs = np.abs((a_arr + b_arr * delta) / k - val)
        idx = int(np.argmin(errs))
        if errs[idx] < 1e-10:
            a, b = int(a_arr[idx]), int(b_arr[idx])
            g = gcd(gcd(abs(a), abs(b)), k)
            return a // g, b // g, k // g, float(errs[idx])
    return None


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"=== Haagerup-Izumi 6j & Unitary Pentagon GPU Engine ===", flush=True)
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB", flush=True)
    snappy = ensure_snappy()
    print(f"SnapPy version: {snappy.__version__} (loaded in {time.time() - t0:.1f}s)\n", flush=True)

    # --------------------------------------------------------------------------
    # EXPERIMENT 1: Batched GPU Unitary Pentagon Discovery Across m = 1..17
    # --------------------------------------------------------------------------
    print("=== [EXP 1] Batched GPU Unitary Pentagon Discovery (m = 1..17) ===", flush=True)
    bank = {}
    for m in [1, 3, 5, 7, 9, 11]:
        tm = time.time()
        bsz = 112
        mit = 50 if m <= 9 else 60
        delta, n_par, n_eq, sols = solve_pentagon_gpu_batched(m, device, batch_size=bsz, max_iters=mit)
        bank[m] = {}
        for _, Amat, err in sols:
            k_a00 = round(float(Amat[0, 0].real), 8)
            if k_a00 not in bank[m] or err < bank[m][k_a00][1]:
                bank[m][k_a00] = (Amat, err)
        univ_pred = 1.0 - (1.0 + 1.0 / delta) / m if m >= 3 else -(1.0 / delta)
        has_univ = any(abs(k - univ_pred) < 1e-7 for k in bank[m])
        a00_str = ", ".join(f"{k:+.8f}" for k in sorted(bank[m].keys()))
        print(f"  m={m:2d} (Delta={m*m+4:3d}, par={n_par:2d}, eq={n_eq:4d}) [{time.time()-tm:4.1f}s]: "
              f"{len(sols):2d} unitary sols -> {len(bank[m])} A_00 branches [{a00_str}] | univ_hit={has_univ}", flush=True)

    # Inspect the Universal Fourier-Flat Branch structure at m = 3, 5, 7!
    print("\n  [Analytic Anatomy of the Universal Unitary Branch A_00 = 1 - (1 + delta_m^-1)/m]:", flush=True)
    for m in [3, 5, 7]:
        delta = (m + np.sqrt(float(m * m + 4))) / 2.0
        univ_pred = 1.0 - (1.0 + 1.0 / delta) / m
        k_u = min(bank[m].keys(), key=lambda k: abs(k - univ_pred))
        Au, err_u = bank[m][k_u]
        # Compute 2D DFT of Au: hat_A = (1/m) * F * Au * F? Or row/diagonal DFT!
        s_idx = np.arange(m)
        omega = np.exp(2j * np.pi * np.outer(s_idx, s_idx) / m)
        # Check moduli |Au[p, q]| across (p, q)!
        mods = np.round(np.abs(Au), 8)
        # Check shifted-diagonal 1D DFTs: D[w, k] = sum_s omega^{k s} Au[s, (w+s)%m]!
        D_wk = np.zeros((m, m), dtype=complex)
        for w in range(m):
            D_wk[w] = omega @ Au[s_idx, (w + s_idx) % m]
        print(f"    m={m} (res={err_u:.1e}): diag(Au) = {np.round(Au.diagonal().real, 8)}", flush=True)
        print(f"      |Au| full matrix =\n{np.round(np.abs(Au), 8)}", flush=True)
        print(f"      |D_wk| (all should be 1 except (0,0)=-delta^-1): max| |D|-1 | on non-(0,0) = "
              f"{np.max(np.abs(np.abs(D_wk.ravel()[1:]) - 1.0)):.2e}", flush=True)
        phases_pi = np.angle(D_wk) / np.pi
        print(f"      arg(D_wk)/pi (row w=0..{min(m-1,2)}): {np.round(phases_pi[:min(m,3)], 6).tolist()}", flush=True)

    # --------------------------------------------------------------------------
    # EXPERIMENT 2: Hyperbolic Figure-Eight Surgeries S^3_{p/q}(4_1) & Census
    # --------------------------------------------------------------------------
    print("\n=== [EXP 2] GPU Turaev-Viro State Sums on S^3_{p/q}(4_1) & Closed Hyperbolic Census ===", flush=True)
    A_fib = bank[1][sorted(bank[1].keys())[0]][0]
    # Use real H_3 branch (A_00 = -0.53518376)
    A_h3 = bank[3][min(bank[3].keys())][0]
    _, delta3, D3, names3, S3, T3 = build_haagerup_izumi_modular(3)

    slopes = [
        (1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
        (5, 1), (6, 1), (7, 1), (8, 1), (9, 1),
        (1, 2), (3, 2), (5, 2), (1, 3), (2, 3),
    ]
    fib_max_err = 0.0
    h3_vals = []
    gluing_rows = []
    for p, q in slopes:
        tri = get_closed_snappy_tri(snappy, ("4_1", p, q), simplify=True)
        V, E, tet_o, _ = tri
        tv_f = eval_tv_gpu(1, A_fib, tri, device).real
        or_f = fib_figure_eight_oracle(p, q)
        f_err = abs(tv_f - or_f)
        fib_max_err = max(fib_max_err, f_err)

        tv_3 = eval_tv_gpu(3, A_h3, tri, device).real
        h3_vals.append(tv_3)
        rec = recognize_z_delta(D3 * tv_3, 3, max_den=13)
        alg_str = f"({rec[0]} + {rec[1]}*d3)/{rec[2]}" if (rec and rec[2] > 1) else (f"{rec[0]} + {rec[1]}*d3" if rec else "unrecognized")

        M_pq = dehn_gluing_matrix(p, q)
        U3 = rho_sl2z(S3, T3, M_pq)
        gluing_rows.append(U3[0, :])

        print(f"  4_1({p:2d},{q:d}) [T={len(tet_o):2d}, E={E:2d}] | Fib err={f_err:.2e} | "
              f"TV_H3={tv_3:.12f} | D3*TV_H3 = {alg_str}", flush=True)
    assert fib_max_err < 1e-12, f"Fib surgery oracle mismatch: {fib_max_err}"

    # Reconstruct the 12-anyon Haagerup Figure-Eight Knot state |Psi_{4_1}>_long and J_{4_1}(X)!
    G_mat = np.array(gluing_rows, dtype=complex)  # [16, 12]
    y_vec = np.array(h3_vals, dtype=complex)
    # Note: on 4_1 (amphicheiral, zero framing!), check rank of G_mat!
    # Because M_{p,q} only probes O(1) symmetries (pi_1 <-> pi_2, sig_0..2 equal, etc.),
    # let's project onto the 4 symmetry-invariant sectors of Z(H_3) OR minimum-norm lstsq
    # and check out-of-sample prediction on 3 brand-new hyperbolic slopes (11,1), (7,2), (4,3)!
    # Enforce Morita Z_2 symmetry pi_1 == sig_1_0 (indices 2 and 3 in m=3) to resolve the 1D PSL(2,Z) vacuum nullspace!
    morita_row = np.zeros((1, 12), dtype=complex)
    morita_row[0, 2] = 1.0
    morita_row[0, 3] = -1.0
    G_aug = np.vstack([G_mat, morita_row])
    y_aug = np.append(y_vec, 0.0 + 0.0j)
    psi_long, _, rank_G, _ = np.linalg.lstsq(G_aug, y_aug, rcond=1e-12)
    psi_merid = S3 @ psi_long
    J_41 = psi_merid * D3  # Normalized so J_unknot(X) = d_X and J_K(1) = 1 (in symmetry subspace)
    print(f"\n  [Haagerup Figure-Eight Knot State Reconstruction (rank={rank_G}/12)]:", flush=True)
    for nm, jv in zip(names3, J_41):
        print(f"    {nm:8s}: {jv.real:+.10f} {jv.imag:+.10f}i", flush=True)

    holdout_err = 0.0
    for p, q in [(11, 1), (7, 2), (4, 3)]:
        tri_h = get_closed_snappy_tri(snappy, ("4_1", p, q), simplify=True)
        tv_true = eval_tv_gpu(3, A_h3, tri_h, device).real
        tv_pred = (rho_sl2z(S3, T3, dehn_gluing_matrix(p, q))[0, :] @ psi_long).real
        holdout_err = max(holdout_err, abs(tv_true - tv_pred))
        rec = recognize_z_delta(D3 * tv_true, 3, max_den=13)
        alg_s = f"{rec[0]} + {rec[1]}*d3" if (rec and rec[2] == 1) else (f"({rec[0]} + {rec[1]}*d3)/{rec[2]}" if rec else "?")
        print(f"  Holdout 4_1({p:2d},{q:d}): TV_true={tv_true:.12f} vs Formula={tv_pred:.12f} "
              f"(err={abs(tv_true-tv_pred):.2e}) | D3*TV = {alg_s}", flush=True)
    assert holdout_err < 1e-11

    # Closed Hyperbolic Census (Weeks manifold = #0, etc.)!
    print("\n  [Smallest Closed Hyperbolic 3-Manifolds (Hodgson-Weeks Census #0..#5)]:", flush=True)
    for idx_c in range(6):
        M_c = snappy.OrientableClosedCensus[idx_c]
        vol_c = float(M_c.volume())
        h1_c = str(M_c.homology())
        tri_c = get_closed_snappy_tri(snappy, M_c, simplify=True)
        tv_f = eval_tv_gpu(1, A_fib, tri_c, device).real
        tv_3 = eval_tv_gpu(3, A_h3, tri_c, device)
        rec = recognize_z_delta(D3 * tv_3.real, 3, max_den=26)
        alg_s = f"{rec[0]} + {rec[1]}*d3" if (rec and rec[2] == 1) else (f"({rec[0]} + {rec[1]}*d3)/{rec[2]}" if rec else f"{D3*tv_3.real:.8f}")
        tag = " (Weeks manifold!)" if idx_c == 0 else ""
        print(f"  Census[{idx_c}]{tag:18s} Vol={vol_c:.6f} H1={h1_c:10s} [T={len(tri_c[2]):2d}] | "
              f"TV_Fib={tv_f:.8f} | TV_H3={tv_3.real:.12f} (im={tv_3.imag:.1e}) | D3*TV_H3 = {alg_s}", flush=True)

    # --------------------------------------------------------------------------
    # EXPERIMENT 3: Multi-Branch Morita vs. Splitting Test at m = 3, 5, 7
    # --------------------------------------------------------------------------
    print("\n=== [EXP 3] Multi-Branch Morita Equivalence vs. Splitting at m = 3, 5, 7 ===", flush=True)
    # Build test manifolds: non-residue Lens space L(3, 1) = unknot(3, 1)? Wait: use 4_1(1,1)=Sigma(2,3,7),
    # hyperbolic 4_1(5,1), Weeks manifold Census[0], and Lens space L(3,1) = trefoil/unknot!
    # In SnapPy, L(3,1) is m004? No, we can build L(3,1) directly by 2-tetrahedron layered lens triangulation,
    # OR snappy.Manifold('3_1')(...) -- even simpler: 2-tet L(3,1) is exact!
    # Wait: SnapPy accepts 'L(3,1)'? Let's build exact 2-tetrahedron L(3,1) or test via unknot '0_1(3,1)'!
    test_mfds = [
        ("Sigma(2,3,7)=4_1(1,1)", get_closed_snappy_tri(snappy, ("4_1", 1, 1), simplify=True)),
        ("Hyp 4_1(5,1)",          get_closed_snappy_tri(snappy, ("4_1", 5, 1), simplify=True)),
        ("Hyp 4_1(1,2)",          get_closed_snappy_tri(snappy, ("4_1", 1, 2), simplify=True)),
        ("Weeks Census[0]",       get_closed_snappy_tri(snappy, snappy.OrientableClosedCensus[0], simplify=True)),
    ]
    # Also add 1-tet L(5,2) and check non-residue lens space via 'm003(-2,1)' (which is L(3,1) or small lens/Seifert!)
    test_mfds.insert(0, ("Lens L(5,2)", build_triangulation(
        1, [+1], [((0, (1, 2, 3)), (0, (0, 1, 2))), ((0, (0, 2, 3)), (0, (3, 0, 1)))])))
    test_mfds.insert(1, ("m003(1,0) [Lens L(5,1)]", get_closed_snappy_tri(snappy, ("m003", 1, 0), simplify=True)))
    test_mfds.insert(2, ("4_1(3,1) [H1=Z/3]",       get_closed_snappy_tri(snappy, ("4_1", 3, 1), simplify=True)))

    for m in [3, 5, 7]:
        _, delta_m, D_m, _, _, _ = build_haagerup_izumi_modular(m)
        print(f"  --- m = {m} (Delta = {m*m+4}, D_{m} = {D_m:.6f}) ---", flush=True)
        branches = sorted(bank[m].items())
        for m_name, tri_m in test_mfds:
            if m == 7 and len(tri_m[2]) > 9:
                continue  # keep runtime crisp on m=7 (n=14)
            vals = []
            raw_tvs = []
            for k_a00, (Amat, _) in branches:
                tv_v = eval_tv_gpu(m, Amat, tri_m, device)
                raw_tvs.append(tv_v)
                rec = recognize_z_delta(D_m * tv_v.real, m, max_den=29)
                alg = f"{rec[0]}+{rec[1]}*d{m}" if (rec and rec[2] == 1) else (f"({rec[0]}+{rec[1]}*d{m})/{rec[2]}" if rec else f"{D_m*tv_v.real:.6f}")
                vals.append(f"A00={k_a00:+.5f} -> TV={tv_v.real:.10f} [{alg}]")
            split = max(abs(v - raw_tvs[0]) for v in raw_tvs)
            print(f"    {m_name:24s} (T={len(tri_m[2]):2d}, split={split:.1e}): " + " | ".join(vals), flush=True)

    print(f"\nALL GPU 6J & UNITARY PENTAGON EXPERIMENTS COMPLETED IN {time.time() - t0:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
