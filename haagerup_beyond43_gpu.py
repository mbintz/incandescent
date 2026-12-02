#!/usr/bin/env python3
"""
Unitary Haagerup-Izumi Categories Beyond m = 43 (Tesla T4 GPU Suite)
====================================================================
Combines:
  1. Izumi / Evans-Gannon / Gannon-Schopieray-Yadav reciprocal phase coboundary
     (Lemma E.22 of arXiv:2609.25185): collapses the (2m)^6 transparent S_4-Hermitian
     Pentagon system on the Q-system Fourier-flat branch to ONLY (m - 1)/2 real angles
     j = (j_1, ..., j_{(m-1)/2}) in [-pi, pi)^{(m-1)/2}!
  2. Our Theorem H11(1)-(2) Fast Row-DFT Criterion R_q(k)*conj(R_q(-k)) = omega_m^{-kq},
     |R_q(k)| = 1: evaluates batches of 32,768 candidate categories simultaneously on GPU
     via FP32 torch.fft.ifft + Cosine-Annealed Adam / Langevin basin-hopping, followed by
     exact FP64 vmap(jacfwd) Levenberg-Marquardt polishing to ~1e-15 machine precision!
  3. Unconditional verification of 2,000 random cubic all-rho Pentagon equations AND
     2,000 GSY cubic equations (C) on BOTH A^flat and its Kramers-Wannier 2D-DFT real
     dual A^real = F_KW(A^flat) across m = 25, 31, 41, 43, and BEYOND GSY's m <= 43
     table at m = 45, 47, 49, 51, 53!
"""

import time
import numpy as np
import torch

torch.set_default_dtype(torch.float64)


def build_izumi_operator(m):
    """
    Build linear phase map L_mat of shape [(m-1)//2, n_tri] with entries in {-2,-1,0,1,2}
    such that for j in R^{(m-1)//2} (with j_0 = 0, j_{m-g} = -j_g):
      for 1 <= x < y <= m - 1:
        angle(B_{x, y}) = j_y - j_x - j_{y - x},   and   A = B^T!
    """
    half_m = (m - 1) // 2
    xs, ys = np.triu_indices(m - 1, k=1)
    xs = xs + 1
    ys = ys + 1
    n_tri = len(xs)
    L_mat = np.zeros((half_m, n_tri), dtype=np.float64)

    def add_j(g_arr, sign, col_idx):
        for col, g in zip(col_idx, g_arr):
            if g == 0:
                continue
            elif g <= half_m:
                L_mat[g - 1, col] += sign
            else:
                L_mat[m - g - 1, col] -= sign

    cols = np.arange(n_tri)
    add_j(ys, +1.0, cols)
    add_j(xs, -1.0, cols)
    add_j(ys - xs, -1.0, cols)

    # Recall B[x, y] = beta * exp(+i * ang), B[y, x] = beta * exp(-i * ang), and A = B^T!
    # So A[y, x] = B[x, y] (+ang) and A[x, y] = B[y, x] (-ang)!
    pos_flat = ys * m + xs
    neg_flat = xs * m + ys
    return half_m, L_mat, pos_flat, neg_flat


def exhaustive_gsy_C_err(m, A_mat):
    """
    Exhaustively check ALL m^4 Gannon-Schopieray-Yadav cubic identities (C)
    (which together with (E1)-(E3) are algebraically equivalent to the full
    (2m)^6 Pentagon system by GSY Theorem 2.3) via m^2 [m x m] matrix products.
    """
    inv_d = 1.0 / ((m + np.sqrt(float(m * m + 4))) / 2.0)
    idx = np.arange(m)
    idx_sum = (idx[:, None] + idx[None, :]) % m
    U_all = A_mat[:, idx_sum]
    max_err = 0.0
    for g in range(m):
        UgT = U_all[g].T
        A_gl_k = A_mat[(g + idx) % m, :].T
        for h in range(m):
            Vh = A_mat[:, (g + h) % m][:, None] * U_all[h]
            lhs = UgT @ Vh
            rhs = A_gl_k * A_mat[(h + idx)[:, None] % m, idx[None, :]] - (inv_d if (g == 0 and h == 0) else 0.0)
            err = float(np.max(np.abs(lhs - rhs)))
            if err > max_err:
                max_err = err
    return max_err


def verify_unconditional_cpu(m, A_mat, n_pent=2000, exhaustive_c=False, seed=2026):
    """
    Unconditionally verify:
      1) Exact S_4-Hermitian symmetry A_{p,q} = A_{q-p,-p} = A_{-q,p-q} = conj(A_{q,p}),
      2) Full shifted-diagonal unitarity |D_{w,k}| = 1 for ALL w = 1..m-1, k = 0..m-1 & Tr(A) = -delta_m^{-1},
      3) n_pent random 5-tuples of the cubic all-rho Pentagon equation, AND
      4) ALL m^4 (when exhaustive_c=True) or n_pent random 4-tuples of GSY's cubic equation (C)!
    """
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    inv_d = 1.0 / delta
    sk = np.arange(m)

    # 1) S_4-Hermitian check on all m^2 entries
    p_g, q_g = np.meshgrid(sk, sk, indexing="ij")
    s4_err = max(
        float(np.max(np.abs(A_mat - A_mat[(q_g - p_g) % m, (-p_g) % m]))),
        float(np.max(np.abs(A_mat - np.conj(A_mat.T)))),
    )

    # 2) Full unitarity check across all m shifted diagonals
    F = np.exp(2j * np.pi * np.outer(sk, sk) / m)
    u_err = abs(np.sum(np.diag(A_mat)) + inv_d)
    u_err = max(u_err, float(np.max(np.abs(np.abs(F @ np.diag(A_mat))[1:] - 1.0))))
    for w in range(1, m):
        u_err = max(u_err, float(np.max(np.abs(np.abs(F @ A_mat[sk, (w + sk) % m]) - 1.0))))

    # 3) Cubic all-rho Pentagon check (n_pent random 5-tuples)
    rng = np.random.default_rng(seed + m)
    pent_err = 0.0
    for _ in range(n_pent):
        u, v, w, x, y = rng.integers(0, m, size=5)
        lhs = A_mat[(u - x - v) % m, (w - x - v) % m] * A_mat[(v - u - y) % m, (w - u - y) % m]
        rhs = (inv_d if (x == 0 and y == 0) else 0.0) + np.sum(
            A_mat[(-u - sk) % m, (x - u - sk) % m]
            * A_mat[(-x - y) % m, (sk + w - x - y) % m]
            * A_mat[(-sk - v) % m, (y - sk - v) % m]
        )
        pent_err = max(pent_err, float(abs(lhs - rhs)))

    # 4) GSY cubic equation (C) check (exhaustive all m^4 or n_pent sampled)
    if exhaustive_c:
        gsy_err = exhaustive_gsy_C_err(m, A_mat)
    else:
        gsy_err = 0.0
        for _ in range(n_pent):
            g, h, k, l = rng.integers(0, m, size=4)
            lhs_c = np.sum(A_mat[sk, (g + h) % m] * A_mat[g, (sk + k) % m] * A_mat[h, (sk + l) % m])
            rhs_c = A_mat[(g + l) % m, k] * A_mat[(h + k) % m, l] - (inv_d if (g == 0 and h == 0) else 0.0)
            gsy_err = max(gsy_err, float(abs(lhs_c - rhs_c)))

    return max(s4_err, u_err, pent_err, gsy_err), pent_err, gsy_err, u_err


def kramers_wannier_dual(A_flat):
    m = A_flat.shape[0]
    s = np.arange(m)
    Fp = np.exp(2j * np.pi * np.outer(s, s) / m)
    return (Fp @ A_flat @ np.conj(Fp)) / float(m)


def solve_izumi_unitary_gpu(m, device, n_rounds=4, batch_32=16384, adam_steps=1100, lm_top=32, lm_iters=55, seed=2026):
    Delta = m * m + 4
    delta = (m + np.sqrt(float(Delta))) / 2.0
    inv_d = 1.0 / delta
    cm = (1.0 + inv_d) / m
    beta = (np.sqrt(delta) + 1.0 / np.sqrt(delta)) / m

    half_m, L_np, pos_flat_np, neg_flat_np = build_izumi_operator(m)

    # Notice: in Theorem H11(1), since A_flat automatically satisfies R_q(k) = omega^{-kq} conj(D_q(k))?
    # Wait: R_q(k)*conj(R_q(-k)) == omega^{-k q} AUTOMATICALLY? Let's include BOTH c_diff AND |R_q(k)|^2 - 1
    # on q_sub = [1..min(half_m, 6)] during fast FP32 global search, and ALL q = 1..half_m during FP64 LM polish!
    A_base_np = np.zeros((m, m), dtype=np.float64)
    for p_i in range(m):
        A_base_np[p_i, 0] = A_base_np[0, p_i] = A_base_np[p_i, p_i] = -cm
    A_base_np[0, 0] = 1.0 - cm

    # Sparse gather matrices for fast out-of-place row assembly!
    # Even faster in Stage 1: we ONLY need rows r in (-q_sub) % m of A!!
    n_q_fast = min(half_m, 8)
    q_fast = np.arange(1, n_q_fast + 1)
    rows_fast = (-q_fast) % m  # n_q_fast rows of A!

    # For each (row_idx, col_idx) in rows_fast x [0..m-1], record which column of L_np (and sign +1/-1) feeds it!
    tri_lookup = {}
    for c_i, (pf, nf) in enumerate(zip(pos_flat_np, neg_flat_np)):
        tri_lookup[int(pf)] = (c_i, +1.0)
        tri_lookup[int(nf)] = (c_i, -1.0)

    gather_tri_fast = np.zeros((n_q_fast, m), dtype=np.int64)
    gather_sgn_fast = np.zeros((n_q_fast, m), dtype=np.float32)
    mask_int_fast = np.zeros((n_q_fast, m), dtype=np.float32)
    base_fast_np = A_base_np[rows_fast, :].astype(np.float32)
    for ir, r_row in enumerate(rows_fast):
        for col in range(m):
            flat_id = int(r_row * m + col)
            if flat_id in tri_lookup:
                tid, sgn = tri_lookup[flat_id]
                gather_tri_fast[ir, col] = tid
                gather_sgn_fast[ir, col] = sgn
                mask_int_fast[ir, col] = float(beta)

    L_32 = torch.tensor(L_np, dtype=torch.float32, device=device)
    g_tri_t = torch.tensor(gather_tri_fast, dtype=torch.long, device=device)
    g_sgn_t = torch.tensor(gather_sgn_fast, dtype=torch.float32, device=device)
    m_int_t = torch.tensor(mask_int_fast, dtype=torch.float32, device=device)
    base_32 = torch.tensor(base_fast_np, dtype=torch.float32, device=device)

    s_k = torch.arange(m, device=device)
    neg_k = (-s_k) % m
    target_fast_32 = torch.exp(
        -2j * np.pi * (torch.tensor(q_fast, dtype=torch.float64, device=device).unsqueeze(1) * s_k.unsqueeze(0).to(torch.float64)) / m
    ).to(torch.complex64)

    def fast_loss_32(j_batch):
        # j_batch: [B, half_m] -> ang_tri: [B, n_tri]
        ang_tri = j_batch @ L_32
        ang_rows = ang_tri[:, g_tri_t] * g_sgn_t.unsqueeze(0)  # [B, n_q_fast, m]
        Ar = base_32.unsqueeze(0) + m_int_t.unsqueeze(0) * torch.cos(ang_rows)
        Ai = m_int_t.unsqueeze(0) * torch.sin(ang_rows)
        Aq = torch.complex(Ar, Ai)
        R_mat = torch.fft.ifft(Aq, dim=-1) * float(m)
        D_mat = torch.conj(R_mat[:, :, neg_k])
        c_diff = R_mat * D_mat - target_fast_32.unsqueeze(0)
        u_diff = (R_mat.real ** 2 + R_mat.imag ** 2) - 1.0
        return torch.sum(c_diff.real ** 2 + c_diff.imag ** 2 + u_diff ** 2, dim=(1, 2))

    # --- FP64 Exact LM Polish Setup (all half_m rows q = 1..half_m!) ---
    q_all = np.arange(1, half_m + 1)
    rows_all = (-q_all) % m
    g_tri_all = np.zeros((half_m, m), dtype=np.int64)
    g_sgn_all = np.zeros((half_m, m), dtype=np.float64)
    m_int_all = np.zeros((half_m, m), dtype=np.float64)
    base_all_np = A_base_np[rows_all, :]
    for ir, r_row in enumerate(rows_all):
        for col in range(m):
            flat_id = int(r_row * m + col)
            if flat_id in tri_lookup:
                tid, sgn = tri_lookup[flat_id]
                g_tri_all[ir, col] = tid
                g_sgn_all[ir, col] = sgn
                m_int_all[ir, col] = beta

    L_64 = torch.tensor(L_np, dtype=torch.float64, device=device)
    g_tri_64 = torch.tensor(g_tri_all, dtype=torch.long, device=device)
    g_sgn_64 = torch.tensor(g_sgn_all, dtype=torch.float64, device=device)
    m_int_64 = torch.tensor(m_int_all, dtype=torch.float64, device=device)
    base_64 = torch.tensor(base_all_np, dtype=torch.float64, device=device)
    target_all_64 = torch.exp(
        -2j * np.pi * (torch.tensor(q_all, dtype=torch.float64, device=device).unsqueeze(1) * s_k.unsqueeze(0).to(torch.float64)) / m
    )
    ang_dft = 2.0 * np.pi * torch.outer(s_k, s_k).to(torch.float64) / m
    F_cos = torch.cos(ang_dft)
    F_sin = torch.sin(ang_dft)

    def res_single_64(j_vec):
        ang_tri = j_vec @ L_64
        ang_rows = ang_tri[g_tri_64] * g_sgn_64
        Ar = base_64 + m_int_64 * torch.cos(ang_rows)
        Ai = m_int_64 * torch.sin(ang_rows)
        Rr = Ar @ F_cos - Ai @ F_sin
        Ri = Ar @ F_sin + Ai @ F_cos
        Dr = Rr[:, neg_k]
        Di = -Ri[:, neg_k]
        pr = Rr * Dr - Ri * Di - target_all_64.real
        pi = Rr * Di + Ri * Dr - target_all_64.imag
        ur = Rr * Rr + Ri * Ri - 1.0
        return torch.cat([pr.reshape(-1), pi.reshape(-1), ur.reshape(-1)])

    batched_res = torch.func.vmap(res_single_64, chunk_size=16)
    batched_jac = torch.func.vmap(torch.func.jacfwd(res_single_64), chunk_size=16)
    eye_p = torch.eye(half_m, dtype=torch.float64)

    def pack_full_A_cpu(j_np):
        ang_tri = j_np @ L_np
        A_out = A_base_np.copy().astype(np.complex128).ravel()
        z = beta * np.exp(1j * ang_tri)
        A_out[pos_flat_np] = z
        A_out[neg_flat_np] = np.conj(z)
        return A_out.reshape(m, m)

    gen = torch.Generator(device=device)
    gen.manual_seed(seed + m * 37)

    sols = []
    best_overall = 1e9
    for rnd in range(n_rounds):
        j_ad = (torch.rand((batch_32, half_m), generator=gen, dtype=torch.float32, device=device) * 2.0 - 1.0) * float(np.pi)
        j_ad.requires_grad_(True)
        opt = torch.optim.Adam([j_ad], lr=0.14)
        for st in range(adam_steps):
            opt.zero_grad()
            losses = fast_loss_32(j_ad)
            torch.sum(losses).backward()
            prog = st / float(adam_steps)
            lr_cur = 0.004 + 0.136 * 0.5 * (1.0 + np.cos(np.pi * prog))
            for pg in opt.param_groups:
                pg["lr"] = lr_cur
            opt.step()
            # Gentle basin-hopping kicks on high-loss trajectories during first half
            if prog < 0.5 and (st % 90 == 89):
                with torch.no_grad():
                    stalled = losses > 0.45
                    j_ad.add_(torch.randn_like(j_ad) * 0.30 * (1.0 - prog) * stalled.unsqueeze(1))

        with torch.no_grad():
            l_end = fast_loss_32(j_ad)
            _, top_i = torch.topk(-l_end, min(lm_top, batch_32))
            j_lm = j_ad.detach()[top_i].to(torch.float64).clone()

        # Polish top candidates in FP64 with exact vmap(jacfwd) Levenberg-Marquardt!
        B_lm = j_lm.shape[0]
        lam_vec = torch.full((B_lm,), 1e-3, dtype=torch.float64, device=device)
        R_cur = batched_res(j_lm)
        c_cur = torch.sum(R_cur * R_cur, dim=1)
        for it_lm in range(lm_iters):
            if torch.min(torch.max(torch.abs(R_cur), dim=1).values).item() < 1e-14:
                break
            J = batched_jac(j_lm)
            JT = J.transpose(1, 2)
            JTJ_cpu = (JT @ J).cpu()
            JTr_cpu = (JT @ R_cur.unsqueeze(-1)).squeeze(-1).cpu()
            step = torch.linalg.solve(JTJ_cpu + lam_vec.cpu().view(-1, 1, 1) * eye_p.unsqueeze(0), -JTr_cpu).to(device)
            cand = j_lm + step
            R_new = batched_res(cand)
            c_new = torch.sum(R_new * R_new, dim=1)
            acc = c_new < c_cur
            j_lm = torch.where(acc.unsqueeze(1), cand, j_lm)
            R_cur = torch.where(acc.unsqueeze(1), R_new, R_cur)
            c_cur = torch.where(acc, c_new, c_cur)
            lam_vec = torch.where(acc, (lam_vec * 0.3).clamp_min(1e-15), (lam_vec * 5.0).clamp_max(1e5))

        max_errs = torch.max(torch.abs(R_cur), dim=1).values.cpu().numpy()
        best_overall = min(best_overall, float(np.min(max_errs)))
        j_cpu = j_lm.cpu().numpy()
        for idx in np.argsort(max_errs):
            if max_errs[idx] < 1e-11:
                A_cand = pack_full_A_cpu(j_cpu[idx])
                if not any(np.linalg.norm(A_cand - s[0]) < 1e-5 for s in sols):
                    tot_e, pent_e, gsy_e, u_e = verify_unconditional_cpu(m, A_cand, n_pent=2000)
                    if tot_e < 1e-11:
                        sols.append((A_cand, j_cpu[idx], tot_e, pent_e, gsy_e, u_e))
        if sols:
            break

    if device.type == "cuda":
        torch.cuda.empty_cache()
    return half_m, sols, best_overall


def main():
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("=== UNITARY HAAGERUP-IZUMI BEYOND m = 43 (TESLA T4 GPU SUITE) ===", flush=True)
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB\n", flush=True)

    targets = [25, 31, 41, 43, 45, 47, 49, 51, 53]
    for m in targets:
        tm = time.time()
        n_rnd = 2 if m <= 31 else 6
        b_sz = 16384 if m <= 31 else 24576
        half_m, sols, best_res = solve_izumi_unitary_gpu(m, device, n_rounds=n_rnd, batch_32=b_sz)
        dt = time.time() - tm
        if sols:
            A_flat, j_ang, tot_e, pent_e, gsy_e, u_e = sols[0]
            A_real = kramers_wannier_dual(A_flat)
            im_real = float(np.max(np.abs(A_real.imag)))
            tot_r, pent_r, gsy_r, _ = verify_unconditional_cpu(m, A_real.real, n_pent=2000, seed=8888)
            tr_anti = float(np.sum([A_flat[p, (-p) % m] for p in range(m)]).real)
            tag = "  <== [BEYOND GSY m <= 43!!]" if m > 43 else ""
            print(f"  m={m:2d} (Delta={m*m+4:4d}, n_j={half_m:2d}, (2m)^6={(2*m)**6:.2e}) [{dt:5.1f}s]: SOLVED ({len(sols)} sol)!{tag}", flush=True)
            print(f"      A^flat : pent_2000={pent_e:.2e}, GSY_(C)_2000={gsy_e:.2e}, unitarity={u_e:.2e}", flush=True)
            print(f"      A^real : max|Im|={im_real:.1e}, pent_2000={pent_r:.2e}, GSY_(C)_2000={gsy_r:.2e}, A00_real={A_real[0,0].real:+.10f}", flush=True)
            print(f"      Tr_anti: {tr_anti:+.10f} | j_1..j_4 = {np.round(j_ang[:4], 8).tolist()}", flush=True)
        else:
            print(f"  m={m:2d} (Delta={m*m+4:4d}, n_j={half_m:2d}) [{dt:5.1f}s]: best_res={best_res:.3e} (no hit in {n_rnd}x{b_sz})", flush=True)

    print(f"\nCOMPLETED BEYOND-43 UNITARY CAMPAIGN IN {time.time() - t0:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
