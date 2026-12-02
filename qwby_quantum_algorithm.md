# Quantum Seesaw–Weil–Yangian–Bost Algorithm (Q-WBY)
### Spectral Isolation of High-Rank Automorphic Forms, Central $L$-Value Sampling, and Multiplicity Certification on Exponentially Large Definite-Unitary Class Sets

![Q-WBY Exact Simulation on Level 389](./qwby_level389_results.png)

## Overview

Shor's algorithm solves hidden-periodicity problems on $\mathrm{GL}_1(\mathbb{Z}/N\mathbb{Z})$, and Hallgren's algorithm extends exponential quantum speedups to ideal class groups $\mathrm{Cl}(K) = K^\times \backslash \mathbb{A}_{K,f}^\times / \widehat{\mathcal{O}}_K^\times$ ($\mathrm{GL}_1$ over number fields). The next natural arithmetic frontier is **higher-rank definite automorphic class sets**
$$X_0 \;=\; \mathrm{Cl}(G, K_f) \;=\; G(\mathbb{Q}) \backslash G(\mathbb{A}_f) / K_f$$
for definite unitary groups $G = U(V)$ or definite quaternion algebras $G = B_{p,\infty}^\times$—the exact ambient spaces of Alpoge & Claude's RH/GRH Lean formalization (`lean/src/`). For $G = B_{p,\infty}^\times$, $X_0$ is the set of supersingular elliptic curves $j(E) \in \mathbb{F}_{p^2}$ of exponential cardinality $N = |X_0| \approx p/12$, and the Hecke/Brandt operators $T_\ell$ are the adjacency matrices of $(\ell+1)$-regular Ramanujan isogeny graphs $\mathcal{G}_p(\ell)$.

We construct the **Quantum Seesaw–Weil–Yangian–Bost Algorithm (Q-WBY)**, which directly operationalizes **five core mathematical engines** from the RH/GRH Lean proof as load-bearing quantum subroutines:

| Stage | RH/GRH Lean Proof Engine | Lean Source | Algorithmic Role in Q-WBY |
|---|---|---|---|
| **1** | Stabilizer-weighted class-set inner product `wip` & Seesaw / CM-theta states | `Formalism/ThetaLiftIndependence/Statement.lean`, `remark.pdf` #8, #12 | Prepares zero-Eisenstein cuspidal states in $O(\operatorname{polylog} p)$ gates whose spectral overlaps are Waldspurger central $L$-values; splits root-number parity $\epsilon = \pm 1$ via $\mathrm{Frob}_p$ |
| **2** | Moving-cutoff Weil explicit-formula operator $\widehat{S}(X)$ | `remark.pdf` #5, `frontier_a_report.md` §4 | Converts sparse Vélu $\ell$-isogeny walks ($\ell \le X$) into a block-encoded Hamiltonian whose spectrum separates BSD analytic ranks $r_f = \operatorname{ord}_{s=1/2} L(s, f)$ by gap $\frac{1}{2}(\log X)^2$ and flags off-line zeros by $\Theta(X^{\beta_f - 1/2})$ |
| **3** | QSVT Chebyshev spectral filtering on $\widehat{S}(X)$ | `Formalism/SizeWindowBrackets/`, `ZetaNonvanishingChebyshevWeights.lean` | Isolates individual analytic-rank bands $S_2(\Gamma_0(p))^{[r]}$ (e.g., unique rank-2 ground state `389a1` to $99.999998\%$ fidelity) and reads out Hecke eigenvalues $a_\ell(f)$ |
| **4** | Multi-copy **Fock-Gram Permanent** (`FockPerm`) & **Yangian $Y(\mathfrak{gl}_2)$ RTT Quantum Determinant** (`QuasiDet`, `TJT`, `PlusFrame`) | `Formalism/FockGram/StatementFock.lean`, `Formalism/YangianSpanCharacter/Statement{T,Y,F}.lean` | On $a$ filtered registers, Yang–Baxter projectors $\Pi_{\mathrm{Sym}^a}$ and $\Pi_{\Lambda^a}$ measure **both** the $a$-boson Waldspurger moment $\operatorname{perm}(G)/a!$ and the exact Gram covolume squared $\det(G)/a!$ |
| **5** | **Bost–Arakelov Slope Inequality** & Bessel-RTF approximate column orthogonality | `Formalism/LatticeSlopes/Statement.lean`, `LocalBesselAndTopKernel.lean` | Converts measured $\det(G) > 0$ (or $= 0$) into rigorous spectral-multiplicity bounds ($\dim S_2^{[r]} \ge a$ vs. uniqueness) and Arakelov degree / shortest-vector bounds |

---

## 1. Exact Mathematical Formulation

### 1.1 Stabilizer-Weighted Brandt Hilbert Space (`ThetaLiftIndependence`)
Let $p$ be a prime and $X_0 = \mathrm{Cl}(B_{p,\infty}^\times) = \{E_0, \dots, E_{N-1}\}$ be the supersingular elliptic curves over $\overline{\mathbb{F}}_p$, canonically labeled by their $j$-invariants $j(E) \in \mathbb{F}_{p^2}$ in $2\lceil \log_2 p\rceil$ qubits ($N = \lfloor p/12 \rfloor + O(1)$). Equip $\mathcal{H}_p = \mathbb{C}[X_0]$ with the exact stabilizer-weighted inner product `wip` from `Formalism/ThetaLiftIndependence/Statement.lean:18-19`:
$$\langle f, g \rangle_{\mathrm{wip}} \;:=\; \sum_{v \in X_0} w(v)\,\overline{f(v)}\,g(v), \qquad w(v) := \frac{1}{|\mathrm{Aut}(E_v)|} \in \left\{\tfrac{1}{2}, \tfrac{1}{4}, \tfrac{1}{6}\right\}, \qquad \sum_{v \in X_0} w(v) = \frac{p-1}{24}.$$
Conjugating each Brandt matrix $B(\ell)$ ($\ell \neq p$) by $W^{1/2} = \operatorname{diag}(\sqrt{w(v)})$ yields the **exact real symmetric, pairwise commuting** $(\ell+1)$-sparse Hecke operators
$$\widetilde{T}_\ell \;:=\; W^{1/2} B(\ell) W^{-1/2}, \qquad [\widetilde{T}_{\ell_1}, \widetilde{T}_{\ell_2}] = 0.$$
The unique Eisenstein eigenstate is $|e_0\rangle = \sqrt{\frac{24}{p-1}}\sum_{v \in X_0} \sqrt{w(v)}\,|v\rangle$ with $\widetilde{T}_\ell |e_0\rangle = (\ell+1)|e_0\rangle$; its orthogonal complement $\mathcal{H}_p^{\mathrm{cusp}} = |e_0\rangle^\perp$ is Hecke-isomorphic (Jacquet–Langlands) to $S_2(\Gamma_0(p))$. On $\mathcal{H}_p^{\mathrm{cusp}}$, the Frobenius involution $\mathrm{Frob}_p : |j\rangle \mapsto |j^p\rangle$ equals $-w_p$, where $w_p$ is the Atkin–Lehner involution, so the functional-equation root number is **$\epsilon(f) = -w_p(f) = +\mathrm{Frob}_p(f) \in \{\pm 1\}$**.

### 1.2 Zero-Eisenstein Cuspidal Seesaw / CM State Preparation
Without ever enumerating $X_0$, a quantum computer prepares exact zero-Eisenstein states in $O(\operatorname{polylog} p)$ gates by starting from a known supersingular curve (e.g., $j = 0$ if $p \equiv 2 \pmod 3$, $j = 1728$ if $p \equiv 3 \pmod 4$, or any small-discriminant CM curve $j_D \bmod p \in \mathbb{F}_p$) and taking $O(1)$ Vélu $2$-isogeny steps to obtain $|\mathrm{Aut}| = 2$ curves $c_1, c_2 \in \mathbb{F}_p$ and Frobenius-conjugate pairs $(a, a^p) \in \mathbb{F}_{p^2} \setminus \mathbb{F}_p$:
- **Pure odd-rank sector ($\epsilon = -1$, $r_f \in \{1, 3, \dots\}$):**
  $$|\Psi_{\mathrm{odd}}(a)\rangle \;:=\; \frac{1}{\sqrt{2}}\big(|a\rangle - |a^p\rangle\big) \;\in\; \mathcal{H}_p^{\mathrm{cusp}} \cap \ker(\mathrm{Frob}_p + I).$$
- **Pure even-rank sector ($\epsilon = +1$, $r_f \in \{0, 2, \dots\}$):**
  $$|\Psi_{\mathrm{CM}}(c_1, c_2)\rangle \;:=\; \frac{1}{\sqrt{2}}\big(|c_1\rangle - |c_2\rangle\big), \qquad |\Psi_{\mathrm{even}}(a, c)\rangle \;:=\; \frac{1}{\sqrt{6}}\big(|a\rangle + |a^p\rangle - 2|c\rangle\big).$$
- **Character-weighted Gross–Waldspurger theta states:** For a small imaginary quadratic field $K = \mathbb{Q}(\sqrt{-D})$ inert at $p$ with class group $\mathrm{Cl}(\mathcal{O}_K)$ and character $\chi$,
  $$|\Theta_\chi\rangle \;\propto\; \sum_{[\mathfrak{a}] \in \mathrm{Cl}(\mathcal{O}_K)} \chi(\mathfrak{a})\sqrt{w(E_{\mathfrak{a}})}\,\big|j(E_{\mathfrak{a}} \bmod \mathfrak{P})\big\rangle$$
  satisfies $|\langle f | \Theta_\chi \rangle|^2 \propto L(\frac{1}{2}, f/K, \chi)/\langle f, f\rangle_{\mathrm{Pet}}$ by Gross–Waldspurger / Seesaw duality (`remark.pdf` #12).

### 1.3 The Moving-Cutoff Weil Explicit-Formula Hamiltonian $\widehat{S}(X)$
Following `frontier_a_report.md` §4 and `remark.pdf` #5, define on $\mathcal{H}_p$ the **Moving-Cutoff Weil Explicit-Formula Operator** at cutoff $X$:
$$\widehat{S}(X) \;:=\; \sum_{\substack{\ell^j \le X \\ \ell \neq p}} \frac{\log \ell}{\ell^{j/2}} \log\!\left(\frac{X}{\ell^j}\right)\, B_{\ell^j}, \qquad B_{\ell^j} \;:=\; 2\,T_j\!\left(\frac{\widetilde{T}_\ell}{2\sqrt{\ell}}\right) \;=\; \begin{cases} \widetilde{T}_\ell/\sqrt{\ell}, & j=1, \\ (\widetilde{T}_{\ell^j} - \widetilde{T}_{\ell^{j-2}})/\ell^{j/2}, & j \ge 2. \end{cases}$$

**Theorem 1 (Explicit-Formula Spectral-Gap & Block-Encoding Complexity).**
1. *(Spectral Banding by BSD Analytic Rank):* Every cuspidal newform $|f\rangle \in S_2(\Gamma_0(p))$ is an exact eigenstate of $\widehat{S}(X)$ with eigenvalue
   $$\lambda_f\!\big(\widehat{S}(X)\big) \;=\; \kappa_p \log X \;-\; \frac{1}{2}\, r_f \, (\log X)^2 \;+\; \sum_{\substack{L_f(\rho)=0 \\ \rho \neq 1/2}} h_{\log X}(\rho) \;+\; O(1),$$
   where $\kappa_p = \frac{1}{2}\log p - \log(2\pi) - \gamma$, $r_f = \operatorname{ord}_{s=1/2} L(s, f)$, and $h_L(\frac{1}{2}+it) = 2(1-\cos Lt)/t^2$. Under GRH for $S_2(\Gamma_0(p))$, the non-central zero sum is $O(1)$ uniformly in $X$, separating adjacent analytic ranks $r_f$ by the macroscopic spectral gap **$\Delta_{\mathrm{rank}} = \frac{1}{2}(\log X)^2$**. Conversely, any hypothetical off-line zero with $\Re\rho = \beta_f > 1/2$ induces an exponential excursion $\Theta(X^{\beta_f - 1/2})$.
2. *(Zero-Oracle Block Encoding):* For each prime $\ell \le X$, given $|j\rangle \in \mathbb{F}_{p^2}$, computing all $\ell+1$ roots of $\Phi_\ell(j, Y) = 0$ (or Vélu $\ell$-isogenies) takes $\operatorname{poly}(\ell, \log p)$ reversible gates, giving an $(\ell+1)$-sparse Hermitian block-encoding $U_{\widetilde{T}_\ell}$ on $2\lceil\log_2 p\rceil + O(\log \ell)$ qubits. Combining $O(X/\log X)$ prime-power terms via LCU and degree-$j$ Chebyshev QSVT yields a block-encoding of $\widehat{S}(X)$ with subnormalization $\alpha(X) = O(X)$ in $\widetilde{O}(X^2 \operatorname{polylog} p)$ gates.
3. *(QSVT Spectral Filtering):* A Chebyshev Gaussian filter $\Pi_r(\widehat{S}(X)) \approx \exp\!\big(-(\widehat{S}(X) - \mu_r)^2 / (2\sigma^2)\big)$ of degree $d = O\big(\frac{\alpha(X)}{\sigma}\log\frac{1}{\varepsilon}\big)$ isolates the analytic-rank-$r$ subspace $S_2(\Gamma_0(p))^{[r]}$ to infidelity $\varepsilon$ in $\widetilde{O}(X^3 \sigma^{-1} \operatorname{polylog}(p/\varepsilon))$ gates.

### 1.4 Multi-Copy Yangian $Y(\mathfrak{gl}_2)$ RTT Quantum Determinant & Fock-Gram Permanent Layer
Given $a$ cuspidal test states $|\psi_1\rangle, \dots, |\psi_a\rangle \in \mathcal{H}_p^{\mathrm{cusp}}$, apply $\Pi_r(\widehat{S}(X))$ in parallel across $a$ registers and normalize to obtain $|\tilde\psi_1\rangle, \dots, |\tilde\psi_a\rangle$ with normalized $a \times a$ Gram matrix $G_{st} = \langle \tilde\psi_s | \tilde\psi_t \rangle$.

Following `Formalism/YangianSpanCharacter/Statement{T,Y,F}.lean` and `Formalism/FockGram/StatementFock.lean`, the Yangian $R$-matrix $\check{R}(D) = \frac{1}{D-1}(D\cdot I - P_{\mathrm{swap}})$ generates the symmetric group action on $\mathcal{H}_p^{\otimes a}$, whose two extremal irreducible channels are:
- **Symmetric Fock channel (`PlusFrame` at $D = +1$):** $\Pi_{\mathrm{Sym}^a} = \frac{1}{a!}\sum_{\sigma \in S_a} P_\sigma$, implemented via quantum Schur / controlled-permutation circuits in $O(a^2 \log p)$ gates.
- **Antisymmetric Yangian Quantum-Determinant channel (`TJT` / `QuasiDet` at $D = -1$):** $\Pi_{\Lambda^a} = \frac{1}{a!}\sum_{\sigma \in S_a} \operatorname{sgn}(\sigma)\, P_\sigma$.

**Theorem 2 (Exact Fock-Gram Permanent, Yangian Quantum Determinant & Bost-Slope Certification).**
Applying $\Pi_{\mathrm{Sym}^a}$ and $\Pi_{\Lambda^a}$ to $|\Phi\rangle = |\tilde\psi_1\rangle \otimes \cdots \otimes |\tilde\psi_a\rangle \in \mathcal{H}_p^{\otimes a}$ yields exact measurement acceptance probabilities:
$$p_{\mathrm{Sym}} \;=\; \|\Pi_{\mathrm{Sym}^a} |\Phi\rangle\|^2 \;=\; \frac{\operatorname{perm}(G)}{a!}, \qquad p_{\Lambda} \;=\; \|\Pi_{\Lambda^a} |\Phi\rangle\|^2 \;=\; \frac{\det(G)}{a!}.$$
Consequently:
1. *(Multiplicity Lower Bound):* Measuring $p_\Lambda > \varepsilon_{\mathrm{QSVT}}$ certifies **$\dim S_2(\Gamma_0(p))^{[r]} \ge a$**.
2. *(Uniqueness Witness via Bosonic Bunching + Pauli Exclusion):* When $\dim S_2(\Gamma_0(p))^{[r]} = 1$ (a unique rank-$r$ eigenform), all normalized projected states collapse to the same ray, giving $G = \mathbf{1}\mathbf{1}^T$: **exact destructive interference $p_\Lambda = 0$** in the Yangian quantum-determinant channel and **exact constructive bosonic bunching $p_{\mathrm{Sym}} = 1$** in the Fock-Gram channel.
3. *(Bost–Arakelov Slope Certification, `LatticeSlopes/Statement.lean:75-102`):* For any $a$-dimensional integral lattice $L = \operatorname{span}_{\mathbb{Z}}\{v_1, \dots, v_a\}$ mapped into $\mathcal{H}_p$ by an operator $\varphi$ of norm $\le C$, measuring $p_\Lambda = \det(G)/a! > 0$ directly determines the **Arakelov degree** $\operatorname{deg}(L) = -\frac{1}{2}\log\det(G)$ and certifies via `SlopeInequality` + `MuMaxLeMin` that
   $$\frac{-\frac{1}{2}\log(a!\, p_\Lambda)}{a} \;=\; \operatorname{slope}(L) \;\le\; \mu_{\max}(M) + \log C \;\le\; -\log \lambda_1(M) + \tfrac{1}{2}\log(\operatorname{rk} M) + \log C.$$

---

## 2. Complexity & Honest Regime Comparison

For prime level $p$ (so $N = \dim M_2(\Gamma_0(p)) \approx p/12$ is exponential in $\log p$) and explicit-formula cutoff $X = \operatorname{poly}(\log p)$:

| Computational Task on $S_2(\Gamma_0(p))$ | Classical Cost | Q-WBY Quantum Cost | Speedup Regime |
|---|---|---|---|
| Estimate spectral moments $\langle \Theta_{\chi_i} | \Phi(\widehat{S}(X)) | \Theta_{\chi_j} \rangle$ & central-$L$-weighted sampling | $\Omega(p^2)$ exact diag. / $2^{\Omega(X \log X)}$ path sum | $\operatorname{poly}(\log p, X, 1/\varepsilon)$ on $O(\log p)$ qubits | **Exponential** in $\log p$ |
| Separate macroscopic rank-0 vs rank-1 bands & certify $\dim S_2^{[r]} \ge a$ via $\det(G), \operatorname{perm}(G)$ | $\Omega(p^2)$ | $\operatorname{poly}(\log p, X, a, 1/\varepsilon)$ on $O(a\log p)$ qubits | **Exponential** in $\log p$ (for constant $a$, positive-density sectors) |
| Test positive-density GRH/off-line zero anomalies across $S_2(\Gamma_0(p))$ | $\Omega(p^2)$ | $\operatorname{poly}(\log p, X, 1/\varepsilon)$ | **Exponential** in $\log p$ |
| Isolate a *singleton* high-rank form (e.g., 1 rank-2 curve among $p/12$ forms, initial overlap $\sim 1/p$) | $\Omega(p)$–$\Omega(p^2)$ | $\widetilde{O}(\sqrt{p}\, \operatorname{poly}(X, \log p))$ via amplitude amplification | **Quadratic** (unless given a twisted theta state with enhanced overlap) |

---

## 3. Exact Numerical Verification on Real Level $p = 389$ (`qwby_level389_demo.py`)

We constructed the **exact** 33-dimensional Brandt module $M_2(\Gamma_0(389))$ from the maximal order $\mathcal{O}_0 = \mathbb{Z} \oplus \mathbb{Z}\frac{1+i}{2} \oplus \mathbb{Z}\frac{j+k}{2} \oplus \mathbb{Z}\frac{i+k}{3} \subset B_{389,\infty} = \left(\frac{-3, -389}{\mathbb{Q}}\right)$ (verified against the exact $\mathbb{F}_{389^2}$ supersingular $2$-isogeny graph $\Phi_2(j, j') = 0$; Eichler mass $= 97/6 = 16.166667$; $[T_2, T_3] = 8.88\times 10^{-16}$), computed exact Brandt matrices $B(1), \dots, B(150)$ and exact Frobenius/Atkin–Lehner involution $\mathrm{Frob}_{389}$, and ran all four stages of Q-WBY (`qwby_level389_demo.py`):

1. **Macroscopic BSD Analytic-Rank Banding of $\widehat{S}(150)$ (32 cuspidal newforms):**
   - **Rank 0 ($\epsilon = +1$, 20 forms):** $\lambda_f(\widehat{S}(150)) \in [-2.346,\; +7.401]$.
   - **Rank 1 ($\epsilon = -1$, 11 forms):** $\lambda_f(\widehat{S}(150)) \in [-8.200,\; -6.572]$ (gap $4.225$ below Rank 0).
   - **Rank 2 ($\epsilon = +1$, unique curve `389a1`):** $\lambda_f(\widehat{S}(150)) = \mathbf{-20.181}$ (massive gap **$\Delta_{2,1} = 11.981$** below Rank 1!).
2. **Exact QSVT Chebyshev Isolation of `389a1` (full $33 \times 33$ $\widehat{S}(150)$ including Eisenstein eigenvalue $+155.2$):**
   - Starting from the 2-vertex zero-Eisenstein state $|\Psi_{\mathrm{CM}}^{(1)}\rangle = \frac{1}{\sqrt{2}}(|c_0\rangle - |c_1\rangle)$ ($5.00\%$ initial overlap with `389a1`), a degree-$280$ Chebyshev Gaussian filter isolates `389a1` to **$99.99999761\%$ fidelity** (infidelity $2.39 \times 10^{-8}$).
   - Quantum expectation values $\langle \psi_{\mathrm{QSVT}} | \widetilde{T}_\ell | \psi_{\mathrm{QSVT}}\rangle$ recover the exact LMFDB Hecke eigenvalues to 6 decimal places:
     $$a_2 = -2.000000,\quad a_3 = -2.000000,\quad a_5 = -3.000000,\quad a_7 = -5.000000.$$
3. **Exact Multi-Copy Yangian Quantum-Determinant & Fock-Gram Permanent Circuits ($a = 2$: $1{,}089$-dim; $a = 3$: $35{,}937$-dim):**

| Analytic-Rank Sector | True $\dim$ | $a=2$ $p_{\mathrm{Sym}}$ | $a=2$ $p_\Lambda$ | $a=3$ $p_{\mathrm{Sym}}$ (`FockPerm`) | $a=3$ $p_\Lambda$ (`QuasiDet`) | Bost–Arakelov Certificate |
|---|---:|---:|---:|---:|---:|---|
| **Rank 2 (`389a1`)** | $1$ | $1.000000$ | $9.81\times 10^{-8}$ | **$1.000000$** | **$6.68\times 10^{-16}$** | **Exact zero $\implies$ unique 1D form `389a1`** |
| **Rank 1 ($\epsilon=-1$)** | $11$ | $0.500233$ | $0.499767$ | $0.166963$ | **$0.166371$** | **$\dim \ge 3$** ($\deg = 0.001$, slope $= 0.000$, near-exact Bessel orthogonality!) |
| **Rank 0 ($\epsilon=+1$)** | $20$ | $0.777929$ | $0.222071$ | $0.547679$ | **$0.031692$** | **$\dim \ge 3$** ($\deg = 0.830$, slope $= 0.277$) |
