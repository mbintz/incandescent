#!/usr/bin/env python3
"""
Haagerup-Izumi Frontier #1 & #2 GPU Suite (Tesla T4)
====================================================
Pushes both open frontiers of Exotic Haagerup-Izumi TQFT on GPU:

  FRONTIER #1 (Unitary Haagerup-Izumi H_m Beyond Huang-Lin m <= 15 & Toward All Odd m):
    - Exploits the newly proved D_6-symmetric 3-modulus pure-phase reduction
      (N_sym(m) = floor((m^2 + 3)/12) angles) and exact row/diagonal identity
      D_q(k) = conj(R_q(-k)).
    - Runs a 3-stage GPU funnel:
        Stage 1a: 16,384 parallel Relaxed Douglas-Rachford (RRR) phase-retrieval walkers
                  via batched torch.fft.fft / ifft.
        Stage 1b: 2,048 parallel Cosine-Annealed AdamW + Langevin basin-hopping walkers.
        Stage 2:  Batched forward-mode vmap(jacfwd) Levenberg-Marquardt polish to ~1e-15.
    - Unconditionally verifies 1,000 random cubic all-rho Pentagon equations on EVERY
      converged solution A^flat AND verifies its Kramers-Wannier 2D-DFT dual
      A^real = F_KW(A^flat) in R^{m x m} (constructing Morita-dual unitary F-symbol
      tables well past Huang-Lin's m <= 15 boundary!).

  FRONTIER #2 (Exotic Large-m Asymptotics, 28-Anyon J_{4_1}^(5) & Weeks Manifold at m=9):
    - Reconstructs the 28-anyon Z(H_5) (Delta_5 = 29) Figure-Eight Knot invariant
      J_{4_1}^(5)(X) from 22 GPU Dehn surgeries and verifies holdout hyperbolic slopes
      to ~1e-13, comparing J_{4_1}^(1), J_{4_1}^(3), J_{4_1}^(5) across m.
    - Extends closed hyperbolic 6j state-sum contractions (Weeks manifold Census[0],
      Hyp 4_1(5,1), Hyp 4_1(1,2), 4_1(3,1), Sigma(2,3,7)) to m = 9 (rk = 84, Delta_9 = 85)
      and m = 11 (rk = 124, Delta_11 = 125, comparing the standard cyclic Weil branch
      against the |H|=5 condensed branch A_00 = +0.16542365!).
"""

import gc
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
        print("[Setup] Installing 3-manifold SnapPy...", flush=True)
        subprocess.call([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "python-snappy"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "snappy"])
        for k in list(sys.modules.keys()):
            if k == "snappy" or k.startswith("snappy."):
                sys.modules.pop(k, None)
    import snappy
    assert hasattr(snappy, "Manifold")
    return snappy


# ==============================================================================
# 1. Modular Data (S^(m), T^(m)) & Exact Seifert / Surgery Helpers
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
    if p == 0 and abs(q) == 1:
        return np.array([[1, 0], [0, 1]], dtype=int)
    if abs(p) == 1 and q == 0:
        return np.array([[0, -1], [1, 0]], dtype=int)
    p0, q0 = (p, q) if (p > 0 or (p == 0 and q > 0)) else (-p, -q)

    def egcd(a, b):
        if b == 0:
            return (1, 0, a) if a >= 0 else (-1, 0, -a)
        x, y, g = egcd(b, a % b)
        return y, x - (a // b) * y, g

    a, b, g = egcd(q0, p0)
    assert g == 1
    M = np.array([[a, -b], [p0, q0]], dtype=int)
    assert M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0] == 1
    return M


# ==============================================================================
# 2. FRONTIER #1: Batched GPU D_6 Pure-Phase Unitary Solver & KW Dual Verifier
# ==============================================================================

def build_d6_orbits(m):
    visited = np.zeros((m, m), dtype=bool)
    orbits = []
    for p in range(1, m):
        for q in range(1, m):
            if p == q or visited[p, q]:
                continue
            a3_1 = [(p, q), ((q - p) % m, (-p) % m), ((-q) % m, (p - q) % m)]
            a3_2 = [((-v) % m, (-u) % m) for (u, v) in a3_1]
            pos = sorted(set(a3_1) | set(a3_2))
            neg = sorted(set((v, u) for (u, v) in pos))
            assert set(pos).isdisjoint(neg)
            for u, v in pos + neg:
                visited[u, v] = True
            orbits.append((pos, neg))
    expected = (m * m + 3) // 12 if m % 3 == 0 else (m * m - 1) // 12
    assert len(orbits) == expected
    return orbits


def verify_cubic_pentagon_cpu(m, A_mat, n_checks=1000, seed=9999):
    """Unconditionally verify n_checks random cubic all-rho Pentagon equations + unitarity!"""
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    inv_d = 1.0 / delta
    rng = np.random.default_rng(seed + m)
    max_e = 0.0
    sk = np.arange(m)
    for _ in range(n_checks):
        u, v, w, x, y = rng.integers(0, m, size=5)
        lhs = A_mat[(u - x - v) % m, (w - x - v) % m] * A_mat[(v - u - y) % m, (w - u - y) % m]
        rhs = (inv_d if (x == 0 and y == 0) else 0.0) + np.sum(
            A_mat[(-u - sk) % m, (x - u - sk) % m]
            * A_mat[(-x - y) % m, (sk + w - x - y) % m]
            * A_mat[(-sk - v) % m, (y - sk - v) % m]
        )
        err = abs(lhs - rhs)
        if err > max_e:
            max_e = err
    # Also check exact shifted-diagonal unitarity |D_{w, k}| = 1 for all w = 1..m-1!
    F = np.exp(2j * np.pi * np.outer(sk, sk) / m)
    u_err = abs(np.sum(np.diag(A_mat)) + inv_d)
    u_err = max(u_err, float(np.max(np.abs(np.abs(F @ np.diag(A_mat))[1:] - 1.0))))
    for w in range(1, m):
        u_err = max(u_err, float(np.max(np.abs(np.abs(F @ A_mat[sk, (w + sk) % m]) - 1.0))))
    return float(max(max_e, u_err))


def kramers_wannier_dual(A_flat):
    """
    Exact Kramers-Wannier 2D-DFT dual:
      A^real_{p, q} = (1 / m) * sum_{u, v in Z_m} omega_m^{p*u - q*v} A^flat_{u, v}
    Maps D_6-symmetric Fourier-flat solutions bijectively to REAL S_4-symmetric solutions!
    """
    m = A_flat.shape[0]
    s = np.arange(m)
    Fp = np.exp(2j * np.pi * np.outer(s, s) / m)
    Fm = np.exp(-2j * np.pi * np.outer(s, s) / m)
    return (Fp @ A_flat @ Fm) / float(m)


def solve_d6_unitary_gpu(m, device, dr_total=16384, dr_chunk=4096, dr_steps=900,
                         adam_batch=2048, adam_steps=900, lm_top=48, lm_iters=50, seed=2026):
    """
    3-stage GPU solver for D_6-symmetric Fourier-flat unitary Haagerup-Izumi F-symbols:
      Stage 1a: Batched Relaxed Douglas-Rachford (RRR) phase retrieval via torch.fft.fft.
      Stage 1b: Batched Cosine-Annealed AdamW + Langevin kicks on FFT convolution loss.
      Stage 2:  Exact vmap(jacfwd) Levenberg-Marquardt polish to machine precision (~1e-15).
    """
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    inv_d = 1.0 / delta
    cm = (1.0 + inv_d) / m
    beta_mod = (np.sqrt(delta) + 1.0 / np.sqrt(delta)) / m
    inv2 = (m + 1) // 2

    orbits = build_d6_orbits(m)
    n_phi = len(orbits)

    # Build dense out-of-place basis matrices [n_phi, m*m] + scatter tables for ultra-fast GEMM & vmap(jacfwd)!
    M_re_np = np.zeros((n_phi, m * m), dtype=np.float64)
    M_im_np = np.zeros((n_phi, m * m), dtype=np.float64)
    pos_flat_list, pos_orb_list = [], []
    neg_flat_list, neg_orb_list = [], []
    for k, (pos, neg) in enumerate(orbits):
        for u, v in pos:
            M_re_np[k, u * m + v] = beta_mod
            M_im_np[k, u * m + v] = beta_mod
            pos_flat_list.append(u * m + v)
            pos_orb_list.append(k)
        for u, v in neg:
            M_re_np[k, u * m + v] = beta_mod
            M_im_np[k, u * m + v] = -beta_mod
            neg_flat_list.append(u * m + v)
            neg_orb_list.append(k)

    M_re_t = torch.tensor(M_re_np, dtype=torch.float64, device=device)
    M_im_t = torch.tensor(M_im_np, dtype=torch.float64, device=device)
    pos_flat_t = torch.tensor(pos_flat_list, dtype=torch.long, device=device)
    pos_orb_t = torch.tensor(pos_orb_list, dtype=torch.long, device=device)
    neg_flat_t = torch.tensor(neg_flat_list, dtype=torch.long, device=device)
    neg_orb_t = torch.tensor(neg_orb_list, dtype=torch.long, device=device)

    A_base_np = np.zeros((m, m), dtype=np.float64)
    for p_i in range(m):
        A_base_np[p_i, 0] = A_base_np[0, p_i] = A_base_np[p_i, p_i] = -cm
    A_base_np[0, 0] = 1.0 - cm
    A_base_r = torch.tensor(A_base_np.ravel(), dtype=torch.float64, device=device)

    s_k = torch.arange(m, device=device)
    neg_k = (-s_k) % m
    q_nz = torch.arange(1, (m + 1) // 2, device=device)
    row_q_idx = (-q_nz) % m
    target_RD_t = torch.exp(
        -2j * np.pi * (q_nz.unsqueeze(1).to(torch.float64) * s_k.unsqueeze(0).to(torch.float64)) / m
    )
    carrier_np = np.ones((m, m), dtype=np.complex128) / np.sqrt(float(m))
    for r in range(1, m):
        q = (-r) % m
        carrier_np[r, :] = np.exp(-2j * np.pi * inv2 * q * np.arange(m) / m) / np.sqrt(float(m))
    carrier_t = torch.tensor(carrier_np, dtype=torch.complex128, device=device)
    row0_fixed_t = torch.ones(m, dtype=torch.complex128, device=device) / np.sqrt(float(m))
    row0_fixed_t[0] = -inv_d / np.sqrt(float(m))

    # Stage 1 runs in FP32/complex64 (32x higher throughput on Tesla T4!) to locate basins;
    # Stage 2 polishes top candidates in full FP64/complex128 to ~1e-15 machine precision!
    M_re_32 = torch.tensor(M_re_np, dtype=torch.float32, device=device)
    M_im_32 = torch.tensor(M_im_np, dtype=torch.float32, device=device)
    A_base_32 = torch.tensor(A_base_np.ravel(), dtype=torch.float32, device=device)
    carrier_32 = torch.tensor(carrier_np, dtype=torch.complex64, device=device)
    row0_fixed_32 = row0_fixed_t.to(torch.complex64)
    target_RD_32 = target_RD_t.to(torch.complex64)

    def pack_batch_32(phis_b):
        B_sz = phis_b.shape[0]
        Ar = A_base_32.unsqueeze(0) + torch.cos(phis_b) @ M_re_32
        Ai = torch.sin(phis_b) @ M_im_32
        return torch.complex(Ar, Ai).view(B_sz, m, m)

    def P_direct_32(Xb):
        B_sz = Xb.shape[0]
        Xf = Xb.reshape(B_sz, m * m)
        acc = torch.zeros((B_sz, n_phi), dtype=torch.complex64, device=device)
        acc.index_add_(1, pos_orb_t, Xf[:, pos_flat_t])
        acc.index_add_(1, neg_orb_t, torch.conj(Xf[:, neg_flat_t]))
        angs = torch.angle(acc)
        return pack_batch_32(angs), angs

    def P_fourier_32(Xb):
        W = torch.fft.ifft(Xb, dim=-1, norm="ortho")
        W_out = torch.empty_like(W)
        W_out[:, 0, :] = row0_fixed_32.unsqueeze(0)
        U = W[:, 1:, :] / carrier_32[1:, :].unsqueeze(0)
        U_sym = 0.5 * (U + U[:, :, neg_k])
        mag = torch.abs(U_sym).clamp_min(1e-7)
        W_out[:, 1:, :] = (U_sym / mag) * carrier_32[1:, :].unsqueeze(0)
        return torch.fft.fft(W_out, dim=-1, norm="ortho")

    def rd_loss_32(phis_b):
        Ab = pack_batch_32(phis_b)
        Aq = Ab[:, row_q_idx, :]
        R_mat = torch.fft.ifft(Aq, dim=-1) * float(m)
        D_mat = torch.conj(R_mat[:, :, neg_k])
        c_diff = R_mat * D_mat - target_RD_32.unsqueeze(0)
        u_diff = (R_mat.real ** 2 + R_mat.imag ** 2) - 1.0
        return torch.sum(c_diff.real ** 2 + c_diff.imag ** 2 + u_diff ** 2, dim=(1, 2))

    def pack_batch_phis(phis_b):
        B_sz = phis_b.shape[0]
        Ar = A_base_r.unsqueeze(0) + torch.cos(phis_b) @ M_re_t
        Ai = torch.sin(phis_b) @ M_im_t
        return torch.complex(Ar, Ai).view(B_sz, m, m)

    # --- Stage 1a: Massive FP32/complex64 Relaxed Douglas-Rachford (RRR) Funnel ---
    gen = torch.Generator(device=device)
    gen.manual_seed(seed + m * 13)
    cand_phis = []
    cand_losses = []

    n_dr_runs = 128 if m <= 3 else dr_total
    for start_i in range(0, n_dr_runs, dr_chunk):
        b_cur = min(dr_chunk, n_dr_runs - start_i)
        phis0 = (torch.rand((b_cur, n_phi), generator=gen, dtype=torch.float32, device=device) * 2.0 - 1.0) * float(np.pi)
        X = pack_batch_32(phis0)
        for st in range(dr_steps):
            PA, _ = P_direct_32(X)
            PB = P_fourier_32(2.0 * PA - X)
            X = X + 0.82 * (PB - PA)
            if st == dr_steps // 2 and m >= 15:
                _, ang_mid = P_direct_32(X)
                l_mid = rd_loss_32(ang_mid)
                stalled = l_mid > 0.25
                if torch.any(stalled):
                    noise = torch.randn_like(ang_mid) * 0.35
                    ang_pert = torch.where(stalled.unsqueeze(1), ang_mid + noise, ang_mid)
                    X = torch.where(stalled.view(-1, 1, 1), pack_batch_32(ang_pert), X)
        _, ang_fin = P_direct_32(X)
        l_fin = rd_loss_32(ang_fin)
        k_keep = min(lm_top, b_cur)
        vals, idxs = torch.topk(-l_fin, k_keep)
        cand_phis.append(ang_fin[idxs].detach().to(torch.float64))
        cand_losses.append((-vals).detach().to(torch.float64))
        if torch.min(l_fin).item() < 1e-3:
            break

    # --- Stage 1b: FP32 Cosine-Annealed Adam + Langevin Kicks (if best loss > 1e-3 and m >= 15) ---
    best_so_far = min(float(torch.min(cl).item()) for cl in cand_losses)
    if best_so_far > 1e-3 and m >= 15 and adam_batch > 0:
        phis_ad = (torch.rand((adam_batch, n_phi), generator=gen, dtype=torch.float32, device=device) * 2.0 - 1.0) * float(np.pi)
        phis_ad.requires_grad_(True)
        opt = torch.optim.Adam([phis_ad], lr=0.12)
        for st in range(adam_steps):
            opt.zero_grad()
            losses = rd_loss_32(phis_ad)
            torch.sum(losses).backward()
            prog = st / float(adam_steps)
            lr_cur = 0.005 + 0.115 * 0.5 * (1.0 + np.cos(np.pi * prog))
            for pg in opt.param_groups:
                pg["lr"] = lr_cur
            opt.step()
            if prog < 0.55 and (st % 75 == 74):
                with torch.no_grad():
                    bad = losses > 0.3
                    phis_ad.add_(torch.randn_like(phis_ad) * 0.28 * (1.0 - prog) * bad.unsqueeze(1))
        with torch.no_grad():
            l_ad = rd_loss_32(phis_ad)
            k_keep = min(lm_top, adam_batch)
            vals, idxs = torch.topk(-l_ad, k_keep)
            cand_phis.append(phis_ad.detach()[idxs].to(torch.float64))
            cand_losses.append((-vals).detach().to(torch.float64))

    all_cands = torch.cat(cand_phis, dim=0)
    all_losses = torch.cat(cand_losses, dim=0)
    _, top_idx = torch.topk(-all_losses, min(lm_top, all_cands.shape[0]))
    phis_lm = all_cands[top_idx].clone()
    B_lm = phis_lm.shape[0]

    # --- Stage 2: Exact Batched vmap(jacfwd) Levenberg-Marquardt Polish ---
    # Explicit DFT matrix for jacfwd compatibility!
    ang_dft = 2.0 * np.pi * torch.outer(s_k, s_k).to(torch.float64) / m
    F_cos = torch.cos(ang_dft)
    F_sin = torch.sin(ang_dft)

    def res_single(phi_vec):
        Ar = A_base_r + torch.cos(phi_vec) @ M_re_t
        Ai = torch.sin(phi_vec) @ M_im_t
        Am_r = Ar.view(m, m)[row_q_idx, :]  # [half_m, m]
        Am_i = Ai.view(m, m)[row_q_idx, :]
        # R_mat = Am @ (F_cos + i F_sin)
        Rr = Am_r @ F_cos - Am_i @ F_sin
        Ri = Am_r @ F_sin + Am_i @ F_cos
        Dr = Rr[:, neg_k]
        Di = -Ri[:, neg_k]
        pr = Rr * Dr - Ri * Di - target_RD_t.real
        pi = Rr * Di + Ri * Dr - target_RD_t.imag
        ur = Rr * Rr + Ri * Ri - 1.0
        return torch.cat([pr.reshape(-1), pi.reshape(-1), ur.reshape(-1)])

    v_chunk = 16 if n_phi <= 45 else 4
    batched_res = torch.func.vmap(res_single, chunk_size=v_chunk)
    batched_jac = torch.func.vmap(torch.func.jacfwd(res_single), chunk_size=v_chunk)

    lam_vec = torch.full((B_lm,), 1e-3, dtype=torch.float64, device=device)
    eye_p = torch.eye(n_phi, dtype=torch.float64)  # on CPU for MAGMA-safe solve!
    R_cur = batched_res(phis_lm)
    c_cur = torch.sum(R_cur * R_cur, dim=1)

    for it_lm in range(lm_iters):
        if torch.min(torch.max(torch.abs(R_cur), dim=1).values).item() < 1e-14:
            break
        if it_lm == 15 and torch.min(c_cur).item() > 0.05:
            break
        J = batched_jac(phis_lm)  # [B_lm, M_eq, P]
        JT = J.transpose(1, 2)
        JTJ_cpu = (JT @ J).cpu()
        JTr_cpu = (JT @ R_cur.unsqueeze(-1)).squeeze(-1).cpu()
        lam_cpu = lam_vec.cpu().view(-1, 1, 1)
        step = torch.linalg.solve(JTJ_cpu + lam_cpu * eye_p.unsqueeze(0), -JTr_cpu).to(device)
        cand = phis_lm + step
        R_new = batched_res(cand)
        c_new = torch.sum(R_new * R_new, dim=1)
        accept = c_new < c_cur
        phis_lm = torch.where(accept.unsqueeze(1), cand, phis_lm)
        R_cur = torch.where(accept.unsqueeze(1), R_new, R_cur)
        c_cur = torch.where(accept, c_new, c_cur)
        lam_vec = torch.where(accept, (lam_vec * 0.3).clamp_min(1e-15), (lam_vec * 5.0).clamp_max(1e5))

    max_errs = torch.max(torch.abs(R_cur), dim=1).values.cpu().numpy()
    A_batch = pack_batch_phis(phis_lm).cpu().numpy()
    del phis_lm, R_cur, all_cands
    if device.type == "cuda":
        torch.cuda.empty_cache()

    distinct_sols = []
    for idx in np.argsort(max_errs):
        if max_errs[idx] < 1e-11:
            A_cand = A_batch[idx]
            # Deduplicate up to Frobenius distance 1e-5
            if not any(np.linalg.norm(A_cand - s[0]) < 1e-5 for s in distinct_sols):
                pent_err = verify_cubic_pentagon_cpu(m, A_cand, n_checks=1000)
                if pent_err < 1e-11:
                    distinct_sols.append((A_cand, float(max_errs[idx]), pent_err))
    return n_phi, distinct_sols, float(np.min(max_errs))


# Also build the exact |H|=5 Aut(Z_11)-equivariant solver at m=11 to compare BOTH centers at Delta_11 = 125!
def solve_m11_aut5_branch_cpu():
    m = 11
    H = [1, 3, 9, 5, 4]  # order-5 subgroup of (Z/11Z)^x!
    visited = np.zeros((m, m), dtype=bool)
    basis = []
    for p in range(m):
        for q in range(m):
            if visited[p, q]:
                continue
            pos = set()
            for lam in H:
                lp, lq = (lam * p) % m, (lam * q) % m
                pos.add((lp, lq))
                pos.add(((lq - lp) % m, (-lp) % m))
                pos.add(((-lq) % m, (lp - lq) % m))
            neg = set((v, u) for (u, v) in pos)
            for u, v in pos | neg:
                visited[u, v] = True
            if pos == neg:
                M = np.zeros((m, m), dtype=complex)
                for u, v in pos:
                    M[u, v] = 1.0
                basis.append(M.ravel())
            else:
                Mr = np.zeros((m, m), dtype=complex)
                Mi = np.zeros((m, m), dtype=complex)
                for u, v in pos:
                    Mr[u, v] = 1.0; Mi[u, v] = 1.0j
                for u, v in neg:
                    Mr[u, v] = 1.0; Mi[u, v] = -1.0j
                basis.extend([Mr.ravel(), Mi.ravel()])
    B_np = np.array(basis, dtype=complex)
    n_par = B_np.shape[0]
    delta = (11.0 + np.sqrt(125.0)) / 2.0
    inv_d = 1.0 / delta
    s = np.arange(m)
    F = np.exp(2j * np.pi * np.outer(s, s) / m)
    rng = np.random.default_rng(53)
    tuples = [tuple(rng.integers(0, m, size=5)) for _ in range(180)]

    def eval_fn(th):
        Af = th @ B_np
        Am = Af.reshape(m, m)
        p_diff = []
        for u, v, w, x, y in tuples:
            lhs = Am[(u - x - v) % m, (w - x - v) % m] * Am[(v - u - y) % m, (w - u - y) % m]
            rhs = (inv_d if (x == 0 and y == 0) else 0.0) + np.sum(
                Am[(-u - s) % m, (x - u - s) % m] * Am[(-x - y) % m, (s + w - x - y) % m] * Am[(-s - v) % m, (y - s - v) % m]
            )
            p_diff.append(lhs - rhs)
        p_arr = np.array(p_diff)
        dv = np.diag(Am).real
        tr_r = np.array([np.sum(dv) + inv_d])
        u0_r = np.abs(F @ dv)[1:] ** 2 - 1.0
        uw_r = np.concatenate([np.abs(F @ Am[s, (w + s) % m]) ** 2 - 1.0 for w in [1, 2]])
        return np.concatenate([p_arr.real, p_arr.imag, tr_r, u0_r, uw_r])

    for tr in range(30):
        th = rng.normal(scale=0.15, size=n_par)
        lam = 1e-2
        r = eval_fn(th)
        c0 = np.dot(r, r)
        for _ in range(60):
            if np.max(np.abs(r)) < 1e-14:
                break
            eps = 1e-8
            J = np.column_stack([(eval_fn(th + eps * np.eye(1, n_par, j).ravel()) - r) / eps for j in range(n_par)])
            step = np.linalg.solve(J.T @ J + lam * np.eye(n_par), -J.T @ r)
            rn = eval_fn(th + step)
            if np.dot(rn, rn) < c0:
                th += step; r = rn; c0 = np.dot(r, r); lam = max(lam * 0.3, 1e-15)
            else:
                lam = min(lam * 5.0, 1e4)
        if np.max(np.abs(r)) < 1e-12:
            Am = (th @ B_np).reshape(m, m)
            tr_anti = np.sum([Am[p, (-p) % m] for p in range(m)]).real
            if abs(tr_anti - (-2.0)) < 1e-6:
                return Am, verify_cubic_pentagon_cpu(m, Am, n_checks=1000)
    raise RuntimeError("Failed to find m=11 Aut5 branch")


# ==============================================================================
# 3. SnapPy Triangulation Parser & GPU Turaev-Viro State-Sum Engine (Frontier #2)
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
        assert s1 * s2 == -1
        for a in range(3):
            vunion((t1, u[a]), (t2, v[a]))
            for b in range(3):
                if a != b:
                    eunion((t1, u[a], u[b]), (t2, v[a], v[b]))

    V = len(set(vfind((t, v)) for t in range(n_tet) for v in range(4)))
    canon_edges = []
    dir_map = {}
    for t in range(n_tet):
        for i in range(4):
            for j in range(i + 1, 4):
                r_fwd = efind((t, i, j))
                r_rev = efind((t, j, i))
                assert r_fwd != r_rev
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
    assert E == n_tet + V
    return V, E, tet_orient, dir_map


def parse_snappy_triangulation(snap_tri):
    tmp_path = "/tmp/_agy_frontier_snap.tri"
    snap_tri.save(tmp_path)
    with open(tmp_path, "r") as fh:
        lines = [ln.strip() for ln in fh if ln.strip() and not ln.strip().startswith("#")]
    n_tet = snap_tri.num_tetrahedra()
    blocks = []
    i = 0
    while i + 1 < len(lines) and len(blocks) < n_tet:
        toks_a, toks_b = lines[i].split(), lines[i + 1].split()
        if len(toks_a) == 4 and len(toks_b) == 4:
            try:
                nbrs = [int(x) for x in toks_a]
                if all(0 <= nb < n_tet for nb in nbrs) and all(sorted(p) == ["0", "1", "2", "3"] for p in toks_b):
                    blocks.append((nbrs, [[int(ch) for ch in p] for p in toks_b]))
                    i += 2
                    continue
            except ValueError:
                pass
        i += 1
    assert len(blocks) == n_tet

    fwd_ok = True
    for t in range(n_tet):
        for f in range(4):
            t2, perm = blocks[t][0][f], blocks[t][1][f]
            f2 = perm[f]
            if blocks[t2][0][f2] != t or any(blocks[t2][1][f2][perm[v]] != v for v in range(4)):
                fwd_ok = False
                break
    if not fwd_ok:
        for t in range(n_tet):
            for f in range(4):
                p = blocks[t][1][f]
                inv_p = [0] * 4
                for iv, vv in enumerate(p):
                    inv_p[vv] = iv
                blocks[t][1][f] = inv_p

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
                t2, perm = blocks[t][0][f], blocks[t][1][f]
                req = -tet_orient[t] * perm_sign(perm)
                if tet_orient[t2] == 0:
                    tet_orient[t2] = req
                    stack.append(t2)
                else:
                    assert tet_orient[t2] == req

    seen_faces, face_gluings = set(), []
    for t in range(n_tet):
        for f in range(4):
            if (t, f) in seen_faces:
                continue
            t2, perm = blocks[t][0][f], blocks[t][1][f]
            f2 = perm[f]
            seen_faces.add((t, f))
            seen_faces.add((t2, f2))
            u_verts = tuple(v for v in range(4) if v != f)
            v_verts = tuple(perm[v] for v in u_verts)
            face_gluings.append(((t, u_verts), (t2, v_verts)))
    return build_triangulation(n_tet, tet_orient, face_gluings)


def get_closed_snappy_tri(snappy, spec, simplify=True):
    def make_one(do_rand=False):
        if isinstance(spec, tuple):
            name, p, q = spec
            M = snappy.Manifold(name)
            M.dehn_fill((p, q))
            N = M.filled_triangulation()
        else:
            N = spec.filled_triangulation() if hasattr(spec, "num_cusps") and spec.num_cusps() > 0 else snappy.Triangulation(spec)
        if simplify:
            if do_rand:
                N.randomize()
            N.simplify()
        return N

    best_N = make_one(False)
    if simplify and best_N.num_tetrahedra() > 10:
        for _ in range(6):
            cand_N = make_one(True)
            if cand_N.num_tetrahedra() < best_N.num_tetrahedra():
                best_N = cand_N
            if best_N.num_tetrahedra() <= 10:
                break
    return parse_snappy_triangulation(best_N)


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

    # Vectorized construction over the (rho^6) block + sparse invertible blocks for fast m=9, 11!
    G = np.zeros((n, n, n, n, n, n), dtype=np.complex128)
    # 1) All-rho block [m:, m:, m:, m:, m:, m:]:
    idx = np.arange(m)
    ax, by, cz, dw, eu, fv = np.meshgrid(idx, idx, idx, idx, idx, idx, indexing="ij")
    p_grid = (ax + cz - eu - fv) % m
    q_grid = (by + dw - eu - fv) % m
    G[m:, m:, m:, m:, m:, m:] = A_mat[p_grid, q_grid] / delta

    # 2) Remaining blocks where at least one of (a,b,c,d,e,f) < m (O(m^4) nonzero entries -> < 0.05s at m=11!)
    for a in range(n):
        for b in range(n):
            e_cands = [(a + b) % m] if (a < m and b < m) else (
                [m + ((a + b - m) % m)] if (a < m and b >= m) else (
                    [m + ((a - m - b) % m)] if (a >= m and b < m) else ([(a - b) % m] + list(range(m, n)))
                )
            )
            for e in e_cands:
                for c in range(n):
                    if a >= m and b >= m and c >= m and e >= m:
                        # Only need d < m or f < m here (all-rho already filled!)
                        d_cands = [(e - c) % m]
                        for d in d_cands:
                            f_cands = [m + ((b - m + c - m) % m)] if False else ([(b - c) % m] + list(range(m, n)))
                            for f in f_cands:
                                if adm(a, f, d):
                                    vf = 1.0
                                    G[a, b, c, d, e, f] = vf / np.sqrt(dims[e] * dims[f])
                        # Also d >= m, f < m:
                        f = (b - c) % m
                        for d in range(m, n):
                            if adm(a, f, d):
                                G[a, b, c, d, e, f] = inv_sd / np.sqrt(dims[e] * dims[f])
                        continue
                    d_cands = [(e + c) % m] if (e < m and c < m) else (
                        [m + ((e + c - m) % m)] if (e < m and c >= m) else (
                            [m + ((e - m - c) % m)] if (e >= m and c < m) else ([(e - c) % m] + list(range(m, n)))
                        )
                    )
                    f_cands = [(b + c) % m] if (b < m and c < m) else (
                        [m + ((b + c - m) % m)] if (b < m and c >= m) else (
                            [m + ((b - m - c) % m)] if (b >= m and c < m) else ([(b - c) % m] + list(range(m, n)))
                        )
                    )
                    for d in d_cands:
                        for f in f_cands:
                            if not adm(a, f, d):
                                continue
                            if a < m or b < m or c < m or d < m:
                                vf = 1.0
                            elif e < m and f < m:
                                vf = inv_d
                            else:
                                vf = inv_sd
                            G[a, b, c, d, e, f] = vf / np.sqrt(dims[e] * dims[f])
    return delta, dims, dual, G


def _contract_along_path_gpu(expr, tensors, path):
    in_str, out_str = expr.split("->")
    subs = in_str.split(",")
    ops = list(tensors)
    for step in path[1:]:
        idxs = sorted(step, reverse=True)
        step_ops = [ops.pop(idx_k) for idx_k in idxs][::-1]
        step_subs = [subs.pop(idx_k) for idx_k in idxs][::-1]
        rem_chars = set(out_str)
        for s in subs:
            rem_chars.update(s)
        keep = ""
        for ch in "".join(step_subs):
            if ch in rem_chars and ch not in keep:
                keep += ch
        new_op = torch.einsum(f"{','.join(step_subs)}->{keep}", *step_ops)
        ops.append(new_op)
        subs.append(keep)
    if subs[0] != out_str:
        return torch.einsum(f"{subs[0]}->{out_str}", ops[0])
    return ops[0]


def eval_tv_gpu(m, A_mat, tri, device, G_cache=None, max_elem=8_000_000):
    V, E, tet_orient, dir_map = tri
    if G_cache is None:
        delta, dims, dual, G_np = build_G_tensor(m, A_mat)
    else:
        delta, dims, dual, G_np = G_cache
    D_sq = m * (1.0 + delta * delta)
    n = 2 * m
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    local_pairs = [(0, 1), (1, 2), (2, 3), (0, 3), (0, 2), (1, 3)]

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

    used_edge = set()
    for idx_t, uniq_e in enumerate(tet_subs):
        for axis_i, eid in enumerate(uniq_e):
            if eid not in used_edge:
                used_edge.add(eid)
                shape = [1] * len(uniq_e)
                shape[axis_i] = n
                tet_tensors_np[idx_t] = tet_tensors_np[idx_t] * dims.reshape(shape)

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

    k_s = len(sliced_edges)
    total_combos = n ** k_s
    grids = np.meshgrid(*([np.arange(n)] * k_s), indexing="ij")
    combos = np.stack([g.ravel() for g in grids], axis=1)
    sliced_pos = {eid: pos for pos, eid in enumerate(sliced_edges)}

    # Choose largest safe batch chunk so B_chunk * peak_unsliced <= 16M elements (~256 MB VRAM)!
    rem_subs_0 = ["".join(letters[e] for e in ue if e not in sliced_pos) for ue in tet_subs]
    _, single_peak = path_max_elems(",".join(rem_subs_0) + "->", [[n] * len(s) for s in rem_subs_0])
    B_chunk = int(min(total_combos, max(16, min(256, 16_000_000 // max(1, single_peak)))))

    batch_char = "Z"
    rem_subs_batch = []
    dummy_batch = []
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
        chunk = combos_gpu[start:start + B_chunk]
        b_cur = chunk.shape[0]
        ops_chunk = []
        for idx_t, ue in enumerate(tet_subs):
            T_cur = tet_gpu[idx_t]
            sl_axes = [ax for ax, e in enumerate(ue) if e in sliced_pos]
            if not sl_axes:
                ops_chunk.append(T_cur)
            else:
                rem_axes = [ax for ax, e in enumerate(ue) if e not in sliced_pos]
                perm_T = T_cur.permute(*(sl_axes + rem_axes))
                idx_cols = [chunk[:, sliced_pos[ue[ax]]] for ax in sl_axes]
                ops_chunk.append(perm_T[tuple(idx_cols)])
        if b_cur < B_chunk:
            d_tail = [np.broadcast_to(0.0, op.shape) for op in ops_chunk]
            path_cur = np.einsum_path(expr_b, *d_tail, optimize="greedy")[0]
            res_vec = _contract_along_path_gpu(expr_b, ops_chunk, path_cur)
        else:
            res_vec = _contract_along_path_gpu(expr_b, ops_chunk, path_b)
        acc += complex(torch.sum(res_vec).item())
    del tet_gpu, combos_gpu
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return acc / (D_sq ** V)


def decompose_asymptotic(val, m):
    """
    Recognize D_m * val = a + b * delta_m (with small denominator k if needed),
    and rewrite val = q_dih / m + q_weil * delta_m^{-1} + r_vac / D_m!
    """
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    D_m = m * np.sqrt(float(Delta)) * delta
    y = D_m * val
    for k in [1, 2, 3, 5, 13, 17, 29]:
        ky = k * y
        b_arr = np.arange(-4000, 4001)
        a_arr = np.rint(ky - b_arr * delta)
        errs = np.abs((a_arr + b_arr * delta) / k - y)
        idx = int(np.argmin(errs))
        if errs[idx] < 1e-8:
            a, b = int(a_arr[idx]), int(b_arr[idx])
            g = gcd(gcd(abs(a), abs(b)), k)
            a, b, k = a // g, b // g, k // g
            # When k == 1, D_m = m^2 * delta + 2*m and D_m * delta^{-1} = 2*m*delta - m^2!
            # Solve q_dih * (m*delta + 2) + q_weil * (2*m*delta - m^2) + r_vac = a + b * delta:
            # => m * (q_dih + 2 * q_weil) == b!
            if k == 1 and b % m == 0:
                bm = b // m
                # Pick q_weil closest to 0 such that r_vac = a - 2*q_dih + m^2*q_weil is tiny!
                best_split = None
                for qw in range(-20, 21):
                    qd = bm - 2 * qw
                    rv = a - 2 * qd + m * m * qw
                    score = abs(rv) + 10 * abs(qw)
                    if best_split is None or score < best_split[0]:
                        best_split = (score, qd, qw, rv)
                _, qd, qw, rv = best_split
                return f"D_{m}*TV = {a} + {b}*d_{m}  ==>  TV = {qd}/{m} + ({qw})*d_{m}^-1 + ({rv})/D_{m}"
            return f"D_{m}*TV = ({a} + {b}*d_{m})/{k}"
    return f"D_{m}*TV = {y:.8f}"


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("=== HAAGERUP-IZUMI FRONTIER #1 & #2 GPU SUITE ===", flush=True)
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB", flush=True)
    snappy = ensure_snappy()
    print(f"SnapPy {snappy.__version__} ready ({time.time() - t0:.1f}s)\n", flush=True)

    # --------------------------------------------------------------------------
    # EXPERIMENT 1 (FRONTIER #1): Batched GPU Unitary HI Solver & KW Dual Table
    # --------------------------------------------------------------------------
    print("=== [FRONTIER #1] Batched GPU D_6 Pure-Phase Unitary Solver & Kramers-Wannier Dual Verification ===", flush=True)
    m_targets = [3, 5, 7, 9, 11, 13, 15, 17, 19, 21]
    solved_bank = {}

    for m in m_targets:
        tm = time.time()
        if m <= 13:
            dr_tot, dr_chk, dr_st, ad_b, lm_k = 4096, 4096, 600, 0, 24
        else:
            dr_tot, dr_chk, dr_st, ad_b, lm_k = 49152, 16384, 1100, 8192, 32

        n_phi, sols, best_res = solve_d6_unitary_gpu(
            m, device, dr_total=dr_tot, dr_chunk=dr_chk, dr_steps=dr_st,
            adam_batch=ad_b, adam_steps=1000, lm_top=lm_k
        )
        dt = time.time() - tm
        if sols:
            A_flat, opt_err, pent_flat = sols[0]
            A_real = kramers_wannier_dual(A_flat)
            im_real = float(np.max(np.abs(A_real.imag)))
            pent_real = verify_cubic_pentagon_cpu(m, A_real.real, n_checks=1000, seed=7777)
            tr_anti_f = float(np.sum([A_flat[p, (-p) % m] for p in range(m)]).real)
            tr_anti_r = float(np.sum([A_real.real[p, (-p) % m] for p in range(m)]))
            solved_bank[m] = (A_flat, A_real.real)
            marker = " [BEYOND HUANG-LIN m<=15!]" if m > 15 else ""
            if m > 43:
                marker = " [BEYOND GSY m<=43!!]"
            print(f"  m={m:2d} (n_phi={n_phi:3d}) [{dt:5.1f}s]: SOLVED ({len(sols)} sol){marker} | "
                  f"pent_flat={pent_flat:.2e} | KW_dual Im={im_real:.1e}, pent_real={pent_real:.2e} | "
                  f"A00_real={A_real[0,0].real:+.8f} | Tr_anti={tr_anti_f:+.8f} / {tr_anti_r:+.8f}", flush=True)
        else:
            print(f"  m={m:2d} (n_phi={n_phi:3d}) [{dt:5.1f}s]: best_RD_res={best_res:.3e} (no exact hit in budget)", flush=True)

    # --------------------------------------------------------------------------
    # EXPERIMENT 2 (FRONTIER #2A): 28-Anyon Z(H_5) Figure-Eight Knot Vector J_{4_1}^(5)(X)
    # --------------------------------------------------------------------------
    print("\n=== [FRONTIER #2A] 28-Anyon Z(H_5) (Delta_5=29) Figure-Eight Knot Vector J_{4_1}^(5)(X) ===", flush=True)
    A5_flat = solved_bank[5][0]
    G5_cache = build_G_tensor(5, A5_flat)
    _, delta5, D5, names5, S5, T5 = build_haagerup_izumi_modular(5)

    slopes_5 = [
        (1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1),
        (7, 1), (8, 1), (9, 1), (10, 1), (11, 1), (12, 1), (13, 1),
        (1, 2), (3, 2), (5, 2), (7, 2), (1, 3), (2, 3), (4, 3),
    ]
    rows_5, vals_5 = [], []
    for p, q in slopes_5:
        tri = get_closed_snappy_tri(snappy, ("4_1", p, q), simplify=True)
        tv5 = eval_tv_gpu(5, A5_flat, tri, device, G_cache=G5_cache).real
        vals_5.append(tv5)
        M_pq = dehn_gluing_matrix(p, q)
        rows_5.append(rho_sl2z(S5, T5, M_pq)[0, :])
        if (p, q) in [(1, 0), (0, 1), (1, 1), (3, 1), (5, 1), (7, 1), (1, 2), (5, 2)]:
            print(f"  4_1({p:2d},{q:d}) [T={len(tri[2]):2d}]: TV_H5 = {tv5:.12f} | {decompose_asymptotic(tv5, 5)}", flush=True)

    # Symmetry constraints on 0-framed amphicheiral knot J_{4_1}^(5)(X) in Z(H_5):
    #   1) J(1) == 1 (exact normalization of 0-framed knot invariant: psi_merid[0] = 1/D5 => (S5 @ psi_long)[0] = 1/D5, already in (1,0)!)
    #   2) PSL(2, Z) only probesgk = g*k mod 5 on sig_{g,k} AND Morita/Aut symmetries equate:
    #        pi_1 == pi_2 == sig_{1,0} == sig_{2,0} (all four bosonic condensates L_1, L_5!)
    #        and for each nonzero product u = g*k mod 5 in {1,2,3,4}, sig_{1,u} == sig_{2, 3*u mod 5}!
    #        Moreover amphicheirality J_K(X) in R with conj/mirror equates u <-> -u mod 5 (i.e. gk in {1,4} equal, {2,3} equal)!
    # Let's impose ONLY the exact PSL(2,Z)-invisible gauge ties (pi_1=pi_2=sig_{1,0}=sig_{2,0}, and sig_{1,u}=sig_{2,3u%5} for u=1..4)
    # and check the condition number & out-of-sample holdout prediction on 3 brand-new hyperbolic slopes!
    tie_rows = []
    # Indices in m=5 (rk=28): 0:'1', 1:'eps', 2:'pi_1', 3:'pi_2', 4..8:'sig_1_0..4', 9..13:'sig_2_0..4', 14..27:'mu_1..14'
    for j_same in [3, 4, 9]:
        r_tie = np.zeros(28, dtype=complex); r_tie[2] = 1.0; r_tie[j_same] = -1.0
        tie_rows.append(r_tie @ S5)  # since J_K = D5 * S5 @ psi_long!
    for u in [1, 2, 3, 4]:
        idx1 = 4 + u
        idx2 = 9 + ((3 * u) % 5)
        r_tie = np.zeros(28, dtype=complex); r_tie[idx1] = 1.0; r_tie[idx2] = -1.0
        tie_rows.append(r_tie @ S5)
    # Note: on mu_1..14, T_5 has twists exp(4j*pi*r^2/29); since 29 is prime, all 14 values r^2 mod 29 (r=1..14) are DISTINCT!!
    # Check if 22 slopes + 7 ties is STILL rank-deficient or full rank 28! Add more coprime slopes mod 29 in pure (S5, T5)?
    # Wait: we need GPU values for slopes mod 29! We have 22 slopes; with 7 ties that's 29 equations for 28 unknowns!
    # Let's add 4 more quick slopes (15,1), (16,1), (17,1), (9,2) so we have 26 GPU slopes + 7 ties = 33 eqs for 28 unknowns!
    for p, q in [(15, 1), (16, 1), (17, 1), (9, 2)]:
        tri = get_closed_snappy_tri(snappy, ("4_1", p, q), simplify=True)
        vals_5.append(eval_tv_gpu(5, A5_flat, tri, device, G_cache=G5_cache).real)
        rows_5.append(rho_sl2z(S5, T5, dehn_gluing_matrix(p, q))[0, :])

    G5_aug = np.vstack([np.array(rows_5, dtype=complex), np.array(tie_rows, dtype=complex)])
    y5_aug = np.concatenate([np.array(vals_5, dtype=complex), np.zeros(len(tie_rows), dtype=complex)])
    psi5_long, _, rk5, svals5 = np.linalg.lstsq(G5_aug, y5_aug, rcond=1e-11)
    J5_41 = D5 * (S5 @ psi5_long)
    print(f"\n  [Reconstructed 28-Anyon Z(H_5) Figure-Eight Knot Vector (lstsq rank={rk5}/28, min_sv={svals5[-1]:.2e})]:", flush=True)
    for idx_x in [0, 1, 2, 4, 5, 6] + list(range(14, 28)):
        print(f"    {names5[idx_x]:9s}: {J5_41[idx_x].real:+.14f} {J5_41[idx_x].imag:+.2e}i", flush=True)

    holdout_5_err = 0.0
    for p, q in [(14, 1), (11, 2), (5, 3)]:
        tri_h = get_closed_snappy_tri(snappy, ("4_1", p, q), simplify=True)
        tv_true = eval_tv_gpu(5, A5_flat, tri_h, device, G_cache=G5_cache).real
        tv_pred = (rho_sl2z(S5, T5, dehn_gluing_matrix(p, q))[0, :] @ psi5_long).real
        err_h = abs(tv_true - tv_pred)
        holdout_5_err = max(holdout_5_err, err_h)
        print(f"  Holdout 4_1({p:2d},{q:d}): TV_true={tv_true:.14f} vs Formula={tv_pred:.14f} (err={err_h:.2e})", flush=True)
    assert holdout_5_err < 1e-12
    del G5_cache
    gc.collect()

    # --------------------------------------------------------------------------
    # EXPERIMENT 3 (FRONTIER #2B): Hyperbolic Large-m Asymptotics at m = 9 & m = 11!
    # --------------------------------------------------------------------------
    print("\n=== [FRONTIER #2B] Closed Hyperbolic Asymptotics at m = 9 (rk=84, Delta=85) & m = 11 (rk=124, Delta=125) ===", flush=True)
    A9_flat = solved_bank[9][0]
    G9_cache = build_G_tensor(9, A9_flat)

    mfds_m9 = [
        ("Lens L(5,2)",     build_triangulation(1, [+1], [((0, (1, 2, 3)), (0, (0, 1, 2))), ((0, (0, 2, 3)), (0, (3, 0, 1)))])),
        ("Lens L(5,1)",     get_closed_snappy_tri(snappy, ("m003", 1, 0), simplify=True)),
        ("Sigma(2,3,7)",    get_closed_snappy_tri(snappy, ("4_1", 1, 1), simplify=True)),
        ("4_1(3,1) [H1=Z3]", get_closed_snappy_tri(snappy, ("4_1", 3, 1), simplify=True)),
        ("Hyp 4_1(5,1)",    get_closed_snappy_tri(snappy, ("4_1", 5, 1), simplify=True)),
        ("Hyp 4_1(1,2)",    get_closed_snappy_tri(snappy, ("4_1", 1, 2), simplify=True)),
        ("Weeks Census[0]", get_closed_snappy_tri(snappy, snappy.OrientableClosedCensus[0], simplify=True)),
    ]
    print("  --- m = 9 (n=18 simple objects, rk(Z(H_9))=84, Delta_9 = 85 = 5 x 17) ---", flush=True)
    for m_name, tri_m in mfds_m9:
        t_c = time.time()
        tv9 = eval_tv_gpu(9, A9_flat, tri_m, device, G_cache=G9_cache)
        print(f"    {m_name:18s} [T={len(tri_m[2]):2d}, {time.time()-t_c:4.1f}s]: TV_H9 = {tv9.real:+.15f} (im={tv9.imag:.1e})", flush=True)

    del G9_cache
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()

    print("\n  --- m = 11 (n=22 simple objects, rk=124, Non-Squarefree Delta_11 = 125 = 5^3): Cyclic vs Aut5 Condensed Center! ---", flush=True)
    A11_univ = solved_bank[11][0]
    A11_aut5, pent_aut5 = solve_m11_aut5_branch_cpu()
    print(f"    [m=11 Aut5 branch A00={A11_aut5[0,0].real:+.8f} verified on 1000 cubic Pentagon eqs: max_err={pent_aut5:.2e}]", flush=True)

    # Evaluate one G11 tensor at a time on compact triangulations (T <= 3) so peak CPU RAM stays < 4.5 GB!
    mfds_m11 = [
        ("Lens L(5,2) [T=1]", build_triangulation(1, [+1], [((0, (1, 2, 3)), (0, (0, 1, 2))), ((0, (0, 2, 3)), (0, (3, 0, 1)))])),
        ("Lens L(5,1) [T=3]", get_closed_snappy_tri(snappy, ("m003", 1, 0), simplify=True)),
        ("m003(-2,1)  [T=2]", get_closed_snappy_tri(snappy, ("m003", -2, 1), simplify=True)),
    ]
    G11_univ = build_G_tensor(11, A11_univ)
    vals_u11 = [eval_tv_gpu(11, A11_univ, tri_m, device, G_cache=G11_univ).real for _, tri_m in mfds_m11]
    del G11_univ
    gc.collect()

    G11_aut5 = build_G_tensor(11, A11_aut5)
    vals_a11 = [eval_tv_gpu(11, A11_aut5, tri_m, device, G_cache=G11_aut5).real for _, tri_m in mfds_m11]
    del G11_aut5
    gc.collect()

    for (m_name, _), tv_u, tv_a in zip(mfds_m11, vals_u11, vals_a11):
        print(f"    {m_name:18s}:\n"
              f"      Univ (Tr_anti=(1-sqrt5)/2): TV={tv_u:+.14f} | {decompose_asymptotic(tv_u, 11)}\n"
              f"      Aut5 (Tr_anti=-2):          TV={tv_a:+.14f} | {decompose_asymptotic(tv_a, 11)} | SPLIT={abs(tv_u - tv_a):.3e}", flush=True)

    print(f"\nALL FRONTIER #1 & #2 GPU EXPERIMENTS COMPLETED IN {time.time() - t0:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
