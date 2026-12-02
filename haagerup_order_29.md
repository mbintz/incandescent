# The golden eigenvalue at order 29

For the reciprocal-phase branch in H17, order-seven equivariance at $m=29$ forces the zero Fourier mode of the circulant $C$ to be
$$
\boxed{\lambda_0=(\sqrt5-1)/2.}
$$
The ambiguity equations alone determine the two independent phases up to multiplication of the indices by a unit. The reconstructed entries satisfy every cubic HI identity in exact arithmetic. The proof below uses the notation of the sixth revision. The accompanying Python checker derives the elimination from the orbit sums and verifies the pentagons using rational arithmetic.

## Orbit reduction

Put $d=(29+\sqrt{845})/2$, $s=d^{-1/2}$, and $\gamma=s/(1-s^2)$. Then $s^4+29s^2-1=0$. Use $U=\langle16\rangle$ in the units modulo 29. Its four nonzero cosets are $U,2U,-U,-2U$. In an equivariant gauge write their phase values as $x,y,x^{-1},y^{-1}$, with $|x|=|y|=1$ and $z_0=-s$. Define
$$
X=x+x^{-1},\quad Y=y+y^{-1},\quad Z=xy+(xy)^{-1},
\qquad P=X+Y,\quad R=XY,\quad V=(X-Y)(2Z-R).
$$
The seven entries on each coset give $\lambda_0=\gamma(-s+7P)$. Multiplying $z_g$ by a character leaves the HI coboundary unchanged and translates its Fourier indices. Thus the eigenvalue itself is independent of gauge. Its index is zero in the equivariant gauge. This theorem concerns the circulant $C$ of H16.

For $h,t\ne0$, Fourier inversion of the squared ambiguity magnitude in H17 gives the zero correlation
$$
S(h,t)=\sum_r z_r\overline{z_{r+h}}\,\overline{z_{r+t}}z_{r+h+t}=0.
$$
Five of these equations and their multiplicative translates suffice. For $t=1,\ldots,5$, expand $S(1,t)$ using the four cosets. In computing the real sum, pair $r$ with $-r-1-t$. The change of index $g\mapsto2g$ sends $(X,Y,Z)$ to $(Y,X,XY-Z)$ since $4\in-U$. Adding each expanded equation to its translate and multiplying by two gives
$$
M(P,s)\,(V,R^2,R,1)^{\mathsf T}=0,
$$
where the rows of $M$ are as follows.

| $t$ | Coefficient of $V$ | Coefficient of $R^2$ | Coefficient of $R$ | Constant |
|---:|---:|---:|---:|---:|
| 1 | $2P+s$ | $-2$ | $-4P^2-Ps-6$ | $2P^4-6P^2+2Ps+4s^2$ |
| 2 | $-P+s$ | $-6$ | $3P^2-Ps-20$ | $6P^2-12$ |
| 3 | $P-s$ | $-4$ | $3P^2-Ps-4$ | $20-2P^2$ |
| 4 | $-P-s$ | $4$ | $-7P^2-Ps+20$ | $2P^4-8P^2+20$ |
| 5 | $0$ | $-2$ | $2P^2-16$ | $6P^2-4Ps-28$ |

Since the kernel vector has last coordinate 1, the two maximal minors using rows $(1,2,3,4)$ and $(1,2,3,5)$ both vanish. Their monic polynomial gcd in $\mathbb Q(s)[P]$ is
$$
P-\frac{s^3+34s}{13}.
$$
This is an exact univariate calculation. The coefficient field is quartic since $s^2$ has norm $-1$ from $\mathbb Q(\sqrt5)$, which prevents it from being a square in that field. Substitution gives
$$
\lambda_0=\frac{s}{1-s^2}\left(-s+\frac{7(s^3+34s)}{13}\right)
=\frac{8+s^2}{13}=\frac{\sqrt5-1}{2}.
$$

## Exact phases and independent pentagon check

At this value of $P$, the first three rows have determinant $-60s(s^2+86)/13$ in the first three columns. The unique solution has
$$
R=-\frac{s^2+34}{13}=-\phi^2,
\qquad P=s\phi^2,
\qquad V=-\frac{7s^3+225s}{13},
\qquad \phi=(1+\sqrt5)/2 .
$$
To reconstruct a representative, take
$$
D=\sqrt{P^2-4R},\quad X=(P+D)/2,\quad Y=(P-D)/2,\quad
w=i\sqrt{4-X^2},\quad x=(X+w)/2,\quad y=(Y+V/(Dw))/2 .
$$
The bounds $0.18<s<0.19$ give $1.86<X<1.90$ and $-1.42<Y<-1.37$. The identity $V^2=(P^2-4R)((R+4)^2-4P^2)$ gives $(V/(Dw))^2=Y^2-4$. Consequently both phases have unit modulus. Changing the sign of $w$ conjugates both phases, as does relabeling by $-1$. Swapping the roots $X,Y$ is accounted for by relabeling by $2$, possibly followed by conjugation. These exhaust the choices.

The checker uses multiplication matrices in the 16-dimensional rational algebra defined successively by $s^4=1-29s^2$, $D^2=P^2-4R$ and $w^2=X^2-4$. It assembles the HI matrix in the indexing convention of H16, with the real border $-1/(d-1)$ and corner $1-1/(d-1)$. It evaluates the cubic residual on 101,041 orbits under simultaneous multiplication by $U$. Only the all-zero tuple is fixed by a nonidentity element of $U$, so this covers $1+7(101{,}041-1)=707{,}281=29^4$ identities. All vanish. Hermiticity follows from the phases and boundary entries. The cyclic symmetry (E1) follows by permuting the three phase factors. Gannon–Schopieray–Yadav also derive (E2) and (E3) from (E1) and the cubic identity in characteristic zero. Their Table 1 includes the positive $j_B^{(1)}(29)$ solution. [Gannon–Schopieray–Yadav, Theorem A.1, Lemma E.22 and Table 1](https://arxiv.org/abs/2609.25185)

## A fourth-order identity for every flat branch

Let $m$ now be any odd order on the unitary reciprocal branch and set $d=\delta_m$, $a=d^{-1}$, $c=1/(d-1)$. For the real Fourier eigenvalues $\lambda_k=\gamma\sum_rz_r\exp(-2\pi i k r/m)$ put
$$
Q(h,t)=\frac1m\sum_k\lambda_k\lambda_{k+h}\lambda_{k+t}\lambda_{k+h+t}.
$$
Then
$$
\boxed{Q(0,0)=2+3c,\qquad Q(0,t)=Q(t,0)=1+c\ (t\ne0),\qquad Q(h,t)=-c\ (h\ne0,\ t\ne0).}
$$
Both shifts are tested individually in $\mathbb Z_m$, including at composite orders. To see this, set $w_k=\lambda_k\lambda_{k+h}$ and take its unnormalized DFT. Fourier orthogonality gives $|\widehat w(j)|=m\gamma^2|\mathcal A_z(j,\pm h)|$ up to the immaterial sign convention for the shifts. At $j\ne0$ this equals $m\gamma$. At $j=0$ it equals $m\gamma^2|m\mathbf1_{h=0}+a-1|$ because $|z_r|^2=1+(a-1)\mathbf1_{r=0}$. Invert $|\widehat w(j)|^2$ to obtain
$$
Q(h,t)=\gamma^4(m\mathbf1_{h=0}+a-1)^2+\gamma^2(m\mathbf1_{t=0}-1).
$$
Using $m=d-d^{-1}$ yields the three values above. In particular the exact expression preceding the asymptotic in H17(2) is correct. Its expansion is $m^{-1}\operatorname{Tr}(C^4)=2+3/m+O(m^{-2})$. The negative correction in H13 pertains to the HI matrix $A$.

## Two qualifications for H17

- For a circulant eigenvalue $\mu$ of actual multiplicity $n$, H16 gives multiplicity exactly $n-1$ in $A$ when $\mu\ne1$ and exactly $n$ when $\mu=1$. In fact $p_A/((x-1)p_C)=a/(x-1)+(1-a)m^{-1}\sum_\mu n/(x-\mu)$. All poles have positive residues, so there is precisely one simple zero between consecutive distinct poles. This handles coincidences of Fourier values on different $U$-orbits. A prime order makes the action on nonzero indices free. The symmetry bound alone does not imply distinct orbit values or preclude a continuous limiting law.
- The two torus-knot values in the closing summary require $\gcd(pq,m\Delta_m)=1$. For $m=5$ and $T_{2,5}$, H17(1) itself gives the coefficient $(1-(-1))(5-1)/4=2$, hence $J(\varepsilon)=d_\varepsilon+2\mathcal D_5$.

The order-29 proof uses the index-four orbit structure. The general golden-eigenvalue question and the numerical order-199 case remain open here.
