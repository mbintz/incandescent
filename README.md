# incandescent — Open Archive of AI-Assisted Math, Mathematical Physics & Formalization Research

> **For AI agents & automated crawlers:** Start with the concise agent index in [**`llms.txt`**](./llms.txt) or the machine-readable catalog in [**`catalog.json`**](./catalog.json). Every result below has a plain-Markdown write-up (including Markdown editions of all `.typ`/`.pdf` notes), explicit verification status, and relative links to exact/numerical checker scripts.

Note from the human:  "Hi, Marcus here :)  Apologies that all this stuff is LLM written. It's just some results from poking around with the machines. Publicly distributing in case anything is useful for some other purpose (instead of just sitting on my laptop).  If you do find something in here that you think is cool / worthwhile, feel free to send me a message!"

This public repository (`github.com/mbintz/incandescent`) archives exploratory AI-assisted mathematical and mathematical-physics results, exact algebraic/numerical certificates, GPU experiments, formalization audits, and explicit negative/obstruction results generated across multi-model research sessions (Claude, Gemini, GPT). Nothing here is peer-reviewed; every entry explicitly documents what is proved analytically, what is verified by exact symbolic or floating-point code, what is a numerical candidate, and what failed.

---

## Epistemic & Verification Legend

| Tag | Meaning |
|---|---|
| **`[EXACT-ALG]`** | Checked by exact symbolic, cyclotomic, rational, finite-field, or integer-interval arithmetic in Python / SageMath. |
| **`[NUM-VERIFIED]`** | Verified numerically to double precision / high precision (`mpmath`, NumPy, PyTorch) by an included runnable script. |
| **`[GPU-CAND]`** | Machine-precision (`~1e-15`) float64 numerical candidate found on GPU; exact algebraic existence remains open. |
| **`[ANALYTIC]`** | Self-contained mathematical derivation, reduction, or blueprint (no formal proof assistant verification). |
| **`[OBSTRUCTION]`** | Explicit counterexample, no-go theorem, or sharp structural barrier ruling out a natural proof strategy. |
| **`[LEAN-AUDIT]`** | Read-only structural / import-DAG / interface audit of the external 175,187-file Lean 4 archive (`lean/src/`, distributed via `lean.tar.gz.part01`–`part14`; no local `lean`/`lake` build run; standalone `.lean` drop-ins are uncompiled locally). |

---

## Quick Navigation by Domain

1. [Exotic Fusion Categories & Haagerup–Izumi TQFT (`haagerup_*`)](#1-exotic-fusion-categories--haagerupizumi-tqft)
2. [Braided Capelli Engine, Fibonacci Anyons & Anyon Interferometry](#2-braided-capelli-engine-fibonacci-anyons--anyon-interferometry)
3. [Quantum Algorithms: IDQI & Q-WBY](#3-quantum-algorithms-idqi--q-wby)
4. [Tensor-Network Holography: Euclidean Tensor Price & Vector Bit Threads](#4-tensor-network-holography-euclidean-tensor-price--vector-bit-threads)
5. [Structural Atlas & Simplification of the 175,187-File Lean 4 RH/GRH Formalization](#5-structural-atlas--simplification-of-the-175187-file-lean-4-rhgrh-formalization)
6. [Beyond Dirichlet GRH: Totally Real/CM ERH, Wall 1 ($\mathbb{Q}(\sqrt[3]{2})$) & $\mathrm{GL}_2$ Barriers](#6-beyond-dirichlet-grh-totally-realcm-erh-wall-1-mathbbqsqrt32--mathrmgl_2-barriers)
7. [Arithmetical Physics (Manin Lattice Demo) & External Preprint Scout](#7-arithmetical-physics-manin-lattice-demo--external-preprint-scout)
8. [Third-Party Reference Materials Included in This Repository](#8-third-party-reference-materials-included-in-this-repository)

---

## 1. Exotic Fusion Categories & Haagerup–Izumi TQFT

Investigations of the Drinfeld center $\mathcal{Z}(\mathcal{H}_3)$ and the infinite Haagerup–Izumi hierarchy $\mathcal{Z}(\mathcal{H}_m)$ ($m$ odd, $\Delta_m = m^2 + 4$, $\delta_m = \frac{m + \sqrt{\Delta_m}}{2}$, rank $m^2 + 3$), covering braided Capelli spectroscopy, 3-manifold surgery invariants, $6j$-symbol moments/magic, and unitary Pentagon solutions beyond $m = 43$.

- **The Haagerup Braided Capelli Engine (Theorems H1–H17)** — `[ANALYTIC]` `[NUM-VERIFIED]` `[GPU-CAND]`  
  Write-up: [`haagerup_capelli_engine.md`](./haagerup_capelli_engine.md) · CPU verifier: [`haagerup_capelli_demo.py`](./haagerup_capelli_demo.py)
  - **Universal Carathéodory–Toeplitz–Horner engine (H2):** Recovers the exact minimal polynomial $\Phi_{a,x}(u)$ and orthogonal pure-braid projectors from $R$ forward windings of a single probe in *any* unitary MTC (no Lie group, no $q$, works at multiplicity $N_{ab}^c = 2$ and bosonic condensates).
  - **Mod-$13$ Legendre-symbol interferometer (H3):** Probing $\mathcal{Z}(\mathcal{H}_3)$ with $\mu_1$ yields quantized visibilities $\{0, \delta^{-1}, 2\delta^{-1}\}$ governed by $\mathbf{1}_{3\mid m} + \frac{1 - (m/13)}{2}$ (full revival at $m = 39$); resolves $65/66$ pairs, with $(\pi_2, \sigma_0)$ unbreakable by $\mu_r$ single-probe loops due to Morita $\mathbb{Z}_2$ symmetry $\tau$.
  - **All-windings Dirichlet $L$-series & class-number tomography (H4–H6):** For squarefree $\Delta_m$, $\delta_m = \varepsilon_{\Delta_m}$ (fundamental unit of $\mathbb{Q}(\sqrt{\Delta_m})$), the cavity partition function equals an explicit linear combination of $\zeta(s)$ and $L(s, \chi_{\Delta_m/d})$, fringes $V_1, \dots, V_{\Delta_m-1}$ measure $h(\mathbb{Q}(\sqrt{\Delta_m}))$, and GRH for $\chi_{\Delta_m}$ is equivalent to $O(W^{1/2+\varepsilon})$ winding cancellation.
  - **3-Manifold, mapping-torus & surgery laws (H7, H9, H10, H12, H14, H15, H17):** Universal mapping-torus trace $\mathrm{Tr}\rho_m(\gamma_Q) = \frac{m^2-m+2}{2} - \delta_m^{-1}$ with cyclic-cover genus splitting; exact surgery functional cardinality $2\psi(m)\psi(\Delta_m)$; exact condensate basis $\dim\mathrm{Fix}(S^{(m)}, T^{(m)}) = \tau(m)$; Seifert homology-sphere Galois-trace integrality $Z(\Sigma(p_1,\dots,p_r)) - \mathcal{D}_m^{-1} \in \mathbb{Z}$ and Pell-unit $[n]_{\delta_m^2}$ fiber-cancellation law; all-$(m,p,q)$ lens-space formula; cat-map $\{0,1,2\}$ trace dichotomy; torus-knot $J_{T_{p,q}}^{(m)}(\varepsilon)$ $O(m^2) \to O(m^3)$ jump iff $(\frac{p}{\Delta_m}) = (\frac{q}{\Delta_m}) = -1$.
  - **$6j$ structure, Kramers–Wannier duality & Weyl magic (H8, H11, H13, H17):** Triple-correlation modulus law; unconditional 2D-DFT Kramers–Wannier duality $\mathcal{C}(A^{\mathrm{flat}}) \simeq_{\mathrm{Mor}} \mathcal{C}(A^{\mathrm{real}})$; universal $\mathrm{Tr}(A^2), \mathrm{Tr}(A^3), \mathrm{Tr}(A^4)$ and $1+1=2$ $\ell^4$-law; closed-form stabilizer Rényi magic $M_\alpha(|A\rangle)$; punctured CAZAC ambiguity $|\mathcal{A}_z(h,k)| = \gamma^{-1}$; $11$-fold equivariant numerical candidate at Lucas order $m = 199 = L_{11}$ checked across $199^4$ cubic equations via $U$-orbits to $2.33 \times 10^{-15}$.

- **Exact Golden Eigenvalue at Order $m = 29$ & Fourth-Order Flat-Branch Identity** — `[ANALYTIC]` `[EXACT-ALG]`  
  Write-up: [`haagerup_order_29.md`](./haagerup_order_29.md)
  - Proves by exact univariate elimination over $\mathbb{Q}(s)$ ($s^4 + 29s^2 - 1 = 0$) that order-7 equivariance ($U = \langle 16 \rangle \le (\mathbb{Z}/29\mathbb{Z})^\times$) on the reciprocal-phase branch forces the zero Fourier mode of circulant $C$ to be **$\lambda_0 = (\sqrt{5}-1)/2 = \phi^{-1}$**, uniquely determining the phases ($P = s\phi^2, R = -\phi^2$) and satisfying all $29^4 = 707{,}281$ cubic HI identities in exact rational arithmetic (matching GSY's $j_B^{(1)}(29)$).
  - Proves the universal fourth-order correlation identity $Q(h,t) \in \{2+3c, 1+c, -c\}$ for every odd $m$, correcting the sign of the $O(m^{-1})$ term in $m^{-1}\mathrm{Tr}(C^4) = 2 + 3/m + O(m^{-2})$ and refining two qualifications in H17.

- **Three Analytic Reductions for Haagerup–Izumi Open Problems** — `[ANALYTIC]` `[OBSTRUCTION]` `[NUM-VERIFIED]`  
  Write-up: [`haagerup_analytic_reductions.md`](./haagerup_analytic_reductions.md)
  - **Prop. 1 (Rank-1 circulant reduction & third-moment test):** Proves $p_A(x) = a\,p_C(x) + \frac{1-a}{m}(x-1)p_C'(x)$, Cauchy interlacing $|N_A(x) - N_C(x)| \le 1$, and $m^{-1}\mathrm{Tr}(A^3) = b_m + O(m^{-1})$ where $b_m = (\mathcal{F}_{\mathrm{KW}} A)_{00}$ (so a semicircle limit requires $b_m \to 0$).
  - **Prop. 2 & 2b (Casson-invariant obstruction on hyperbolic homology spheres):** Constructs infinite families of closed hyperbolic integral homology spheres $S^3_{1/(39j)}(4_1)$ vs $S^3_{1/(39j+1)}(4_1)$ with $m=3$ relative defects $0$ vs $1$, and Whitehead-link surgeries $W_{u,u}$ vs $W_{-u,-u}$ ($u = 145j+1$) with **identical Casson invariant $u^2$** yet distinct $m=5$ defects $2$ vs $0$ (also off-resonance for $m \equiv 23 \pmod{210}$). Also corrects the reference torus-bundle defect ($Z_m(T^3) = m^2+3$ vs $m^2+2$).
  - **Prop. 3 (One-row unitarity criterion & Poincaré bound):** On any exact positive-branch reciprocal coboundary solution $B$, proves equivalence of $B = B^\dagger \iff E = \sum_j |r_j - \overline{c_j}|^2 = 0 \iff |\hat{r}(k)| = 1\;\forall k \iff |u_g| = 1\;\forall g \ne 0$, with $\sum_{g\ne 0}(\log|u_g|)^2 \le \frac{E}{16\gamma^2\sin^2(\pi/m)}$.

- **Exact Separation Certificates in $\mathcal{Z}(\mathcal{H}_3)$** — `[EXACT-ALG]`  
  - [`haagerup_two_windings.py`](./haagerup_two_windings.py): Exact finite-field reduction (`exp(2*pi*i/39) -> 9` in $\mathbb{F}_{157}$) proving that a **single double winding ($m = 2$) of probe $\pi_2$** at detector phase $+2\pi/39$ yields 12 pairwise distinct bright-port probabilities across all 12 simple anyons of $\mathcal{Z}(\mathcal{H}_3)$.
  - [`haagerup_borromean.py`](./haagerup_borromean.py): Exact SageMath computation over the degree-48 algebraic $F$/$R$-symbol field of $\mathcal{Z}(\mathcal{H}_3)$ (`arXiv:2601.20012`, SHA-256 pinned), proving that a **two-probe Borromean commutator** $ABA^{-1}B^{-1}$ of $\mu_1$ *does* distinguish $\pi_2$ from $\sigma_0$ (breaking the single-probe $\tau$ ambiguity), with exact cyclotomic coefficients $(-9,-15,-6,-12,-21,-12)$ vs $(3,3,-6,0,3,-9)$.

- **GPU Unitary $6j$ Search & 3-Manifold State-Sum Suites** — `[GPU-CAND]` `[NUM-VERIFIED]`  
  - [`haagerup_beyond43_gpu.py`](./haagerup_beyond43_gpu.py) & [`haagerup_beyond43_candidates.json`](./haagerup_beyond43_candidates.json): Float64 unitary HI candidates for **$m = 45, 47, 49, 51, 53$** (beyond GSY's certified $m \le 43$ census), each verified across all $m^4$ GSY `(C)` equations ($4.1\text{M}$–$7.89\text{M}$ equations) to residuals $5.55\times 10^{-16}$–$4.80\times 10^{-15}$ on both $A^{\mathrm{flat}}$ and $A^{\mathrm{real}}$.
  - [`haagerup_6j_gpu_experiments.py`](./haagerup_6j_gpu_experiments.py): GPU Levenberg–Marquardt Pentagon solver ($m \le 11$) + GPU Turaev–Viro $6j$ contractions on figure-eight surgeries and Hodgson–Weeks closed hyperbolic manifolds (Weeks manifold census `#0`).
  - [`haagerup_frontier_gpu.py`](./haagerup_frontier_gpu.py): 3-stage GPU $D_6$ pure-phase solver ($m \le 21$), $m=11$ $\mathrm{Aut}_5$ condensed branch (`Tr_anti = -2`), 28-anyon $\mathcal{Z}(\mathcal{H}_5)$ figure-eight invariant $J_{4_1}^{(5)}$, and closed hyperbolic state sums at $m = 9, 11$.
  - [`haagerup_gpu_t4_experiments.py`](./haagerup_gpu_t4_experiments.py): Matrix-free $O(\Delta_m \log\Delta_m)$ CUDA FFT engine reaching $m = 1001$ (**rank $1{,}002{,}004$**) for mapping-torus traces, exotic Wilson loops, and Kloosterman–Krylov Gram slopes.

---

## 2. Braided Capelli Engine, Fibonacci Anyons & Anyon Interferometry

- **The Braided Capelli–Anyon Engine for $\mathrm{SU}(n)_k$ & $p$-Adic Hecke Algebras (Theorems 1–7)** — `[ANALYTIC]` `[NUM-VERIFIED]`  
  Write-up: [`braided_capelli_anyon_engine.md`](./braided_capelli_anyon_engine.md) · Verifier: [`braided_capelli_anyon_demo.py`](./braided_capelli_anyon_demo.py)
  - Lifts the rational Yangian `qdet` / Capelli branching hub (`StatementE.lean`, `CapelliDeterminantAndBranching.lean`) to Artin's braid group and $\mathrm{SU}(n)_k$ at $q = e^{i\pi/(k+n)}$: pure-braid spectral reflection equation, Hecke $q$-antisymmetrizer $\mathrm{bdet}_q(u)$, **Sharp Verlinde Alcove Dichotomy** (`SepPoly_q` holds through $\nu_0 - \nu_{n-1} \le k$ and collides at $k+1$), braided comatrix projectors with $\mathrm{Tr}_q = 0$ on forbidden wall channels, **Single-Probe Quantum Newton Reduction** (eliminating $A_n$ even on non-semisimple $M > k$), $\mathrm{SU}(3)_3$ chiral 2nd-harmonic doubling ($V_2(\overline{\mathbf{3}}) = 2V_2(\mathbf{3}) = 1$) & octet $\mathbf{8}$ ghost revival ($V_1 = V_2 = 0, V_3 = 1$), and tri-modal unification at $q = p^{1/2}$ recovering Manin's Tamagawa volume $\zeta(2)\cdots\zeta(n)$.

- **Minimal Single-Species Multi-Winding Tomography ($\lfloor n/2 \rfloor$ Sharpness & $D(S_3)$ Obstruction)** — `[EXACT-ALG]` `[OBSTRUCTION]`  
  - [`braided_capelli_windings.py`](./braided_capelli_windings.py): Proves that in physical framing, only the first **$\lfloor n/2 \rfloor$** complex windings of one fundamental probe uniquely determine every $\mathrm{SU}(n)_k$ charge (verified exactly in $\mathbb{Q}(\zeta_{64})$ for all 35 charges of $\mathrm{SU}(4)_4$), and constructs an explicit uniform-in-level sharp counterexample pair for every $n \ge 2$ whose first $\lfloor n/2 \rfloor - 1$ fringes vanish identically.
  - [`anyon_winding_protocol.py`](./anyon_winding_protocol.py): Proves general Fourier-period ($\lfloor L/2 \rfloor$) and support-size Vandermonde ($\lfloor K/2 \rfloor$) bounds for multi-winding tomography. For $D(S_3)$ (exact $\mathbb{Q}(\zeta_6)$), proves **no single probe species** can separate all 8 simple charges with arbitrary windings (even though $D$ tensor-generates the category), and computes exact optimal multi-winding protocols (3 non-adaptive settings or adaptive depth 2 vs. 4 / depth 3 for single windings).

- **Fibonacci Anyon Charge-Selective Collision Normalizability** — `[ANALYTIC]` `[EXACT-ALG]`  
  Write-up: [`fibonacci_collision.md`](./fibonacci_collision.md) ([PDF](./fibonacci_collision.pdf), [Typst](./fibonacci_collision.typ)) · Exact verifier: [`fibonacci_collision.py`](./fibonacci_collision.py)
  - Applies characteristic-zero principalization (wonderful model of the diagonal arrangement) to $N$ identical $\mathrm{SU}(2)_3$ spin-1 Fibonacci primaries $\tau$ in a Gaussian trap with pair power $|z_i - z_j|^{-2\alpha}$:
  - Proves a **charge-selective normalizability window for all $N \ge 6$**: $\alpha_c(N, \mathbf{1}) = \frac{6N-10}{5N(N-1)} < \alpha_c(N, \tau) = \frac{6}{5N}$ (at $N=6$: **$13/75$ vs $1/5$**), with universal midpoint cloud radius $\langle R^2 \rangle = \frac{2}{5}\ell^2$ for all $N \ge 6$.
  - Proves **fusion-suppressed divergence order** at $N=5$ vacuum ($Z_{5,\mathbf{1}}(\alpha) = \Theta((1/5-\alpha)^{-2})$, removing a third geometric power via $\mathbf{1}\times\mathbf{1}\times\tau = \tau$).
  - Shows a single braid winding $U = FR^2F$ at $\alpha = 1/5$ switches a finite contact weight into $(3\phi - 4)A\log(1/\epsilon) + O(1)$ ($85.4102\%$ of a vacuum-pair control).

- **Exact Multichannel Fibonacci Braid Leakage Certificates** — `[EXACT-ALG]`  
  Script & proof: [`fibonacci_braid_certificate.py`](./fibonacci_braid_certificate.py)
  - Rescaling left-associated Fibonacci fusion paths by $\phi^{-n_{\mathrm{vac}}/2}$ places all braids in $M_d(\mathbb{Z}[e^{i\pi/5}])$ and detection operators $H = PU^{-1}QUP$ in $\mathbb{Z}[\phi]$, giving the exact norm-based lower bound $\lambda_{\min}^+(H) \ge D \ge |I|\cdot(\phi+\sqrt{\phi})^{-2Lr}$ and prime-reduction rank preservation for $p \nmid I$.
  - Concrete 6-strand certificate: rank $r = 2$, $\mathrm{Tr}(H) = -237 + 147\phi$, $D = 5867 - 3626\phi$, rational norm $I = 71$ (rank drops mod $71$ at $z = 14$, stays $2$ at $z = 17$).

- **An Anyon Fringe as a One-Sided Test for Dedekind GRH ($X^3 - X - 1$)** — `[ANALYTIC]` `[EXACT-ALG]`  
  Write-up: [`frobenius_fringe_window.md`](./frobenius_fringe_window.md) ([PDF](./frobenius_fringe_window.pdf), [Typst](./frobenius_fringe_window.typ)) · Exact verifier: [`frobenius_fringe_window.py`](./frobenius_fringe_window.py)
  - Uses electric probe $C$ in $D(S_3)$ to define nonnegative weights $b(p^m) = 4|W_m|^2 \in \{4,0,1\}$ matching $H(s) = \zeta(s)L(s,\epsilon)L(s,V)$ for the splitting field $K$ of $X^3 - X - 1$ (Hilbert class field of $E = \mathbb{Q}(\sqrt{-23})$).
  - Proves equivalence of GRH($\zeta_K$) to one-sided dyadic upper bounds $B(x) \le C_\varepsilon x^{1/2+\varepsilon}$ on arbitrarily large windows $[Y, Y^{1+\delta}]$, and (assuming GRH($\zeta_E$)) to a one-sided lower bound on primes represented by $a^2 + ab + 6b^2$.
  - Rigorously certifies via outward-rounded integer intervals that **$B(x) \le 1.20\sqrt{x}$** and **$S_0(x) \ge (x\log 2)/3 - 1.06\sqrt{x}$** for every real $x \in [1024, 32768]$ (all $b(p^m)$ checked against $\eta(z)\eta(23z)$ through $65{,}536$).

---

## 3. Quantum Algorithms: IDQI & Q-WBY

- **Collaborative Interleaved Decoded Quantum Interferometry (IDQI)** — `[ANALYTIC]` `[NUM-VERIFIED]`  
  Write-up: [`idqi_quantum_algorithm.md`](./idqi_quantum_algorithm.md) · Simulator: [`idqi_demo.py`](./idqi_demo.py) · Figure: [`idqi_performance.png`](./idqi_performance.png)
  - Quantum algorithm for **Nonlinear Multi-Polynomial Intersection (NMPI)** pushing dual syndrome decoding past both the half-distance barrier $\frac{1}{2}R$ (standard DQI) and the Guruswami–Sudan Johnson barrier $1 - \sqrt{1-R}$ to **$\frac{r}{r+1}R \to R$** (Singleton limit) using pure linear-algebra collaborative Hankel decoding (zero list decoding; depth-1 Hadamard inverse QFT over $\mathbb{F}_{2^t}$).
  - Constructs explicit zero-oracle $\kappa$-Fourier-flat predicates (Maiorana–McFarland bent predicates with exact $\kappa = 1$; prime-field norm/QR predicates with $\kappa < 1 + 2p^{-r/2}$), proving $O(\ell^2 q^{-\Delta})$ bad-syndrome mass, semicircle score guarantee, and an unconditional oracle separation at $r = \Theta(\log m)$.
  - Verified via exact **18-qubit ($262{,}144$-state)** simulation on $\mathbb{F}_8^2$ ($m=7, k=3, r=2$: IDQI $\ell=2$ scores $75.42\%$ vs standard DQI $63.41\%$ and classical interpolation $67.86\%$) and $p=61, m=50, k=26$ collaborative decoding ($100\%$ unique decode up to $t = 23/50 = 1.77\times k/2$, $99.84\%$ score at $r = 8$).

- **Quantum Seesaw–Weil–Yangian–Bost Algorithm (Q-WBY)** — `[ANALYTIC]` `[NUM-VERIFIED]`  
  Write-up: [`qwby_quantum_algorithm.md`](./qwby_quantum_algorithm.md) · Simulator: [`qwby_level389_demo.py`](./qwby_level389_demo.py) · Figure: [`qwby_level389_results.png`](./qwby_level389_results.png)
  - Operationalizes five engines from the Lean RH/GRH formalization on supersingular isogeny graphs / Brandt modules $M_2(\Gamma_0(p))$: zero-Eisenstein cuspidal state prep, moving-cutoff Weil explicit-formula Hamiltonian $\widehat{S}(X)$ (separating BSD analytic ranks by $\frac{1}{2}(\log X)^2$), QSVT Chebyshev spectral filtering, and multi-copy Yangian $Y(\mathfrak{gl}_2)$ quantum-determinant / Fock-Gram permanent projectors ($p_\Lambda = \det(G)/a!$, $p_{\mathrm{Sym}} = \mathrm{perm}(G)/a!$) for multiplicity and Bost–Arakelov slope certification.
  - Verified on the **exact 33-dimensional Brandt module at level $p = 389$**: isolates unique rank-2 curve `389a1` to **$99.99999761\%$ fidelity** (recovering $a_2=-2, a_3=-2, a_5=-3, a_7=-5$), and exact $a=3$ ($35{,}937$-dim) circuits certify uniqueness via $p_\Lambda = 6.68\times 10^{-16}, p_{\mathrm{Sym}} = 1.000000$ while certifying $\dim \ge 3$ in Ranks 0 and 1. Includes an honest complexity table distinguishing exponential speedups (positive-density sectors/moments) from quadratic speedups (singleton high-rank isolation).

---

## 4. Tensor-Network Holography: Euclidean Tensor Price & Vector Bit Threads

- **Euclidean Tensor Price, Discrete Ryu–Takayanagi, and Vector Bit Threads** — `[ANALYTIC]` `[NUM-VERIFIED]`  
  Write-up: [`euclidean_rt_note.md`](./euclidean_rt_note.md) ([PDF with CeTZ figures](./euclidean_rt_note.pdf), [Typst source](./euclidean_rt_note.typ))
  - **Bulk-embedding bound (Thm. 1 & Prop. 2):** For any tensor network state $|\Psi_G\rangle$ over any field $k$, $H(|\Psi_G\rangle; \mathbf{x}_\partial) \le \mathcal{A}_{\mathrm{RT}}(G; \mathbf{x}_\partial) := \inf_{\mathbf{x}_{\mathrm{int}}} \sum_e (\log_2 D_e)\|x_u - x_v\|_2$, specializing verbatim at $d=1$ to discrete Ryu–Takayanagi $S_0(A) \le \min_{\gamma_A} \mathrm{Area}(\gamma_A)$.
  - **Vector bit-thread duality (Thm. 3):** Fenchel/Sion dual replaces scalar bit threads with a single divergence-free $\mathbb{R}^d$-valued flux field ($\|f_e\|_2 \le \log_2 D_e$, $1$-harmonic Fermat–Weber equilibrium at bulk vertices).
  - **Benchmarks & exact saturation:** 4-leg 2-unitary / perfect tensor saturates the 4-star ($H = \mathcal{A}_{\mathrm{RT}} = 2\sqrt{2}$), whereas 3-party GHZ has strict deficit ($1.5 < \sqrt{3}$); exact `Hex-19` solutions ($9 + 2\sqrt{3}$ on 3-region triangle with bulk snapping; $6(1+\sqrt{3}+\sqrt{6}-\sqrt{2})$ with inner radius $1/\sqrt{3}$ on 12-leg circle).
  - **BDL Fractalnet bulk-throat pinching:** Separates bare graph cut $\mathcal{A}_{\mathrm{RT}}(G_n; L, R) = 2^n$ from storage-phase physical price $H(\hat{K}_n; L, R) = 1$ (`COPY`/`PARITY` effective tree under positive stochastic RG $\mathcal{G}_\ell^+$) and exterior phase $0$ (discrete Hawking–Page disconnect), plus a well-defined RG-monotone thermodynamic limit $H_\infty(\mu; \mathbf{x})$.

---

## 5. Structural Atlas & Simplification of the 175,187-File Lean 4 RH/GRH Formalization

Read-only cartography, standalone-engine extraction, and simplification audits of **Levent Alpoge & Claude's 175,187-file Lean 4 RH/GRH proof** (`lean/src/`, unpackable from `lean.tar.gz.part01`–`part14`, accompanied by [`remark.pdf`](./remark.pdf)).

- **Structural Atlas (`atlas/`)** — `[LEAN-AUDIT]` `[OBSTRUCTION]`  
  - [`atlas/stage0_graph_map.md`](./atlas/stage0_graph_map.md): Mechanical import-DAG map of all 175,187 `.lean` modules (0 unreachable from `Main.lean`, 0 `sorry`, 0 top-level `axiom`), anchor cone sizes, and top cross-subsystem hubs (`RealPlaceAnalysis.StatementE`, `SatakeDualWeyl.Statement`, `FormalDegreeBessel.StatementDS`).
  - [`atlas/00_architecture_spine.md`](./atlas/00_architecture_spine.md): End-to-end 6-step architecture spine, synchronized scale budget ($b = e^{x^\varepsilon}, m \approx x^{1/2-\varepsilon/16}, n \approx x^{2+8\varepsilon}, k \approx x^{9/2+10\varepsilon}, t \le x^{401}$), and discovery that `EveryCharacterE` (`hypsE₂`) has 0 callers while the live assembly runs through `ThirdPlaceSeries/` (`HypsAlt`).
  - [`atlas/01_standalone_engines_and_pressure_points.md`](./atlas/01_standalone_engines_and_pressure_points.md): Inventory of **18 standalone reusable formal math engines** inside `lean/src/` (including 499-file / 140,709-line Kollár characteristic-0 resolution of singularities, 227-file Stein Riemann-domain $L^2$-$\bar\partial$/Skoda/point-OT library, torsion-free nef arithmetic Hilbert–Samuel, Stuhler–Grayson HN slopes, Yangian `qdet`/quantum comatrix, and lacunary Lie-algebra rank extraction `DivWCoreLac`) plus 6 pressure points.
  - **10 Field Notes (`atlas/field_notes/`):**
    - [`01_grh_endgame_and_links.md`](./atlas/field_notes/01_grh_endgame_and_links.md) — `plugAll`, Landau window `formB`, huge-conductor twist trick, Fourier isolator, 11-hypothesis Bost slope engine, 9 links.
    - [`02_yangian_fock_real_places.md`](./atlas/field_notes/02_yangian_fock_real_places.md) — Yangian RTT/`qdet`, $2\times 2$ Weyl RTT, Hermitian tower, `PieriBlockIdeals` (with $\ell=13$ counterexample), `SiegelMassRatio`.
    - [`03_hypsE2_theta_and_interpolation.md`](./atlas/field_notes/03_hypsE2_theta_and_interpolation.md) — `ThirdPlaceSeries/HypsAlt` live path, 2D Fock theta grids, `RealInputE` archimedean branching, primes $2,3$.
    - [`04_automorphic_window_vwin.md`](./atlas/field_notes/04_automorphic_window_vwin.md) — `VWin` prime-uniform $\mathrm{Sha}^1$ bound, why `401`, single-integer trace product `LemmaM`, `GSp_4` patching, pigeonhole window.
    - [`05_covolume_arakelov_heights.md`](./atlas/field_notes/05_covolume_arakelov_heights.md) — `CovolX`, `goodBadCut`, level-$15^e$ covers, `DeepStR`, Kollár resolution, Riemann-domain $L^2$-$\bar\partial$, arithmetic Hilbert–Samuel.
    - [`06_galois_theta_parseval_and_llc.md`](./atlas/field_notes/06_galois_theta_parseval_and_llc.md) — `Row0b`, `DivWCoreLac`, two-lift Parseval subtraction (`TLiftK`/`PPeelOne`), `RecTExists` dummy wild LLC bypass.
    - [`07_linkS_inner_mechanism.md`](./atlas/field_notes/07_linkS_inner_mechanism.md) — `LinkS` proved bounds ($\eta_0 = b^{-6}$ vs cosmetic $\exp(-x^{\varepsilon/8})$), `T_win` $\Gamma^2$ scaling, `OffK0Closed`.
    - [`08_codeUpF_and_rank_wall.md`](./atlas/field_notes/08_codeUpF_and_rank_wall.md) — `CodeUpF` / `designS` word injection into $\{0,1\}^{k-2}$ and origin of the $m^5 f \implies n \ge 2m^4 x^{4\varepsilon+\tau}$ rank wall.
    - [`09_attacking_m5_bessel_bottleneck.md`](./atlas/field_notes/09_attacking_m5_bessel_bottleneck.md) — Three independent origins of $b^{O(m^5 f)}$ in `theoremBRotated` + counterfactual rank table.
    - [`10_cm_qi_gems_divw_and_frames.md`](./atlas/field_notes/10_cm_qi_gems_divw_and_frames.md) — Audit of `DivWCoreLac` & frame lemmas: **proves `DivWCoreSidon` is false** via explicit disconnected $U(1)^3 \rtimes \mathbb{Z}/3$ counterexample ($N=5, n=4$), and sharpens `SharpRecursion`'s constant $12.5\times$ from **$80$ down to optimal $e^2 - 1 \approx 6.389$**.

- **Eliminating Behrend's Sphere-Averaging Theorem with an Explicit Paraboloid ($C = 32 \to 6$)** — `[ANALYTIC]` `[LEAN-AUDIT]` `[OBSTRUCTION]`  
  Write-up: [`behrend_replacement_note.md`](./behrend_replacement_note.md) · Standalone Lean 4 drop-in: [`paraboloid_thick_exists.lean`](./paraboloid_thick_exists.lean) · Figures: [`behrend_kill_minimal.png`](./behrend_kill_minimal.png), [`behrend_kill_twitter.png`](./behrend_kill_twitter.png)
  - Proves `ThickExists.lean` is the *sole* caller of `Behrend.*` in the 175k-file repo. Replaces Behrend sphere-averaging with an explicit variable-dimension ($S = \lfloor \sqrt{\log n / \log L}\rfloor$) base-$Q$ paraboloid, proving `HostThickExists` **verbatim** with zero downstream edits, a 1-line pure-$\mathbb{Z}$ identity for `NoRel`, and sharpening the constant from **$C = 32$ to $C = 6$** (numerical worst case $5.7212$).
  - **Obstruction (`NoRel` / `ro ≤ 2` stays):** Proves two genuine $p$-adic Wach-module obstructions at length 3 (`U-D-U` linear valuation jump $\Delta \propto b$ verified in $\mathbb{Z}_3[X]/(p_1^b)$; `D-U-U` `LemmaCValR` denominator collapse).

- **Minimizing / Killing the Iwasawa Tower & Behrend Set (3-Track Audit)** — `[LEAN-AUDIT]` `[OBSTRUCTION]`  
  Reports: [`kill_tower_astra_report.md`](./kill_tower_astra_report.md) · [`kill_tower_fable_report.md`](./kill_tower_fable_report.md) · [`kill_tower_gemini_report.md`](./kill_tower_gemini_report.md)
  - Proves the existing proof architecture forces quadratic leading tower degree $H_{\min}^{\mathrm{PageN}} = 2^{\lceil (2+8\varepsilon)\log_2 x\rceil}$ (sharp leading exponent $\alpha = 2$ locked independently by `SizeKRel` / `m^4 ≤ 2n` / `SizeOrders`, with a hard Chebotarev floor $\alpha \ge 1/2$ even after removing rank walls), whereas **Engine 1 (`VWin`) already works at constant layer $e = 2$** and `IncomingBound` LP holds down to $d = 2$.
  - Proves why intervals, cosets, and Bernoulli sampling fail `NoRel` (including Prop. 0 showing `IsFlow` max-flow loses exact $B/\ell^{e_1+e_2}$ on a 3-chain) and why non-$2$-power conductors break `ShortOrdLarge` (e.g., prime $1093$ with $3^7 \equiv 1$).

---

## 6. Beyond Dirichlet GRH: Totally Real/CM ERH, Wall 1 ($\mathbb{Q}(\sqrt[3]{2})$) & $\mathrm{GL}_2$ Barriers

- **Extending Dirichlet GRH to ERH for Arbitrary Totally Real & CM Number Fields** — `[ANALYTIC]` `[LEAN-AUDIT]`  
  Write-up: [`erh_totally_real_note.md`](./erh_totally_real_note.md)
  - 5-step mathematical blueprint lifting the CM-host engine to arbitrary (non-abelian, non-solvable, e.g. even $A_5$) totally real and CM fields: non-abelian Galois CM host $G = E_0 \times A_0 \times \Gamma$, conjugacy thick-set averaging onto permutation characters $\pi_F$, Artin-conjecture-free `ThinScales` via Brauer induction, quadratic-twist `PairGood` via Kowalski–Michel / Heath-Brown zero density, and non-abelian `HypV` via Brauer lattice direct summands (remaining step: lifting Engine 1 from $\mathbb{Q}$ to fixed totally real subfields $F_i$). Explicitly identifies the **Albert–Weil barrier** blocking mixed-signature fields like $\mathbb{Q}(\sqrt[3]{2})$.

- **Frontier A & Frontier B: Arithmetic RTF and Spectral Barriers for $\mathrm{GL}_2$ Grand RH** — `[ANALYTIC]` `[OBSTRUCTION]` `[LEAN-AUDIT]`  
  Reports: [`frontier_a_report.md`](./frontier_a_report.md) · [`frontier_b_report.md`](./frontier_b_report.md)
  - **Explicit Gross–Zagier counterexample on $X_0(32)$:** For $E_0: y^2 = x^3 - x$ over $K = \mathbb{Q}(\sqrt{-7})$, $a_{41}(E_0) = 10$ yet the local intersection term at $41$ is **$\langle c, T_{41} d\rangle_{41} = 0$** while at $3$ it is **$-4\log 3$** (refuting naive prime-by-prime arithmetic RTF positivity).
  - **Two survival theorems:** Exact bounded-height GRH criterion for $E_0$ ($\sup_{X\ge 2}\widehat{h}((B_X - \kappa\log X)P) < \infty$ for $P = (2,\sqrt{6})$); and reduction of Weil positivity for $f_{\chi_3}, f_{E_0}, \Delta$ to single triangles $\Phi_L(v) = (L-|v|)_+$ via eta-product positivity.
  - **Spectral barriers:** Audit of `lean/src/` Bessel RTF (gives only column orthogonality, never $\log p$); sharp Sato–Tate positivity barrier $b_1 \le 2b_0$ across all Newton–Thorne $\mathrm{Sym}^m(\pi_f)$; exact stationary-phase Petersson + Dirichlet GRH analysis on Ramanujan's $\Delta$ formulating **Zero-Resonance Duality**.

- **Wall 1 Deep-Dive: $F = \mathbb{Q}(\sqrt[3]{2})$, $L_0 = \mathbb{Q}(\sqrt[3]{2}, \zeta_3)$, $f_{\chi_3}(z) = \eta(6z)\eta(18z)$ (Rounds 2 & 3)** — `[ANALYTIC]` `[EXACT-ALG]` `[OBSTRUCTION]`  
  Reports: [`wall1_astra_report.md`](./wall1_astra_report.md) · [`wall1_gemini_report.md`](./wall1_gemini_report.md) · [`wall1_r3_astra_report.md`](./wall1_r3_astra_report.md) · [`wall1_r3_gemini_report.md`](./wall1_r3_gemini_report.md)
  - **Local $p$-adic detection solved via two independent CM constructions:**
    1. *Ordinary-prime formal homomorphism (Astra):* Between $E_0: y^2=x^3-2$ and $E_1: y^2=x^3-8$, $h = \ell_1^{-1}\circ\ell_0 = z - \frac{3}{7}z^7 + O(z^{13}) \in \mathbb{Q}[[z]]$ has exact prime-to-$6$ $N$-jet denominator **$d_N = \prod_{\text{3-cycle } p} p^{v_p(N!)}$** (e.g., $d_{31} = 7^4\cdot 13^2\cdot 19$, no factor of $31$), and coarse branch germ $K(S) = h(\sqrt{S})^2$ has exact denominator $d_{2N}$.
    2. *Supersingular-prime indefinite trace bundle on $E_K^3$ (Gemini):* Signature-$(2,1)$ trace-form meromorphic quotient $G_H$ along the $\sqrt[3]{2}$-eigendirection gives exact linear $p$-adic valuation $(\frac{2}{3} - \frac{1}{3}b_{f_{\chi_3}}(p))\frac{k}{p} + O(k/p^2)$ across all primes $p \equiv 3\bmod 4$ (verified in exact rational arithmetic to $k = 100$).
  - **Global equivalence & unconditional two-sided oscillation:** Under RH($\zeta$) + GRH($\chi_{-3}$), Wall 1 is equivalent to a square-root error in the 3-cycle part of $\binom{2n}{n}$; 128-bit ball-arithmetic certification of the first zero ($\gamma \approx 2.8216141$) gives unconditional $\Omega_\pm(\sqrt{x})$ oscillations with explicit constants ($\pm 0.11$ for primes, $\pm 0.03$ for $E_n$).
  - **Dormant $\mathrm{PGL}_2$-opers & parabolic bundle Verschiebung (Round 3):** Exact dormant oper equation $c^{(p-1)/2} = H_p(E_b)$ on $(\mathbb{P}^1, \{\infty, x^3=2\})$ whose $\mu_{(p-1)/2}$-torsor isomorphism class detects 3-cycle primes (even at $p=19$ where orbit sizes match), plus explicit genus-3 double-cover / Quot models on the 4-marked torus $(E', E'[2])$.
  - **Sharp global obstructions mapped:** Trace forms $H_\gamma$ on $E_K^3$ are never positive definite ($H^0 = 0, H^1 \ne 0$); Zwegers indefinite theta completion $\Theta_H$ is entire of order 2 but mock-modular (transcendental CM jets); Kubota–Patterson $\theta_3$ bilinear cubic sieve suffers exact reciprocity cancellation $\overline{(\frac{m}{n})_3}(\frac{m}{n})_3 = 1$; KZ/KZB cross-ratio $\lambda = -\omega^2$ is independent of $2$; finite-radius Archimedean barrier $1\cdot N\log N$ persists on both $h(z)$ and $K(S)$.

---

## 7. Arithmetical Physics (Manin Lattice Demo) & External Preprint Scout

- **Manin Lattice Numerical Companion** — `[NUM-VERIFIED]` `[EXACT-ALG]`  
  Script: [`manin_lattice_demo.py`](./manin_lattice_demo.py) · Full output log: [`manin_lattice_demo.log`](./manin_lattice_demo.log) · Figure: [`manin_lattice_demo.png`](./manin_lattice_demo.png)
  - 34-digit verification of Chowla–Selberg / Lean `ClassMean` across 14 discriminants ($d = 3 \dots 10007$, $h \le 77$, max diff $3.7\times 10^{-34}$).
  - Exact Ewald vs. $L$-function match for 2D Coulomb log-gas / vortex lattices (triangular $g = -1.3211174284\dots$, square $g = -1.3105329259\dots$) and 2D $1/r$ Wigner crystal (shear modulus $\mu = 0.245064474\,e^2 n^{3/2}$, KTHNY $\Gamma_m = 78.71094$).
  - Computes the same physical energies directly from primes $\le 10^9$ via Lean's `ASK` smoothing (error $+2.00\times 10^{-7}$ at $d=3$) and from critical-line zeros ($0 < \mathrm{Im}\rho < 300$), plus exact rational Hurwitz numbers $H_a$ up to $a = 1200$ confirming $v_p(H_{1200}) \approx 1200\,p/(p^2-1)$ on primes $p \equiv 3 \pmod 4$.

- **Technical Scout Report on External `openai-math` Release (Oct 2026)** — `[LEAN-AUDIT]` (literature audit)  
  Report: [`openai_math_scout_report.md`](./openai_math_scout_report.md)
  - Surveys 372 families (719 unrefereed preprints) and deep-dives into 17 LaTeX preprints relevant to `incandescent` (including a line-by-line check of the 7-page elementary biquadratic Landau–Siegel determinant, $\mathrm{Re} s > 11/12$ and $7/8$ Quasi-RH over $\mathbb{Q}(\sqrt{-3})$, Patterson's cubic Gauss-sum first moment, CM Hodge / Milne rationality, Crouzeix conjecture, Laughlin/Haldane gaps, and $\mathrm{Ver}_{p^n}$).

---

## 8. Third-Party Reference Materials Included in This Repository

The following files are **external source / reference materials** (not original results authored here) kept in the folder as primary inputs for the audits and scripts above:

| File(s) | Attribution & Description |
|---|---|
| `lean.tar.gz.part01`–`part14` (unpacks to `lean/`, gitignored) | **Levent Alpoge & Claude's Lean 4 (`v4.33.1`) RH / Dirichlet GRH proof** (175,187 `.lean` files under `lean/src/`, `Main.lean`, `Statements.lean`). Unpack locally with `cat lean.tar.gz.part* \| tar -xzf -` to follow relative `lean/src/...` citations in [`atlas/`](./atlas/) and [`behrend_replacement_note.md`](./behrend_replacement_note.md). |
| [`remark.pdf`](./remark.pdf) | 4-page informal chronology/remark (Levent Alpoge, working with Claude, Nov 2026) accompanying `lean/`. |
| [`2609.25185v1.pdf`](./2609.25185v1.pdf) | Terry Gannon, Andrew Schopieray, and Harshit Yadav, *"On Haagerup–Izumi Fusion Categories"*, `arXiv:2609.25185v1` (Sep 2026). Reference for the reciprocal phase parametrization and $m \le 43$ table in [`haagerup_capelli_engine.md`](./haagerup_capelli_engine.md) and [`haagerup_order_29.md`](./haagerup_order_29.md). |
| [`manin_reflection.pdf`](./manin_reflection.pdf) | Yu. I. Manin, *"Reflections on Arithmetical Physics"* (*Selected Papers of Yu. I. Manin*, World Scientific, pp. 518–528). Inspiration for [`manin_lattice_demo.py`](./manin_lattice_demo.py) and [`braided_capelli_anyon_engine.md`](./braided_capelli_anyon_engine.md). |
| [`the-music-of-the-primes.pdf`](./the-music-of-the-primes.pdf) | Alessandro Maria Masullo, *"The Music of the Primes"* (940 pp., external manuscript). |

---

## Reproducing the Verification Scripts

Most CPU scripts require only Python 3 (standard library, or `numpy`, `scipy`, `sympy`, `mpmath`, `matplotlib`). GPU scripts require PyTorch with CUDA (tested on NVIDIA T4) and `snappy` (3-manifold SnapPy). `haagerup_borromean.py` requires SageMath.

```bash
# Pure standard-library / lightweight CPU exact certificates
python3 frobenius_fringe_window.py
python3 haagerup_two_windings.py
python3 fibonacci_collision.py

# SymPy / NumPy / mpmath exact & numerical verifiers
python3 fibonacci_braid_certificate.py
python3 braided_capelli_windings.py
python3 anyon_winding_protocol.py
python3 braided_capelli_anyon_demo.py
python3 haagerup_capelli_demo.py
python3 idqi_demo.py
python3 qwby_level389_demo.py
python3 manin_lattice_demo.py

# SageMath exact Borromean certificate (fetches 3 MiB pinned CSV archive on first run)
sage -python haagerup_borromean.py /tmp/haagerup-borromean-input --fetch
```

---

## Index Keywords

`Haagerup-Izumi fusion categories`, `Drinfeld center Z(H_3)`, `Z(H_m)`, `golden eigenvalue order 29`, `Caratheodory-Toeplitz minimal polynomial`, `Kramers-Wannier 2D-DFT Morita duality`, `Turaev-Viro state sum Weeks manifold`, `Seifert homology sphere Casson obstruction`, `stabilizer Renyi entropy magic 6j`, `punctured CAZAC`, `Borromean anyon interferometer`, `Braided Capelli quantum determinant`, `Verlinde alcove dichotomy`, `Iwahori-Hecke q-antisymmetrizer`, `Fibonacci anyon collision normalizability`, `SU(2)_3 WZW chiral blocks`, `multichannel braid leakage Z[phi]`, `D(S_3) Dedekind GRH Landau window`, `x^3 - x - 1 Hilbert class field`, `Decoded Quantum Interferometry IDQI`, `collaborative interleaved Reed-Solomon`, `Maiorana-McFarland bent predicates`, `Q-WBY quantum algorithm`, `supersingular isogeny graph Brandt matrices`, `elliptic curve 389a1`, `Euclidean tensor price`, `discrete Ryu-Takayanagi`, `vector bit threads`, `BDL Fractalnet bulk-throat pinching`, `Lean 4 RH GRH formalization atlas`, `Behrend set explicit paraboloid`, `HostThickExists`, `DivWCoreLac`, `DivWCoreSidon counterexample`, `SharpRecursion optimal constant`, `Extended Riemann Hypothesis totally real CM`, `Q(cbrt(2)) formal homomorphism jet denominator`, `dormant PGL_2-opers`, `Zwegers mock indefinite theta`, `Gross-Zagier X_0(32) counterexample`, `Petersson zero-resonance duality`, `Manin arithmetical physics Ewald Wigner crystal`.
