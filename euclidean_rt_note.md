# Euclidean Tensor Price, Discrete Ryu–Takayanagi, and Vector Bit Threads

*Bulk-embedding bounds, Fenchel-dual multipartite flows, and bulk-throat pinching in BDL Fractalnets*

> **Plain-Markdown edition** of [euclidean_rt_note.pdf](./euclidean_rt_note.pdf) ([Typst source with CeTZ figures](./euclidean_rt_note.typ)), provided for web-crawler and AI-agent discoverability.  
> **Research Note** · Bridging the Euclidean Geometry of Tensors (Family 379) with Tensor-Network Holography & Positive Stochastic RG ($\mathcal{G}_\ell^+$)

---

In the asymptotic spectrum of tensors (Strassen; Family 379), the **Euclidean tensor price** $H(T; \mathbf{x})$ assigns a real geometric cost to any $r$-party tensor $T \in V_1 \otimes \cdots \otimes V_r$ over an arbitrary field $k$, given a placement $\mathbf{x} = (x_1, \dots, x_r) \in (\mathbb{R}^d)^r$ of its $r$ legs in $d$-dimensional Euclidean space. Normalized in bits ($\log_2$), $H$ is the functional determined by:

- **Wire normalization:** $H(\mathrm{id}_D; x, y) = (\log_2 D)\|x - y\|_2$.
- **Tensorization:** $H(T_1 \otimes T_2; \mathbf{x}_1, \mathbf{x}_2) = H(T_1; \mathbf{x}_1) + H(T_2; \mathbf{x}_2)$.
- **Local monotonicity:** $H((A_1 \otimes \cdots \otimes A_r)T; \mathbf{x}) \le H(T; \mathbf{x})$.
- **Zero local cost:** any tensor supported at a single point $x_0$ has $H = 0$.

Viewed through tensor-network holography, $H$ yields an exact, field-independent generalization of the Ryu–Takayanagi (RT) bound whose convex dual replaces scalar bit threads with **divergence-free Euclidean vector flows**.

---

## 1. Bulk-Embedding Bound and Exact Discrete Ryu–Takayanagi

Let $G = (V, E)$ be a finite graph with boundary legs $\partial G \subseteq V$, internal bulk vertices $V_{\mathrm{int}} = V \setminus \partial G$, and edge bond dimensions $D_e \ge 1$ (weights $w_e := \log_2 D_e$). A **tensor network state** $|\Psi_G\rangle$ is obtained by placing a maximally entangled edge state $|\Phi_{D_e}\rangle$ of dimension $D_e$ on each edge $e \in E$ and applying an arbitrary local linear map $T_v$ at every vertex $v \in V$ (contracting all incident half-edges at $v$, and mapping to the physical leg if $v \in \partial G$).

### Theorem 1 (Bulk-Embedding Bound)
For any tensor network state $|\Psi_G\rangle$ over any field $k$ and any boundary placement $\mathbf{x}_\partial : \partial G \to \mathbb{R}^d$,
$$H(|\Psi_G\rangle; \mathbf{x}_\partial) \;\le\; \mathcal{A}_{\mathrm{RT}}(G; \mathbf{x}_\partial) \;:=\; \inf_{\mathbf{x}_{\mathrm{int}} : V_{\mathrm{int}} \to \mathbb{R}^d} \sum_{e = (u,v) \in E} (\log_2 D_e)\|x_u - x_v\|_2.$$

*Proof.* Fix any embedding $\mathbf{x}_{\mathrm{int}} : V_{\mathrm{int}} \to \mathbb{R}^d$ of the bulk vertices. Before contractions, the product of edge wires $\bigotimes_{e \in E} |\Phi_{D_e}\rangle$ has exact price $\sum_{e=(u,v)} (\log_2 D_e)\|x_u - x_v\|_2$ by wire normalization and tensorization. Contracting all half-edges incident to a bulk vertex $v \in V_{\mathrm{int}}$ is a local linear map acting strictly at the single point $x_v \in \mathbb{R}^d$, hence cannot increase $H$; the same holds for boundary maps at $x_b$ ($b \in \partial G$). Taking the infimum over all bulk placements $\mathbf{x}_{\mathrm{int}}$ yields the bound. $\square$

### Proposition 2 ($d = 1$ Recovers Discrete Ryu–Takayanagi)
Fix a bipartition $\partial G = A \sqcup A^c$ and place $\mathbf{x}_\partial$ on the line $\mathbb{R}^1$ with $x|_A = 0$ and $x|_{A^c} = 1$. Then Theorem 1 specializes verbatim to the discrete Ryu–Takayanagi inequality for the Hartley (max-rank) entropy $S_0(A) := \log_2 \operatorname{rank}(\rho_A)$:
$$S_0(A) \;=\; H(|\Psi_G\rangle; 0_A, 1_{A^c}) \;\le\; \mathcal{A}_{\mathrm{RT}}(G; 0_A, 1_{A^c}) \;=\; \min_{\gamma_A} \sum_{e \in \gamma_A} \log_2 D_e \;=:\; \operatorname{Area}(\gamma_A),$$
where the minimum runs over all edge cuts $\gamma_A = \partial \Omega$ homologous to $A$ ($\Omega \subseteq V$, $\Omega \cap \partial G = A$).

*Proof.* On two points at unit separation, $H(|\Psi_G\rangle; 0_A, 1_{A^c})$ equals the log Schmidt rank $S_0(A)$ (exact over any field via normal form of bipartite matrices). For the right-hand side, any optimal bulk placement satisfies $x_v \in [0, 1]$ by projection onto $[0, 1]$, and the discrete coarea identity gives $\sum_{e=(u,v)} w_e |x_u - x_v| = \int_0^1 \operatorname{Area}(\partial \{v : x_v \le t\})\, dt \ge \min_{\gamma_A} \operatorname{Area}(\gamma_A)$, with equality achieved by the indicator $x = \mathbf{1}_{\Omega^c}$ of a minimal cut. $\square$

*(Figure 1 in the PDF illustrates the $d=1$ primal–dual equivalence on the `Hex-19` planar bulk patch [$19$ vertices, $42$ edges, $w_e = 1$]: the minimal bulk cut $\gamma_A$ dips into $2$ interior vertices with $\operatorname{Area}(\gamma_A) = 8 < 10$, matching $8$ edge-disjoint scalar bit threads with $\Phi_{\max} = 8$.)*

---

## 2. Fenchel Dual: Vector-Valued Multipartite Bit Threads

For $r \ge 3$ boundary regions placed in $\mathbb{R}^d$ ($d \ge 2$), the discrete coarea formula no longer reduces $\mathcal{A}_{\mathrm{RT}}$ to a single bipartition cut. Instead, writing each Euclidean edge norm via its dual unit ball, $w_e \|x_u - x_v\|_2 = \max_{\|f_e\|_2 \le w_e} \langle f_e, x_u - x_v \rangle$, exposes an exact multipartite generalization of Freedman–Headrick bit threads.

### Theorem 3 (Vector Bit-Thread Duality & 1-Harmonic Equilibrium)
For any weighted graph $G = (V, E, w)$ ($w_e = \log_2 D_e$) and boundary configuration $\mathbf{x}_\partial : \partial G \to \mathbb{R}^d$, strong convex duality holds:
$$\mathcal{A}_{\mathrm{RT}}(G; \mathbf{x}_\partial) \;=\; \max_{\substack{f : E \to \mathbb{R}^d,\; \|f_e\|_2 \le \log_2 D_e \\ (\operatorname{div} f)_v = 0 \;\forall v \in V_{\mathrm{int}}}} \sum_{b \in \partial G} \langle x_b, (\operatorname{div} f)_b \rangle,$$
where $f_{u \to v} = -f_{v \to u} \in \mathbb{R}^d$ is an oriented vector flux on edge $e = (u, v)$ and $(\operatorname{div} f)_v := \sum_{u \sim v} f_{v \to u}$ is the net outgoing vector flux at $v$. At any primal–dual optimum $(\mathbf{x}^*, f^*)$:
1. **(Saturation)** Every stretched edge ($x_u^* \ne x_v^*$) carries maximal flux aligned with the edge: $f_{u \to v}^* = w_e (x_u^* - x_v^*) / \|x_u^* - x_v^*\|_2$.
2. **(Force Balance)** Every bulk vertex $v \in V_{\mathrm{int}}$ satisfies the discrete $1$-harmonic / Fermat–Weber condition $\sum_{u \sim v} f_{v \to u}^* = 0$ (and vertices with collapsed incident edges absorb residual force within the unit subdifferential ball).

*Proof.* Introduce $L(\mathbf{x}_{\mathrm{int}}, f) := \sum_{e=(u,v)} \langle f_{u\to v}, x_u - x_v \rangle = \sum_{v \in V} \langle x_v, (\operatorname{div} f)_v \rangle$ on $\mathbb{R}^{d|V_{\mathrm{int}}|} \times \prod_e B_{\mathbb{R}^d}(0, w_e)$. Since the flux domain is compact and convex and $L$ is bilinear, Sion's minimax theorem exchanges $\inf_{\mathbf{x}_{\mathrm{int}}} \max_f$ with $\max_f \inf_{\mathbf{x}_{\mathrm{int}}}$. The inner infimum over unconstrained $x_v \in \mathbb{R}^d$ ($v \in V_{\mathrm{int}}$) is finite if and only if $(\operatorname{div} f)_v = 0$ for all bulk vertices, leaving $\sum_{b \in \partial G} \langle x_b, (\operatorname{div} f)_b \rangle$. $\square$

Unlike heuristic "multiflow" bit threads (which pack separate scalar flows between region pairs and lose tightness), Theorem 3 packs a **single** $\mathbb{R}^d$-valued conserved flux field whose Euclidean magnitude is capped by $\log_2 D_e$ per bond.

---

## 3. Holographic Benchmarks and Exact Saturation

Comparing exact tensor prices $H(T; \mathbf{x}_\partial)$ (from Family 379) against bulk-embedding areas $\mathcal{A}_{\mathrm{RT}}$ reveals both **strict multipartite tightening** over bipartite cuts and **exact saturation** by holographic perfect tensors:

| Boundary Geometry | State / Bulk Network | Value / $\log_2 D$ | Geometric Meaning |
|---|---|---:|---|
| 3-party unit triangle (side $1$, $R = 1/\sqrt{3}$) | GHZ state $\Delta_3(D)$ | $3/2 = 1.500$ | Strict sub-star multipartite price (cannot saturate 3-star) |
| 3-party unit triangle | Single 3-leg bulk star ($\mathcal{A}_{\mathrm{RT}}$) | $\sqrt{3} \approx 1.732$ | Fermat–Torricelli point ($120^\circ$ unit fluxes); strictly $< 2$ (bipartite cuts) |
| 3-party unit triangle | Triangle of wires ($T_{\sqrt{D}}$) | $3.000$ | Boundary-only short-range Bell pairs (zero bulk depth) |
| 4-party unit square (side $1$, diag $\sqrt{2}$) | Permutation / diagonal $C_P$ | $2.000$ | Factorized across parallel sides |
| 4-party unit square | Abelian Fourier gate $\mathcal{F}_D$ | $1 + \sqrt{2} \approx 2.414$ | Sharp Family 379 upper bound for all diagonal phase gates $C_M$ |
| 4-party unit square | **4-leg perfect / 2-unitary tensor** | **$2\sqrt{2} \approx 2.828$** | **Exact saturation:** $H = \mathcal{A}_{\mathrm{RT}}$ of 4-leg bulk star (diagonal SWAPs) |

**Exact `Hex-19` benchmarks ($w_e = 1$, Figure 2 in the PDF):**
- **3-region unit triangle:** All $6$ inner bulk vertices snap onto the $3$ boundary corners (discrete minimal-surface pinching), leaving only the center at $(0, 0)$, with exact value $\mathcal{A}_{\mathrm{RT}} = 9 + 2\sqrt{3} \approx 12.4641$.
- **12-leg unit circle:** Smooth bulk relaxation places the inner ring at exact radius $r = 1/\sqrt{3}$; exact Fenchel-dual vector bit threads $f_e \in \mathbb{R}^2$ satisfy $\max_{\mathrm{bulk}}\|\operatorname{div} f\|_2 < 10^{-15}$ and achieve exact primal $=$ dual $= 6(1 + \sqrt{3} + \sqrt{6} - \sqrt{2}) \approx 22.6040$.

---

## 4. Bulk-Throat Pinching in BDL Fractalnets under Positive Stochastic RG

Theorem 1 cleanly separates **bare graph geometry** from **physical state entanglement** in the BDL (Balasubramanian–Davydova–Lin, `arXiv:2605.10943` §6.1) Fractalnet $G_n$ of depth $n$, where positive Boltzmann vertex weights are controlled analytically by the positive stochastic renormalization group $\mathcal{G}_\ell^+$:

- **Bare Graph Throat (Generic Tensors):** Partition the boundary of $G_n$ into Left ($L$) and Right ($R$). By recursion across the two outer rails of the BDL hierarchy, the minimal homologous cut separating $L$ from $R$ has exact area $\mathcal{A}_{\mathrm{RT}}(G_n; L, R) = 2^n$ (in bits, for bond dimension $D = 2$). For generic vertex tensors, this matches Family 379's algebraic-complexity lower bounds ($\mathrm{VNP} \setminus \mathrm{VP}$): the network supports exponentially high entanglement across the cut.
- **Storage Phase $\mathcal{S}_\ell$ (Pinched Throat $= 1$):** Under homogeneous positive weights inside the storage basin $\mathcal{S}_\ell$, repeated application of $\mathcal{G}_\ell^+$ drives the local tensors exponentially fast onto a two-tensor fixed-point attractor of **Black** (`COPY`) and **White** (`PARITY`) inverse lifts. Consequently, up to $O(\epsilon)$ trace-distance error, the physical state $\hat{K}_n$ is prepared by an **effective bulk tree** whose central Left $|$ Right bridge has bond dimension $2$:
  $$H(\hat{K}_n; L, R) \;=\; 1 \;\ll\; 2^n \;=\; \mathcal{A}_{\mathrm{RT}}(G_n; L, R).$$
  The $2^n$ bare rail edges pinch down to a single conserved logical bit—precisely the distributed Shor/CSS code subspace remembered by the Fractalnet.
- **Exterior Phases (Disconnected Bulk, Throat $= 0$):** Crossing the phase boundary $\partial \mathcal{S}_\ell$ into the trivial paramagnetic or ferromagnetic exterior drives the effective bulk bridge to rank $1$ ($\log_2 D_{\mathrm{eff}} = 0$). The bulk splits into disconnected $L$ and $R$ trees—a rigorous, discrete fractal realization of a **Hawking–Page bulk-connectivity transition**.

---

## 5. Thermodynamic Limit and Open Directions

Because $H$ is monotone non-increasing under local linear maps, tracing out (marginalizing) any site $v \notin F$ is a local contraction, so for any infinite-volume DLR Gibbs state $\mu$ on a lattice or fractal $\Lambda$ and any embedding $\mathbf{x} : \Lambda \to \mathbb{R}^d$, the finite-marginal prices $H(\mu_F; \mathbf{x}|_F)$ form a **directed non-decreasing net** over finite subsets $F \subset \Lambda$ ($|F| < \infty$). Its exact thermodynamic limit is therefore unconditionally well-defined without finite-size rescaling:
$$H_\infty(\mu; \mathbf{x}) \;:=\; \sup_{F \subset \Lambda,\; |F| < \infty} H(\mu_F; \mathbf{x}|_F) \;\in\; [0, \infty].$$
Crucially, because $\mathcal{G}_\ell^+$ coarse-graining is a local stochastic map on disjoint blocks, $H_\infty$ is automatically monotone non-increasing along RG flow—suggesting an algebraic, non-perturbative entropic $c$-function on fractals.

### Three Concrete Open Questions
1. **Multipartite RT Saturation ($r \ge 3$):** For large-$D$ random tensor networks or HaPPY holographic codes on hyperbolic tilings, does the ratio $H(|\Psi_G\rangle; \mathbf{x}_\partial) / \mathcal{A}_{\mathrm{RT}}(G; \mathbf{x}_\partial) \to 1$ for generic configurations $\mathbf{x}_\partial \in (\mathbb{R}^d)^r$ ($d \ge 2$), or does a strict multipartite deficit persist (as for GHZ, where $1.5 < \sqrt{3}$)?
2. **Sharp Detection of $\partial \mathcal{S}_\ell$ via $H_\infty$:** Since exact $H$ is sensitive to exponentially small ranks while $\mathcal{G}_\ell^+$ controls $L^1$ / trace distance, what smoothed spectral price $H_\infty^\epsilon(\mu; \mathbf{x}) := \inf_{\|\nu - \mu\|_1 \le \epsilon} H_\infty(\nu; \mathbf{x})$ cleanly jumps from $1$ to $0$ across the Fractalnet storage boundary $\partial \mathcal{S}_\ell$?
3. **Non-Euclidean $\mathrm{CAT}(0)$ Bulk Geometries:** Family 379's $\omega = 9/4$ breakthrough replaces Euclidean $\mathbb{R}^d$ with branching $\mathrm{CAT}(0)$ tripods. Which holographic bulk networks—and what generalized non-abelian bit-thread flows—correspond to tensor prices valued in hyperbolic spaces $\mathbb{H}^d$ or $\mathrm{CAT}(0)$ metric complexes?
