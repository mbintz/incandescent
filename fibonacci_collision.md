# When Fusion Charge Decides Whether an Anyon Cloud Is Normalizable

*Structural Atlas · Engine 12*

> **Plain-Markdown edition** of [fibonacci_collision.pdf](./fibonacci_collision.pdf) ([Typst source](./fibonacci_collision.typ)), provided for web-crawler and AI-agent discoverability.  
> **Exact rational verification script:** [fibonacci_collision.py](./fibonacci_collision.py)

---

Six identical Fibonacci anyons in a Gaussian trap can have two different short-distance thresholds, depending on what they fuse to. For the trial states below, the critical couplings are $\frac{13}{75}$ for vacuum charge and $\frac{1}{5}$ for charge $\tau$. Between them, every proper subset has an integrable collision. Bringing all six together makes the vacuum-sector norm infinite. The $\tau$ sector still defines a probability distribution, and its cloud radius has an exactly calculable law.

---

## 1. Which Anyon Model?

Use the spin-one primary $\tau$ in the integer-spin sector of the unitary $\mathrm{SU}(2)_3$ Wess–Zumino–Witten model. Its primary weights and fusion rules are
$$h_{\mathbf{1}} = 0, \qquad h_\tau = \frac{2}{5}, \qquad \tau \times \tau = \mathbf{1} + \tau, \qquad \mathbf{1} \times c = c.$$
Place $N \ge 2$ copies at $z_i \in \mathbb{C}$, fix their total charge $b$, and insert its conjugate at infinity. Write $\mathcal{F}_b$ for the collection of primary chiral blocks, using a positive braid-invariant Hermitian norm on the fusion labels and summing over external spin components, including at infinity. Use the diagonal sum of squared norms in a unitary fusion basis, so every allowed channel has positive weight. Fix the block normalization independently of the coupling (Gu–Haghighat–Liu `arXiv:2112.07195` §4; Tsuchiya–Ueno–Yamada §6).

Choose a length $\ell > 0$ and a real coupling $\alpha$. The joint position density before normalization is
$$\exp\!\left(-\sum_i \frac{|z_i|^2}{2\ell^2}\right) \|\mathcal{F}_b(z)\|^2 \prod_{i < j} \left|\frac{z_i - z_j}{\ell}\right|^{-2\alpha} \prod_i d^2 z_i.$$
Call its integral $Z_{N, b}(\alpha)$. The scalar power comes from a holomorphic factor with exchange phase $\exp(-i\pi\alpha)$ for a positive exchange. It retains the Fibonacci braid action on the internal space. Positive $\alpha$ increases the weight of close particles. This choice of radial branch, the Gaussian, and the choice of blocks specify the trial ensemble. Finite $Z$ means a normalizable state or ensemble. A dynamical collapse or stability claim for a material would require a Hamiltonian and contact boundary conditions.

### Where Engine 12 Enters
Apply characteristic-zero principalization to the product of the collision ideals, all defined over $\mathbb{Q}$. On the resulting smooth space, the different rates at which groups of particles coincide can be read in separate coordinates. Each such rate carries a fusion label. Integrability then reduces to inequalities on these labelled coordinates, including constraints on which labels can occur together.

---

## 2. Principalizing the Collision Ideals

Remove common translation, so $X = \mathbb{A}^{N-1}$ with coordinates $z_i - z_1$ for $2 \le i \le N$. For a subset $C$ with $m = |C| \ge 2$, let $\Delta_C$ be its coincidence diagonal and $I_C = (z_i - z_j : i, j \in C)$. Take $J = \prod_C I_C$ on $X$, with empty initial boundary. Here $X$ is smooth affine and $J$ is nonzero on its unique irreducible component, as witnessed by any configuration of distinct points. These are inputs to `FunctorialResolution.functorialPrincipalizationCharZero` in `lean/src/`. Its field-extension property permits base change from $\mathbb{Q}$ to $\mathbb{C}$.

**Why its output supports the calculation.** On a principalization $Y$ of $J$, locally $J\mathcal{O}_Y = (g)$ with $g$ nonzero. For each $C$, the fractional ideal $g^{-1}\prod_{D \ne C} I_D \mathcal{O}_Y$ inverts $I_C \mathcal{O}_Y$. The blowup universal property therefore gives a simultaneous map from $Y$ to all $\operatorname{Bl}_{\Delta_C} X$. On the dense collision-free open set these maps agree with its natural embedding. Since $Y$ is reduced, the map factors through its closure in the product over $X$. This closure is the wonderful model $W$ of the diagonal arrangement (Li, `arXiv:math/0611412`, Thms. 1.2 and 1.3). Thus the engine's output maps to the explicit model on which we read the orders.

Construct $W$ by blowing up the transforms of the diagonals in decreasing order of cardinality, retaining the pair diagonals as divisors. Its boundary divisors $E_C$ meet precisely in collections of nested or disjoint clusters. Near such a stratum each $E_C$ has its own coordinate $s_C = 0$. For $V = \prod_{i < j}(z_i - z_j)$, the relevant orders at a generic point of $E_C$ are
$$\operatorname{ord}_{E_C} V = \binom{m}{2}, \qquad \operatorname{ord}_{E_C} \mathrm{Jac} = m - 2.$$
The first counts the pairs vanishing to first order. The second is the blowup Jacobian for a center of complex codimension $m - 1$. The same orders hold in a corner, where the pullbacks are products of the corresponding coordinate powers times units. More generally, $I_D$ has order one there along $E_C$ exactly when $D \subseteq C$.

**Fusion supplies the third exponent.** In a sewing basis adapted to a nested collision tree, the chiral block contributes $s_C^{h_c - m h_\tau}$ when $C$ fuses to $c$. Scaling the whole cluster scales all its leaves, hence the $m h_\tau$ even for nested clusters. Descendants add nonnegative powers. Factorization gives bounded coefficients on compact shape charts and a nonzero primary coefficient on an open set for each allowed tree. At a binary tree this coefficient is a composition of nonzero primary spin intertwiners, with all external spin components retained.

Writing $r_C = |s_C|$, the radial density in that channel has factor
$$r_C^{2\nu(m, c) - 1}\, dr_C, \qquad \nu(m, c) = m - 1 + h_c - \frac{2m}{5} - \alpha \binom{m}{2}.$$
Consequently $Z$ is finite exactly when $\nu(m, c) > 0$ for every cluster and label that extends to the specified total charge, including $(N, b)$.

---

## 3. A Charge-Selective Interval for Every $N \ge 6$

The vanishing condition $\nu(m, c) = 0$ for each charge gives
$$t_m^{\mathbf{1}} = \frac{6m - 10}{5m(m - 1)}, \qquad t_m^\tau = \frac{6}{5m}.$$
The first divergence occurs at the least of the $t_m^c$ allowed in the total sector.

**Minimizing over all proper clusters.** The vacuum values for $m = 2, 3, 4, 5$ are $\frac{1}{5}, \frac{4}{15}, \frac{7}{30}, \frac{1}{5}$. They decrease from $m = 3$ onward, and $t_m^\tau > t_m^{\mathbf{1}}$. For $N \ge 6$, the smallest proper-cluster value before imposing a total label is thus $\min(\frac{1}{5}, t_{N-1}^{\mathbf{1}})$. Both entries are at least $t_N^\tau$, since
$$t_{N-1}^{\mathbf{1}} - t_N^\tau = \frac{2(N - 6)}{5N(N - 1)(N - 2)}.$$
The full cluster itself always reaches $t_N^b$. It follows that
$$\alpha_c(N, \mathbf{1}) = \frac{6N - 10}{5N(N - 1)}, \qquad \alpha_c(N, \tau) = \frac{6}{5N}.$$
Throughout the open interval between them (width $\frac{4}{5N(N-1)}$) only the full vacuum cluster fails integrability. For $N > 6$ the first divergence in each sector comes from a single full-cluster divisor. The upper endpoint for $N = 6$ also has critical subclusters.

### A Position Observable
Let $R^2 = \sum_i |z_i - z_{\mathrm{cm}}|^2$, where $z_{\mathrm{cm}}$ is the center of mass. On relative space the block is homogeneous of degree $h_b - N h_\tau$ under positive dilations by primary covariance (independently, the Knizhnik–Zamolodchikov dilation operator is $(\mathbf{S}_{\mathrm{tot}}^2 - 2N)/5$ on spin-one tensors, with eigenvalues $-12/5$ and $-2$ for six particles). Separating $R$ from angles in $2(N - 1)$ real dimensions gives
$$p(R)\, dR \;\propto\; R^{2\nu(N, b) - 1} \exp\!\left(-\frac{R^2}{2\ell^2}\right) dR.$$
Substituting $x = R^2/(2\ell^2)$ gives a Gamma distribution of unit rate and shape $\nu(N, b)$, and $\langle R^2 \rangle = 2\ell^2 \nu(N, b)$.

At the midpoint of the two thresholds, for every $N \ge 6$,
$$\nu(N, \tau) = \frac{1}{5}, \qquad \nu(N, \mathbf{1}) = -\frac{1}{5}.$$
The surviving ensemble therefore has $\langle R^2 \rangle = \frac{2\ell^2}{5}$ (identical scaled radius distribution for all $N \ge 6$). In the vacuum sector the norm integral with a lower cutoff $R > \epsilon\ell$ grows as $\epsilon^{-2/5}$ as $\epsilon \to 0$ (logarithmic at the lower threshold itself). For six particles the midpoint is $\alpha = \frac{14}{75}$.

---

## 4. When Fusion Removes a Divergence

For five particles of vacuum total charge, set $\delta = \frac{1}{5} - \alpha > 0$. The critical divisors at $\delta = 0$ are a pair in vacuum and the full five in vacuum. Geometrically, two disjoint pairs and the full cluster share a corner:
$$(z_1, z_2, z_3, z_4, z_5) = (0, r s, r, r(1 + t), r u),$$
with holomorphic Jacobian $\pm r^3$ and $V = r^{10} s t \cdot (\text{unit})$. Each critical scale contributes $1/\delta$. **But two vacuum pairs leave one $\tau$, and $\mathbf{1} \times \mathbf{1} \times \tau = \tau \ne \mathbf{1}$.** The coefficient with both pairs in vacuum vanishes identically in the chosen total sector. One vacuum pair and the full vacuum cluster can coexist because the remaining three $\tau$ can fuse to vacuum. Hence
$$Z_{5, \mathbf{1}}(\alpha) = \Theta\!\left(\left(\frac{1}{5} - \alpha\right)^{-2}\right) \qquad (\alpha \uparrow \tfrac{1}{5}).$$
Counting intersecting geometric divisors without fusion would allow a third inverse power.

### Reproducing the Calculation (`fibonacci_collision.py`)

| $N$ | $\alpha_c(N, \mathbf{1})$ | Order ($\mathbf{1}$) | $\alpha_c(N, \tau)$ | Order ($\tau$) |
|---:|---:|---:|---:|---:|
| 3 | $4/15$ | 1 | $1/5$ | 1 |
| 4 | $1/5$ | 2 | $1/5$ | 1 |
| 5 | $1/5$ | 2 | $1/5$ | 2 |
| 6 | $13/75$ | 1 | $1/5$ | 3 |
| 7 | $16/105$ | 1 | $6/35$ | 1 |

`python3 fibonacci_collision.py` verifies these results in exact rational arithmetic against exhaustive enumeration of all ordered fusion trees through $N = 8$, contracts the five-spin tensors with two singlet-pair projectors, verifies both six-spin dilation eigenvalues directly on all $729$ components of representative tensors, and integrates the radial law numerically. `python3 fibonacci_collision.py --witness 5 1` prints a tree realizing order two. *(Scope note: the repository's Lean theorem supplies the algebraic principalization step; WZW sewing and physical conclusions are mathematical arguments outside Lean.)*

---

## 5. A Braid Switches On a Pair Collision

Take three $\tau$ anyons of total charge $\tau$, with particles $1$ and $2$ prepared in their $\tau$ channel. Compare two preparations at $\alpha = \frac{1}{5}$: no winding vs. particle $2$ wound once around particle $3$. Denote the local, unnormalized contact weight over $\epsilon < r < r_0$ ($r = |z_1 - z_2|/\ell$) by $W(\epsilon)$. Since $\nu(2, \mathbf{1}) = 0$ and $\nu(2, \tau) = \frac{2}{5}$, a pure vacuum pair contributes $A\log(1/\epsilon) + O(1)$ ($A > 0$) whereas a prepared $\tau$ pair has a finite limit.

Let $\phi = (1 + \sqrt{5})/2$. In the unitary basis labelled by the charge of particles $1$ and $2$,
$$F = \begin{pmatrix} \phi^{-1} & \phi^{-1/2} \\ \phi^{-1/2} & -\phi^{-1} \end{pmatrix}, \qquad R = \operatorname{diag}\!\left(e^{-4\pi i/5},\; e^{3\pi i/5}\right).$$
The full winding $U = F R^2 F$ converts the prepared $\tau$ pair to vacuum with probability
$$|U_{\mathbf{1}, \tau}|^2 = \phi^{-3}\left|e^{-8\pi i/5} - e^{6\pi i/5}\right|^2 = 4\phi^{-3}\sin^2\!\left(\frac{2\pi}{5}\right) = 3\phi - 4 \approx 0.854102.$$
Therefore,
$$W_{\mathrm{wound}}(\epsilon) = (3\phi - 4)\,A\log(1/\epsilon) + O(1).$$
The winding switches a finite contact weight into a logarithmic divergence with **85.4102%** of the coefficient of a vacuum-pair control.
