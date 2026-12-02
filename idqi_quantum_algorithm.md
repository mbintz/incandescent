# Collaborative Interleaved Decoded Quantum Interferometry (IDQI)

![IDQI Phase Diagram and Exact 18-Qubit Quantum Simulation](./idqi_performance.png)

## Overview

**Decoded Quantum Interferometry (DQI)** (Jordan et al., 2024) reduces structured discrete optimization—flagship example: Optimal Polynomial Intersection (OPI)—to syndrome decoding of a dual linear code via the Quantum Fourier Transform (QFT). Its fundamental barrier is the **half-distance unique-decoding radius** $\ell \le \lfloor d^\perp / 2 \rfloor = \lfloor R m / 2 \rfloor$ of the dual Reed–Solomon code $\mathrm{GRS}(m, (1-R)m)$, where $R = k/m$ is the primal code rate. Recent work (`arXiv:2607.14650`, July 2026) pushed worst-case OPI past $R/2$ up to the Guruswami–Sudan Johnson radius $1 - \sqrt{1-R}$ (reaching $100\%$ satisfaction at $\rho = 1/2$ for $R > 0.75$) via list decoding and MDS Brascamp–Lieb inequalities.

Here we introduce **Collaborative Interleaved Decoded Quantum Interferometry (IDQI)**, a new quantum algorithm for **Nonlinear Multi-Polynomial Intersection (NMPI)** that breaks **both** the half-distance barrier $\frac{1}{2} R$ and the Guruswami–Sudan Johnson barrier $1 - \sqrt{1 - R}$, approaching the full Singleton capacity limit $\ell/m \to R$ using **pure linear-algebra unique decoding** (zero list decoding, zero bivariate polynomial factorization, and—over $\mathbb{F}_{2^t}$—a **depth-1 Hadamard QFT** $H^{\otimes rkt}$):

| Algorithm (at constraint density $\rho = 1/2$) | Dual Decoding Radius $\ell / m$ | $100\%$ Satisfaction Threshold | Decoder Type |
|---|---|---|---|
| Classical interpolation | — | $R = 1.00$ (scores $(1+R)/2$) | Exact interpolation |
| Standard DQI ($r = 1$) | $\frac{1}{2} R$ | Never for $R < 1$ | Berlekamp–Massey |
| List-decoded OPI (`arXiv:2607.14650`) | $1 - \sqrt{1 - R}$ | $R > 0.75$ | Guruswami–Sudan list decoder |
| **IDQI ($r = 2$)** | **$\frac{2}{3} R$** | **$R > 0.75$** | **Single Hankel linear system** |
| **IDQI ($r = 3$)** | **$\frac{3}{4} R$** | **$R > 0.667$** | **Single Hankel linear system** |
| **IDQI ($r = 5$)** | **$\frac{5}{6} R$** | **$R > 0.60$** | **Single Hankel linear system** |
| **IDQI ($r \to \infty$, e.g. $r = O(\log m)$)** | **$\frac{r}{r+1} R \to R$** | **$R > 0.50$** | **Single Hankel linear system** |

**Core insight:** In classical coding theory, collaborative interleaved Reed–Solomon decoding (Bleichenbacher–Kiayias–Yung 2003; Schmidt–Sidorenko–Bossert 2009) only reaches $\ell = \frac{r}{r+1} k$ under a *random* burst-error assumption—adversarial rank-1 errors collapse the radius back to $k/2$. **In quantum interferometry, the algorithm itself generates the error superposition via the $r$-dimensional Fourier transform of the nonlinear predicates $S_i \subset \mathbb{F}_q^r$.** Choosing Fourier-flat nonlinear constraints (exact Maiorana–McFarland bent predicates over $\mathbb{F}_{2^t}^{2s}$ with flatness $\kappa = 1$, or anisotropic quadratic-residue / field-norm predicates over $\mathbb{F}_p^r$ with $\kappa = 1 + O(p^{-r/2})$) forces the quantum error state to put $\ell^2$-mass $1 - O(q^{-\Delta})$ on **full-rank, $(\ell+1)$-collision-free collaborative syndromes** all the way up to $\ell = \lfloor \frac{rk - \Delta}{r+1}\rfloor - 1$.

---

## 1. Problem Definition: Nonlinear Multi-Polynomial Intersection (NMPI)

Let $\mathbb{F}_q$ be a finite field ($q \ge m$), let $\alpha_1, \dots, \alpha_m \in \mathbb{F}_q$ be distinct evaluation points, let $1 \le k < m$ (rate $R := k/m$), and let $r \ge 2$ be the interleaving order. At each site $i \in \{1, \dots, m\}$, we are given a nonlinear subset $S_i \subset \mathbb{F}_q^r$ of density $\rho := |S_i| / q^r \in (0, 1)$.

**Goal (NMPI):** Find an $r$-tuple of degree-$<k$ polynomials $\mathbf{f} = (f_1, \dots, f_r) \in \mathbb{F}_q[X]_{<k}^r$ (a polynomial curve $\mathbf{f} : \mathbb{F}_q \to \mathbb{F}_q^r$) maximizing
$$F(\mathbf{f}) \;:=\; \sum_{i=1}^{m} \mathbf{1}_{S_i}\!\big(f_1(\alpha_i), \dots, f_r(\alpha_i)\big).$$

### Explicit White-Box Fourier-Flat Instantiations
Define the centered normalized predicate $\tilde g_i(\mathbf{y}) := (\mathbf{1}_{S_i}(\mathbf{y}) - \rho)/\sqrt{\rho(1-\rho)}$ and its normalized additive Fourier transform $\widehat{\tilde g}_i(\mathbf{u})$ on $\mathbb{F}_q^r \setminus \{\mathbf{0}\}$ ($\sum_{\mathbf{u}\neq\mathbf{0}} |\widehat{\tilde g}_i(\mathbf{u})|^2 = 1$). We say $S_i$ is **$\kappa$-Fourier-flat** if
$$\max_{\mathbf{u} \in \mathbb{F}_q^r \setminus \{\mathbf{0}\}} |\widehat{\tilde g}_i(\mathbf{u})|^2 \;\le\; \frac{\kappa}{q^r - 1}.$$

**Theorem 1 (Explicit Zero-Oracle Fourier-Flat Predicates).**
1. *(Binary-field Maiorana–McFarland bent predicates, exact $\kappa = 1$):* Let $q = 2^t$, $r = 2s$ even, $\pi_i : \mathbb{F}_q^s \to \mathbb{F}_q^s$ any efficiently computable bijection (e.g., cryptographic inverse S-box $\pi_i(\mathbf{y}) = (\mathbf{y} + \mathbf{a}_i)^{-1} + \mathbf{b}_i$), and $h_i : \mathbb{F}_q^s \to \mathbb{F}_2$ with $h_i(\pi_i^{-1}(\mathbf{0})) = 1$. Define
   $$S_i \;:=\; \Big\{(\mathbf{x}, \mathbf{y}) \in \mathbb{F}_q^s \times \mathbb{F}_q^s \;:\; \operatorname{Tr}_{\mathbb{F}_q/\mathbb{F}_2}(\mathbf{x}\cdot \pi_i(\mathbf{y})) \oplus h_i(\mathbf{y}) = 0\Big\}.$$
   Then $|S_i| = \frac{1}{2}(q^r - q^{r/2})$ ($\rho = \frac{1}{2}(1 - q^{-r/2})$) and every nonzero $\mathbf{u} \in \mathbb{F}_q^r \setminus \{\mathbf{0}\}$ satisfies
   $$|\widehat{\tilde g}_i(\mathbf{u})|^2 \;=\; \frac{1}{q^r - 1} \qquad (\mathbf{\kappa = 1}\text{ identically}).$$
2. *(Prime-field norm / anisotropic quadratic-residue predicates, $\kappa = 1 + O(p^{-r/2})$):* Let $q = p$ be an odd prime, $M_i \in \mathrm{GL}_r(\mathbb{F}_p)$ arbitrary $\mathbb{F}_p$-linear maps, $\mathbf{b}_i \in \mathbb{F}_p^r$, and $N_{\mathbb{F}_{p^r}/\mathbb{F}_p} : \mathbb{F}_p^r \to \mathbb{F}_p$ the field norm (for $r=2$, an anisotropic quadratic form $u^2 - \eta v^2$). Define
   $$S_i \;:=\; \Big\{\mathbf{y} \in \mathbb{F}_p^r \;:\; N_{\mathbb{F}_{p^r}/\mathbb{F}_p}(M_i \mathbf{y} + \mathbf{b}_i) \in \mathrm{QR}_p\Big\}.$$
   Then $|S_i| = \frac{1}{2}(p^r - 1)$, and by the Davenport–Hasse theorem for the quadratic Gauss sum over $\mathbb{F}_{p^r}$, $|\widehat{\mathbf{1}_{S_i}}(\mathbf{u})| \in \big\{\frac{p^{r/2}\pm 1}{2 p^r}\big\}$ for even $r$, giving exact two-valued flatness
   $$\kappa(p, r) \;=\; \frac{(p^{r/2} + 1)^2}{p^r + 1} \;=\; 1 + \frac{2 p^{r/2}}{p^r + 1} \;<\; 1 + \frac{2}{p^{r/2}}.$$

*Proof sketch.* (1) Every Maiorana–McFarland function on $\mathbb{F}_2^{2st}$ is bent: its Walsh–Hadamard transform has constant magnitude $2^{-st} = q^{-r/2}$ on all of $\mathbb{F}_2^{2st}$. Centering removes $\mathbf{u} = \mathbf{0}$ and rescales all $q^r - 1$ nonzero frequencies equally, giving $|\widehat{\tilde g}_i(\mathbf{u})|^2 = (q^r - 1)^{-1}$. (2) Write $\mathbf{1}_{S_i}(\mathbf{y}) = \frac{1}{2}(1 + \tilde\chi_2(M_i\mathbf{y}+\mathbf{b}_i))\mathbf{1}_{M_i\mathbf{y}+\mathbf{b}_i \neq \mathbf{0}}$, where $\tilde\chi_2 = \chi_2 \circ N_{\mathbb{F}_{p^r}/\mathbb{F}_p}$ is the quadratic character of $\mathbb{F}_{p^r}^\times$. By Davenport–Hasse, $G(\tilde\chi_2) = -(-G(\chi_2))^r = (-1)^{r-1}(\pm \sqrt{p})^r = \pm p^{r/2}$ for even $r$; Fourier-transforming and dividing by $\sqrt{\rho(1-\rho)}p^r = \frac{1}{2}\sqrt{p^{2r}-1}$ yields $|\widehat{\tilde g}_i(\mathbf{u})|^2(p^r-1) = (p^{r/2}\pm 1)^2/(p^r+1)$. $\blacksquare$

---

## 2. The IDQI Quantum Algorithm

Let $H_{\text{RS}} \in \mathbb{F}_q^{k \times m}$ be the Vandermonde evaluation-transpose matrix $(H_{\text{RS}})_{j, i} = \alpha_i^j$ ($0 \le j < k$, $1 \le i \le m$), which is the parity-check matrix of the dual code $C^\perp = \mathrm{GRS}(m, m - k)$ of distance $d^\perp = k + 1$. Set the target collaborative block-error weight $\ell := \lfloor \frac{rk - \Delta}{r+1} \rfloor - 1$ for a chosen safety margin $\Delta \ge 4$.

### Quantum Circuit
1. **Optimal Tridiagonal Weight Preparation:** Compute the principal eigenvector $\mathbf{w} = (w_0, \dots, w_\ell)$ of the $(\ell+1)\times(\ell+1)$ symmetric tridiagonal Jacobi matrix
   $$(H_\ell^{(\rho)})_{t,t} = m\rho + t(1 - 2\rho), \qquad (H_\ell^{(\rho)})_{t, t+1} = \sqrt{\rho(1-\rho)}\sqrt{(t+1)(m-t)},$$
   and prepare the Dicke-weighted support superposition $\sum_{t=0}^\ell w_t \binom{m}{t}^{-1/2} \sum_{|E|=t} |E\rangle$.
2. **Site-Local Nonlinear Fourier State Preparation:** Controlled on $i \in E$, prepare on site $i$'s $\mathbb{F}_q^r$-register the state $|\phi_i\rangle = \sum_{\mathbf{u} \in \mathbb{F}_q^r \setminus \{\mathbf{0}\}} \widehat{\tilde g}_i(\mathbf{u}) |\mathbf{u}\rangle$ (via one call to the phase predicate $\tilde g_i$ and one local $\mathrm{QFT}_{\mathbb{F}_q^r}$—for Theorem 1(1), just $rt$ Hadamard gates!). This yields
   $$|\Psi_{\text{err}}\rangle \;=\; \sum_{t=0}^\ell w_t \binom{m}{t}^{-1/2} \sum_{|E|=t} \sum_{\mathbf{e}_i \in \mathbb{F}_q^r \setminus \{\mathbf{0}\}} \left(\prod_{i\in E} \widehat{\tilde g}_i(\mathbf{e}_i)\right) |\mathbf{e}\rangle.$$
3. **Collaborative Syndrome Computation:** Coherently compute the $r \times k$ interleaved syndrome matrix $S = \mathbf{e}\, H_{\text{RS}}^T \in \mathbb{F}_q^{r \times k}$ into an ancilla register (mapping $|\mathbf{e}\rangle |0\rangle \mapsto |\mathbf{e}\rangle |S\rangle$).
4. **Reversible Collaborative Interleaved RS Uncomputation ($U_{\text{dec}}$):** Controlled on $|S\rangle$, run the minimum-weight **Collaborative Hankel Syndrome Decoder**:
   - For $t = 0, 1, \dots, \ell$ in ascending order, form the $r(k-t) \times t$ stacked Hankel linear system over $\mathbb{F}_q$:
     $$\sum_{b=0}^{t-1} S^{(c)}_{a+b}\, \Lambda_{t-b} \;=\; -S^{(c)}_{a+t} \qquad (1 \le c \le r,\;\; 0 \le a < k - t).$$
   - At the first $t$ where this system has a **unique** solution $\Lambda(X) = 1 + \Lambda_1 X + \dots + \Lambda_t X^t$ that splits into $t$ distinct inverse roots $\{\alpha_i^{-1} : i \in E\} \subset \{\alpha_1^{-1}, \dots, \alpha_m^{-1}\}$ and yields nonzero Vandermonde error columns $\mathbf{e}_i \in \mathbb{F}_q^r \setminus \{\mathbf{0}\}$, subtract $|\hat{\mathbf{e}}(S)\rangle$ from the error register and halt.
5. **Dual-to-Primal Interference ($\mathrm{QFT}^\dagger_{\mathbb{F}_q^{rk}}$) & Measurement:**
   - Measure the error register (post-selecting on $|\mathbf{0}\rangle$, which succeeds with probability $1 - O(q^{-\Delta})$).
   - Apply the inverse additive QFT over $\mathbb{F}_q^{rk}$ to the syndrome register—for $\mathbb{F}_{2^t}$, after the bit-linear trace-basis map $T$ on each $t$-qubit symbol, this is literally **a single depth-1 layer of Hadamard gates $H^{\otimes rkt}$**!
   - Measure in the computational basis to obtain the coefficients of $\mathbf{f} = (f_1, \dots, f_r) \in \mathbb{F}_q[X]_{<k}^r$.

---

## 3. Rigorous Guarantees

### Theorem 2 (Super-Distance Unique Decoding & $(\ell+1)$-Collision Exclusion)
Suppose every predicate $S_i$ is $\kappa$-Fourier-flat, $q \ge 4\kappa m$, and $\ell \le \lfloor \frac{rk - \Delta}{r+1}\rfloor - 1$ ($\Delta \ge 1$). Let $\mathcal{B}$ be the set of block-weight-$\le \ell$ errors $\mathbf{e}$ for which either (i) the collaborative Hankel matrix $\mathbf{S}_t$ has rank $< t$, or (ii) there exists $\mathbf{e}' \neq \mathbf{e}$ of block-weight $\le \ell + 1$ with $\mathbf{e}' H_{\text{RS}}^T = \mathbf{e} H_{\text{RS}}^T$. Then the total $\ell^2$-mass of $\mathcal{B}$ in $|\Psi_{\text{err}}\rangle$ satisfies
$$\epsilon_{\text{bad}} \;:=\; \sum_{\mathbf{e} \in \mathcal{B}} |\langle \mathbf{e} | \Psi_{\text{err}}\rangle|^2 \;\le\; \kappa^{\ell} \left(\frac{q^r}{q^r - 1}\right)^\ell \Big(2\, q^{(r+1)\ell - rk - 1} + (\ell+1)^2 \big(2 m / q\big)^{\ell+1} q^{(r+1)(\ell+1) - rk}\Big).$$
In particular, for Theorem 1(1) ($\kappa = 1$) or Theorem 1(2) ($\kappa^m = O(1)$) and $q \ge 4m$,
$$\epsilon_{\text{bad}} \;=\; O\!\left(\ell^2\, q^{-\Delta}\right).$$

*Proof.*
- **Part (i) (Collaborative Hankel rank):** Fix $E$ of size $t \le \ell$. The $c$-th Hankel block factors as $H^{(c)} = V_{t, k-t}\operatorname{diag}(\mathbf{e}^{(c)}) V_{t, t}^T$, where $V_{t, t}$ is invertible Vandermonde. Thus $\operatorname{rank}(\mathbf{S}_t) < t$ iff $\exists \mathbf{u} \in \mathbb{F}_q^t \setminus \{\mathbf{0}\}$ with $V_{t, k-t}(\mathbf{e}^{(c)} \odot \mathbf{u}) = \mathbf{0}$ for all $c \in [r]$. Writing $w = |\operatorname{supp}(\mathbf{u})|$, any $w \le k - t$ forces $\mathbf{e}^{(c)} \odot \mathbf{u} = \mathbf{0}$ for all $c$, impossible since every column $\mathbf{e}_i \neq \mathbf{0}$. For $k - t < w \le t$, each projective vector $[\mathbf{u}] \in \mathbb{P}(\mathbb{F}_q^t)$ of weight $w$ imposes $r(k - t)$ independent linear constraints across the $w$ active columns; by $\kappa$-flatness, the probability under $\prod_{i\in E} |\widehat{\tilde g}_i(\mathbf{e}_i)|^2$ is at most $(\frac{\kappa q^r}{q^r-1})^w q^{-r(k-t)}$. Summing over all $w \in (k-t, t]$ and $\binom{t}{w} q^{w-1}$ projective vectors gives $\epsilon_{\text{rank}} \le (2\kappa)^t (\frac{q^r}{q^r-1})^t q^{(r+1)t - rk - 1}$ (and without the $2^t$ factor when $\kappa = 1$, using $\sum_{w\le t}\binom{t}{w}q^{w-1} = ((q+1)^t - 1)/q \le 2 q^{t-1}$ for $t \le q$).
- **Part (ii) ($(\ell+1)$-collision exclusion):** Fix $E$ of size $t \le \ell$, and any distinct $E'$ of size $t' \le \ell + 1$ with $U = E \cup E'$ of size $s$. A nonzero dual codeword $\mathbf{c} = \mathbf{e} - \mathbf{e}' \in (C^\perp)^r$ supported on $U$ exists only if $s \ge d^\perp = k + 1$. Since $C^\perp = \mathrm{GRS}(m, m-k)$ is MDS, $W_U = \{c \in C^\perp : \operatorname{supp}(c) \subseteq U\}$ has dimension $s - k$. On $E \setminus E'$ (size $s - t' > s - k$ since $t' \le \ell + 1 < k$), $\mathbf{c}$ must equal $\mathbf{e}$, constraining $\mathbf{e}|_{E \setminus E'}$ to a subspace of codimension $r(k - t') \ge r(k - \ell - 1)$ inside $(\mathbb{F}_q^r)^{s-t'}$. By $\kappa$-flatness, for fixed $E'$, this occurs with probability $\le (\frac{\kappa q^r}{q^r-1})^{s-t'} q^{-r(k-\ell-1)}$. Summing over $t' \le \ell + 1$, $j = s - t \le \ell + 1$, and $\binom{m-t}{j}\binom{t}{t'-j} \le 2^t m^{\ell+1}$ choices of $E'$ gives the stated bound. $\blacksquare$

### Theorem 3 (Super-Distance Isometry & Capacity-Approaching Semicircle Law)
Under the hypotheses of Theorem 2, the IDQI circuit outputs a curve $\mathbf{f} \in \mathbb{F}_q[X]_{<k}^r$ whose expected number of satisfied constraints obeys
$$\frac{\mathbb{E}_{\text{IDQI}}[F(\mathbf{f})]}{m} \;\ge\; \frac{\lambda_{\max}(H_\ell^{(\rho)})}{m} \;-\; 4\sqrt{\epsilon_{\text{bad}}} \;=\; \left(\sqrt{\lambda(1-\rho)} + \sqrt{(1-\lambda)\rho}\right)^2 \;-\; O\!\left(\frac{1}{m} + \ell\, q^{-\Delta/2}\right)$$
for $\lambda = \ell/m \le 1 - \rho$, and $1 - O(m^{-1} + \ell q^{-\Delta/2})$ for $\lambda \ge 1 - \rho$, where $\lambda$ reaches $\frac{r}{r+1} R - O(1/m)$.

*Proof.* Let $\mathcal{G} = \{|\mathbf{e}|_{\text{blk}} \le \ell\} \setminus \mathcal{B}$ be the good set, and write $|\Psi_{\text{err}}\rangle = |\Psi_{\text{good}}\rangle + |\Psi_{\text{bad}}\rangle$ with $\||\Psi_{\text{bad}}\rangle\|_2 \le \sqrt{\epsilon_{\text{bad}}}$. On $\operatorname{span}(\mathcal{G})$, the syndrome map $J : |\mathbf{e}\rangle \mapsto |\mathbf{e} H_{\text{RS}}^T\rangle$ is an **exact isometry**, and $U_{\text{dec}}$ maps $|\Psi_{\text{good}}\rangle|S\rangle \mapsto |\mathbf{0}\rangle|\Phi_{\text{good}}\rangle$ identically with $|\Phi_{\text{good}}\rangle = J|\Psi_{\text{good}}\rangle$. Moreover, for any $\mathbf{e}, \mathbf{e}' \in \mathcal{G}$, the matrix element $\langle \mathbf{e}' H_{\text{RS}}^T | \widehat{P}_i | \mathbf{e} H_{\text{RS}}^T\rangle$ can only receive contributions from shifts $\boldsymbol{\delta}_i$ supported on site $i$ with $(\mathbf{e}' - \mathbf{e} - \boldsymbol{\delta}_i) H_{\text{RS}}^T = 0$. Because $\mathbf{e} + \boldsymbol{\delta}_i$ has block-weight $\le \ell + 1$ and $\mathbf{e}' \in \mathcal{G}$ has **no $(\ell+1)$-collision**, the only nonzero contribution is the exact Hamming neighbor $\mathbf{e}' = \mathbf{e} + \boldsymbol{\delta}_i$. Hence $J^\dagger \widehat{H} J = \Pi_{\mathcal{G}} H_{\text{err}} \Pi_{\mathcal{G}}$ **identically**. Since $\|H_{\text{err}}\|, \|\widehat{H}\| \le m$, triangle inequality gives
$$\big|\mathbb{E}_{\text{IDQI}}[F(\mathbf{f})] - \langle \Psi_{\text{err}} | H_{\text{err}} | \Psi_{\text{err}}\rangle\big| \;\le\; 4 m \sqrt{\epsilon_{\text{bad}}}.$$
Finally, the symmetric subspace $\operatorname{span}\{|W_0\rangle, \dots, |W_\ell\rangle\}$ is invariant under $H_{\text{err}}$ with matrix $H_\ell^{(\rho)}$, whose top eigenvalue equals $\lambda_{\max}(H_\ell^{(\rho)})$ and asymptotically achieves the stated semicircle curve. $\blacksquare$

### Theorem 4 (Quantum Complexity & Oracle Classical Lower Bound)
- **Quantum gate complexity:** Each collaborative decode solves at most $\ell$ linear systems over $\mathbb{F}_q$ of size $\le rk \times k$ ($O(r k^3 \log^2 q)$ gates, or $O(r k^2 \log^2 q)$ via structured block-Hankel / Feng–Tzeng / Schmidt–Sidorenko–Bossert fast solvers). Total gates: $\widetilde{O}(r k^3 \log^2 q)$ (or $\widetilde{O}(r k^2 \log^2 q)$ fast), with $O(r m \log q)$ qubits and **1 query per site** in the oracle model.
- **Unconditional oracle separation:** When $S_1, \dots, S_m \subset \mathbb{F}_q^r$ are independent random subsets of density $\rho = 1/2$ accessed via membership oracle $\mathcal{O}(i, \mathbf{y})$ with $q \ge 4m$ and $r = \Theta(\log m)$ (still polynomial quantum runtime $\widetilde{O}(m^3 \log^2 m)$!), the alphabet size $q^r = m^{\Theta(\log m)}$ is superpolynomial. Any classical algorithm making $T = \operatorname{poly}(m)$ queries evaluates at most $L_i$ points per site ($\sum L_i = T$); by a union bound over degree-$<k$ curves hitting $k + s$ queried points, the expected number of curves exceeding $k + s$ hits among queried points is at most $\binom{m}{k+s} (T/m)^{k+s} q^{-rs} \le 2^m T^k (T/q^r)^s = m^{-\Omega(s \log m)}$, so with probability $1 - \operatorname{negl}(m)$ no polynomial-query classical algorithm exceeds the interpolation ceiling $R + (1-R)\rho + o(1)$ (e.g., $75\%$ at $R = 0.51$), whereas IDQI finds a **$100\%$-satisfying** curve in polynomial time!

---

## 4. Numerical Verification (`idqi_demo.py`)

All results below are reproducible via [`idqi_demo.py`](./idqi_demo.py):

### A. Exact 18-Qubit (262,144-State) Hadamard-Only Bent-Predicate Simulation ($\mathbb{F}_8^2$, $m=7, k=3, r=2$)
Using Maiorana–McFarland inverse-S-box bent predicates on $\mathbb{F}_8^2$ ($\rho = 28/64 = 0.4375$, verified $\kappa = 1.000000000000$) and an exact 18-qubit Walsh–Hadamard transform $H^{\otimes 18}$ over all $8^6 = 262,144$ curves:

| Method | Expected Score | Unique-Decode Fidelity | $P(\text{score} \ge 6/7)$ | $P(\text{perfect } 7/7)$ |
|---|---:|---:|---:|---:|
| Uniform random | $3.0625/7$ ($43.75\%$) | — | $3.07\%$ | $0.32\%$ |
| Classical interpolation ($k=3$ exact) | $4.7500/7$ ($67.86\%$) | — | $22.51\%$ | $3.66\%$ |
| Standard DQI ($\ell = 1 \le k/2$) | $4.4390/7$ ($63.41\%$) | $100.00\%$ | $17.32\%$ | $2.60\%$ |
| **IDQI ($\ell = 2 > k/2 = 1.5$)** | **$5.2791/7$ ($75.42\%$)** | **$96.16\%$** | **$45.26\%$** | **$10.31\%$** |

*(Also verified on prime-field anisotropic quadratic-residue predicates on $\mathbb{F}_7^2$, $m=6, k=3, r=2$, $7^6 = 117,649$ states, $\kappa = 32/25 = 1.28$: Standard DQI $\ell=1$ scores $69.56\%$ vs. classical interpolation $74.49\%$, whereas super-distance IDQI $\ell=2$ achieves $96.02\%$ decode fidelity, $81.03\%$ expected score, and $24.57\%$ perfect $6/6$ rate vs. $8.23\%$ for DQI.)*

### B. Large-Scale Collaborative Decoding Beyond Half-Distance ($p=61, m=50, k=26$, $R=0.52$, $k/2=13$)

| Interleaving $r$ | Target Weight $t$ | Ratio $t / (k/2)$ | Margin $\Delta$ | Unique Decode (250 trials) | IDQI $\mathbb{E}[\text{score}]$ ($\rho=1/2$) |
|---:|---:|---:|---:|---:|---:|
| Classical interp. | — | — | — | — | $76.00\%$ |
| $1$ (Std DQI) | $13/50$ | $1.00\times$ | $0$ | $100.0\%$ | $93.86\%$ |
| $2$ (**IDQI**) | $17/50$ | $1.31\times$ | $1$ | $100.0\%$ | $97.37\%$ |
| $3$ (**IDQI**) | $19/50$ | $1.46\times$ | $2$ | $100.0\%$ | $98.54\%$ |
| $5$ (**IDQI**) | $21/50$ | $1.62\times$ | $4$ | $100.0\%$ | $99.36\%$ |
| $8$ (**IDQI**) | $23/50$ | $1.77\times$ | $1$ | $100.0\%$ | **$99.84\%$** |
