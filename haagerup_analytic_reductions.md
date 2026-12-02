# Three analytic reductions for the Haagerup–Izumi problems

These results use the conventions of H7–H15 in the November 22 revision. The first identifies a one-dimensional spectral problem and a necessary condition for a semicircle limit. The second produces pairs of closed hyperbolic integral homology spheres with equal Casson invariants and distinct level-five grafting defects. The third reduces the archimedean part of the unitarity problem to one generating row of an exact coboundary solution.

## 1. The spectral law is the distribution of a single Fourier series on the flat branch

Let $m\ge3$ be odd. Put $d=(m+\sqrt{m^2+4})/2$, $a=d^{-1}$, $\gamma=\sqrt d/(d-1)$, and $\eta=1-a$. Use the unitary reciprocal coboundary of H11(2), with $z_0=-\sqrt a$, $z_{-g}=\overline{z_g}$, and $|z_g|=1$ for $g\ne0$. The indexing below follows the draft's $A_{y,x}$ convention. The reciprocal phase parametrization is the input from Gannon–Schopieray–Yadav, Lemma E.22, together with the flat boundary entries. [Gannon–Schopieray–Yadav](https://arxiv.org/abs/2609.25185)

Define the Hermitian circulant $C_{pq}=\gamma z_{p-q}$, the projection $P=|0\rangle\langle0|$, and $H=I-(1-\sqrt a)P$. Write
$$
\lambda_k=\gamma\sum_{g\in\mathbb Z_m}z_g e^{-2\pi i k g/m},
\qquad p_C(x)=\prod_{k=0}^{m-1}(x-\lambda_k).
$$

**Proposition 1.** With $p_A(x)=\det(xI-A)$,
$$
\boxed{\quad p_A(x)=a\,p_C(x)+\frac{1-a}{m}(x-1)p_C'(x).\quad}
$$
For every real $x$, the numbers of eigenvalues of $A$ and $C$ in $(-\infty,x]$ differ by at most one. Consequently their normalized spectral distribution functions differ uniformly by at most $1/m$. This applies also to the Fourier–Morita partner by unitary similarity.

**Proof.** For $D=\operatorname{diag}(z_p)$, the boundary values and the coboundary formula give
$$
A=D^\dagger C D+\eta P.
$$
For instance, a nonzero border entry is $\gamma z_0=-1/(d-1)$. At the corner the extra $\eta$ yields $1-1/(d-1)$. Writing $D=UH$ with $U$ diagonal unitary gives $UAU^\dagger=HCH+\eta P$. Since $\det H^2=a$ and $H^{-2}=I+(a^{-1}-1)P$, its characteristic polynomial is
$$
a\det\!\left(xI-C+(a^{-1}-1)(x-1)P\right).
$$
The diagonal cofactors of $xI-C$ coincide by cyclic symmetry and sum to $p_C'(x)$. Expansion in the single modified diagonal entry proves the identity even at repeated eigenvalues.

For the counting bound, $v\mapsto (Hv,\sqrt\eta\,\langle0|v\rangle)$ is an isometry into $\mathbb C^{m+1}$. Compressing $C\oplus[1]$ to its image gives $HCH+\eta P$. Compressing to the first $m$ coordinates gives $C$. Cauchy interlacing puts each counting function between the same two consecutive integers. ∎

There is also a finite-order converse. Expand both monic polynomials in $y=x-1$. The coefficient of $y^j$ for $A$ is $a+(1-a)j/m$ times the corresponding coefficient for $C$. All these factors are positive, so either spectrum determines the other as a multiset. This gives an exact way to study finite-order spectral splitting from phase data.

**A third-moment test for the limiting law.** Let $b_m=(\mathcal F_{\rm KW} A)_{00}=m^{-1}\sum_{p,q}A_{pq}$. Along any sequence of these unitary solutions,
$$
\boxed{\qquad m^{-1}\operatorname{Tr}A^3=b_m+O(m^{-1}),\qquad}
$$
with an absolute implied constant. A semicircle limit therefore requires $b_m\to0$. More generally, any common weak limit must have third moment equal to the common limit of these dual corner entries. The uniform fourth-moment bound in H13 justifies passing the third moment to a weak limit.

To prove the estimate, let $s_j=(C^j)_{00}=\operatorname{Tr}(C^j)/m$. The formula for $A$ gives
$$
s_3=\gamma^2(mb_m-\eta).
$$
Indeed, summing $\overline z_p z_{p-q}z_q$ over $p,q$ sums the triple products whose indices add to zero. Here $m\gamma^2=(d+1)/(d-1)=1+O(1/m)$, and $|b_m|\le1$ since the dual corner is a unitary $F$-matrix entry. To see explicitly how the exceptional coordinate affects the third moment, write $B=HCH$. Then
$$
\begin{aligned}
\operatorname{Tr}(B^3-C^3)&=-3\eta s_3+3\eta^2s_1s_2-\eta^3s_1^3,\\
\operatorname{Tr}((B+\eta P)^3-B^3)&=3\eta a(s_2-\eta s_1^2)+3\eta^2a s_1+\eta^3 .
\end{aligned}
$$
Both right sides are bounded uniformly since $s_1=\gamma z_0$, $s_2=\gamma^2(m-1+a)$, and $s_3=O(1)$. Division by $m$ proves the estimate. The draft’s GPU table already records $b_m$ as the dual $A_{00}$.

**What remains.** For this branch the weak-limit question is equivalent to the distribution, for uniform $k\bmod m$, of the real numbers $\lambda_k$. The proof gives no equidistribution theorem for them. Solutions outside the coboundary branch and its Fourier partners require a separate argument.

## 2. Hyperbolic homology spheres with exactly different defects at the same level

Use the draft’s torus normalization $Z_m(S^3)=1/\mathcal D_m$. For comparisons across abelian framing conventions set $G_m^{\rm rel}(M)=\mathcal G_m(M)-\mathcal G_m(S^3)$. In the draft’s signed normalization $\mathcal G_m(S^3)=0$. For a zero-framed knot $K$, put $M_n(K)=S^3_{1/n}(K)$, with $M_0=S^3$.

**Proposition 2.** For the actual Haagerup center $m=3$, the figure-eight knot $K=4_1$, and every $j\ge1$,
$$
\boxed{\quad G_3^{\rm rel}(M_{39j}(K))=0,\qquad
              G_3^{\rm rel}(M_{39j+1}(K))=1.\quad}
$$
Every manifold displayed is a closed hyperbolic integral homology sphere. Thus even prescribing the first homology, its linking pairing, the parent knot exterior, and the level leaves two possible defects in this family.

**Proof.** All $1/n$ surgeries have trivial first homology. In either abelian reference theory a zero-framed knot has the colored state of the zero-framed unknot, since the pointed link invariants use only framings and pairwise linking. All $1/n$ fillings of the unknot give $S^3$. Thus the relative defect on this family equals $Z_m(M_n(K))-1/\mathcal D_m$. [Abelian RT invariants and linking matrices](https://www-fourier.univ-grenoble-alpes.fr/~funar/2013geomtopol.pdf)

For $(p,q)=(1,n)$ take the gluing matrix $ST^n$ in H9. With $J_K$ the column of colored invariants and $\mathbf d$ the column of quantum dimensions,
$$
G_m^{\rm rel}(M_n(K))=
\frac{1}{\mathcal D_m}\langle\mathbf 1|ST^nS(J_K-\mathbf d)\rangle .
$$
It is therefore exactly periodic in $n$ with period dividing $\operatorname{ord}(T)$. At $m=3$ that order is $39$. Take $n=0,1$ as representatives. These two fillings give $S^3$ and $\Sigma(2,3,7)$, respectively, up to orientation. In the latter case the H12 fiber data are $g=(1,3,1)$ and $\epsilon=(-1,1,-1)$, so the excess is $2\cdot2\cdot2/8=1$. The value is real, so the orientation choice gives the same result. For the figure-eight knot the $1/n$ filling is hyperbolic for $|n|\ge2$. [Ozsváth–Szabó, Corollary 1.3](https://intlpress.com/site/pub/files/_fulltext/journals/jsg/2019/0017/0001/JSG-2019-0017-0001-a006.pdf) · [Fintushel–Stern, discussion of figure-eight fillings](https://faculty.sites.uci.edu/rstern/files/2011/03/14_ConstLensSpacesSurgKnots.pdf) ∎

The same construction works simultaneously at any prescribed finite set of realized levels. Take $L$ to be the least common multiple of their twist orders. The two hyperbolic fillings $M_{jL}$ and $M_{jL+1}$, for $jL\ge2$, reproduce at every selected level the invariant of $S^3$ and of $\Sigma(2,3,7)$, respectively. The quantifiers matter. The pair of manifolds may depend on the chosen levels. The asymptotic for a **fixed** hyperbolic manifold as $m\to\infty$ is still open.

**Proposition 2b (equal Casson invariant).** Let $W$ be the positively clasped Whitehead link and let $W_{b,c}$ denote surgery on its two components with slopes $1/b,1/c$ in their preferred meridian–longitude coordinates. For $u=145j+1$ and all sufficiently large positive integers $j$, the following pair consists of closed hyperbolic integral homology spheres.

| Manifold | Casson invariant | Relative defect at $m=5$ |
|---|---:|---:|
| $W_{u,u}$ | $u^2$ | $2$ |
| $W_{-u,-u}$ | $u^2$ | $0$ |

**Proof.** The link has zero linking number and both components are unknots. The surgery relations on first homology therefore kill both meridians. Filling just one component by $1/b$ produces $S^3$, and zero linking number preserves the other component's preferred longitude. Write $\lambda(b,c)=\lambda(W_{b,c})$, with the convention that $+1$ surgery on the right-handed trefoil has Casson invariant $+1$. The Casson knot surgery formula gives $\lambda(b,c)=c\lambda(b,1)$. Filling in the opposite order gives $\lambda(b,1)=b\lambda(1,1)$. The two exceptional fillings $W_{1,1}$ and $W_{-1,-1}$ are $-\Sigma(2,3,5)$ and $-\Sigma(2,3,7)$, respectively, both of Casson invariant $+1$. Thus $\lambda(b,c)=bc$. [Casson surgery formula, Theorem 2.2](https://www-fourier.ujf-grenoble.fr/~meilhan/231124-Meilhan.pdf) · [Gorsky–Liu–Moore, Example 6.13 in the preprint](https://par.nsf.gov/servlets/purl/10205246)

At $m=5$ the HI twist order is $145=5\cdot29$. The modular gluing factors on the two boundary components contain $T^b$ and $T^c$ separately. Consequently the center invariant depends only on the two residues modulo $145$. In each abelian reference theory the zero-framed colored link state equals that of the two-component unlink, because the linking matrices coincide. Its $(1/b,1/c)$ fillings therefore give the reference invariant of $S^3$. This identifies the relative defect everywhere in this family with $Z_5(W_{b,c})-1/\mathcal D_5$.

It remains to compute the two exceptional values. With $\Delta_5=29$, the quadratic symbols at $2,3,5,7$ are $-1,-1,+1,+1$. In H12(1) the three factors $\gcd(p,5)-(p/29)$ at $(2,3,5)$ are $2,2,4$, giving excess $16/8=2$. At $(2,3,7)$ the last factor is zero. Both values are real, so reversing orientation preserves them. Finally, the Whitehead link exterior is complete hyperbolic of finite volume and both surgery slope lengths tend to infinity with $j$. Simultaneous hyperbolic Dehn filling gives the asserted hyperbolicity. [Futer–Kalfagianni–Purcell, Theorems 2.3–2.4](https://faculty.cst.temple.edu/~dfuter/research/Conway-sums.pdf) ∎

This rules out any formula for the exact level-five defect on closed hyperbolic homology spheres using only the Casson invariant and the homological linking data. The nonzero gap persists as the two surgery slopes grow on a single exterior. The level stays fixed in this statement.

The same Casson obstruction occurs off resonance. For every realized level $m\equiv23\pmod{210}$ to which H12 applies, take $u=j\operatorname{ord}(T_m)+1$. Then $2,3,5,7$ are all coprime to $m\Delta_m$. In fact $\Delta_m\equiv 2,3,1\pmod{3,5,7}$, respectively, and $\Delta_m\equiv5\pmod8$. Quadratic reciprocity gives the fiber characters $(-1,-1,-1,+1)$ at $2,3,5,7$. H12 gives excesses $1,0$ for the two Brieskorn representatives, so the hyperbolic pair $W_{u,u},W_{-u,-u}$ has equal Casson invariants and a unit defect gap at each such level. The fillings can depend on $m$.

**A correction to the reference defect.** The last section of the draft groups torus bundles with lens-space gluings. A closed torus bundle evaluates a trace, whereas a lens space evaluates a vacuum matrix element. In particular $Z_m(T^3)=m^2+3$, while half the sum of the two full abelian $T^3$ invariants is $(m^2+\Delta_m)/2=m^2+2$. The defect under the stated full-abelian subtraction is exactly $1$. More generally, if $\chi_\pm$ are the two full torus characters in the lifts used in H7, projection to their even parts gives
$$
Z_m(M_\gamma)=\tfrac12\!\sum_{i\in\{+,-\}}\bigl(\chi_i(\gamma)+\chi_i(-\gamma)\bigr).
$$
The omitted parity traces explain the discrepancy. The relative hyperbolic examples above use only solid-torus fillings.

## 3. A one-row unitarity criterion and its quantitative bound

Assume $B$ is an **exact** positive-branch HI solution in reciprocal algebraic coboundary form. This hypothesis is imposed before the test. For nonzero indices use nonzero complex $u_g$ with $u_{-g}=u_g^{-1}$. Complex conjugation always refers to the embedding being tested. On the interior write $B_{p,q}=\gamma u_{-p}u_{p-q}u_q$ in the draft's convention, with the prescribed real flat border and diagonal. The transpose convention gives the same criterion. This formulation only uses the algebraic reciprocal relation until unitarity has been proved. For the double-sine construction, the reciprocal product is GSY (3.8). Dividing the nonzero samples by a square root of that product gives the reciprocal normalization. [Gannon–Schopieray–Yadav, §§2–3 and Appendix E](https://arxiv.org/abs/2609.25185)

Let $r_j=B_{1,j}$, $c_j=B_{j,1}$, and $\widehat r(k)=\sum_j r_j e^{2\pi i k j/m}$. Define the real scalar
$$
E=\sum_j|r_j-\overline{c_j}|^2.
$$

**Proposition 3.** The following conditions are equivalent under the hypotheses above.

1. $B=B^\dagger$.
2. $E=0$.
3. $|\widehat r(k)|=1$ at every $k$.
4. $|u_g|=1$ at every nonzero $g$.

In particular one generating row suffices, including at composite cyclic orders. Moreover
$$
 E=\frac1m\sum_k\left(|\widehat r(k)|-|\widehat r(k)|^{-1}\right)^2,\qquad
 \sum_{g\ne0}(\log |u_g|)^2\le
 \frac{E}{16\gamma^2\sin^2(\pi/m)} .
$$

**Proof.** The exact quadratic HI identity (E3) at the generator $1$ gives $\sum_j c_{j+w}r_j=\mathbf 1_{w=0}$. Fourier transformation gives $\widehat c(-k)\widehat r(k)=1$. By Parseval, this proves the expression for $E$, including the fact that the denominators are nonzero.

For $j=2,\ldots,m-1$ the two transposed entries are $\gamma v_j,\gamma/v_j$, where $v_j=u_1u_{j-1}/u_j$. The other two entries have zero discrepancy. Set $x_j=\log|u_j|$, $x_0=x_m=0$ as auxiliary real values, and $h_j=x_j-x_{j-1}-x_1$ for $1\le j\le m$. Reciprocity gives $x_{m-j}=-x_j$ and $h_1=h_m=0$. Thus
$$
E=4\gamma^2\sum_{j=1}^{m}\sinh^2 h_j .
$$
At $E=0$ the $x_j$ form an arithmetic progression $jx_1$. The endpoint condition $x_m=0$ forces $x_1=0$. Every $u_g$ then lies on the unit circle and the entire coboundary is Hermitian. The converse follows directly from the formula for $B$.

Finally $x$ has mean zero and $x_j-x_{j-1}=h_j-\bar h$, where $\bar h=-x_1$. The smallest nonzero eigenvalue of the cyclic difference Laplacian is $4\sin^2(\pi/m)$. Applying the corresponding Poincaré inequality, subtracting the mean of $h$, and using $h_j^2\le\sinh^2 h_j$ yields the asserted bound. ∎

**What would constitute a certificate.** For an independently isolated exact algebraic solution and a chosen positive embedding, $E$ is real algebraic. Suppose $LE$ is an algebraic integer for a known integer $L>0$, its degree is at most $s$, and every other conjugate has absolute value at most $H\ge1$. A rigorous enclosure $0\le LE<H^{1-s}$ forces $E=0$ by the nonzero algebraic norm bound. Exact symbolic evaluation is another option. A fit obtained by already imposing $|u_g|=1$ satisfies the radial condition by design. Such a fit still requires proof that an exact HI root exists. For the all-order double-sine family the outstanding task is to establish an appropriate positive embedding for every order. The criterion resolves neither existence question by itself.

## Checks

The characteristic-polynomial identity was checked symbolically on Huang–Lin’s complex $m=3$ solution. In that case $p_C(x)=(x+c)^3-3\gamma^2(x+c)-2\gamma^2\operatorname{Re}A_{21}$, with $c=1/(d-1)$, so the check needs no choice of cube root. The compression and radial identities were also tested on constructed reciprocal inputs at $m=3,9,45$ as checks of the coboundary algebra. Direct plumbing using the displayed $12\times12$ modular matrices gave $Z_3(\Sigma(2,3,7))-1/\mathcal D_3=0.9999999999999973$ to floating-point precision, consistent with the exact calculation above. At $m=5$ the $28\times28$ modular matrices reproduced the respective excesses $2,0$ for $\Sigma(2,3,5)$ and $\Sigma(2,3,7)$ with absolute errors below $2\times10^{-15}$. [Huang–Lin, §5.2.1](https://arxiv.org/abs/2007.00670)

