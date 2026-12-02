**Track 1 verdict. The existing proof requires a host of quadratic leading degree. Removing Behrend, improving `IncomingBound`, or replacing the exponential thin cutoff by a polynomial does not by itself lower that exponent.** There are independent constraints in the automorphic ranks, the divisibility estimate, and the short-order prime budget. Engine 1 is the exception. Its underlying admissibility theorem already permits the constant layer \(e=2\).

There are two precise answers to “minimum,” depending on which hypotheses the team keeps.

- **For the literal pure-host `PageN` interface**, the smallest admissible layer at \(x\ge1\) is exactly
  \[
  H_{\min}^{\rm PageN}(x,\varepsilon)
  =2^{\lceil(2+8\varepsilon)\log_2 x\rceil}.
  \]
  The CM degree is \(4H\), and the real degree is \(2H\). A separate numerical construction, `WindowsSat`, uses a strict lower endpoint, which matters when \(x^{2+8\varepsilon}\) is itself dyadic. [PageN and its existence proof, lines 39–73](lean/src/Development/AutomorphicArithmetic/CharacterBoxes/ExistsPageN.lean#L39) · [Host degrees, lines 119–150](lean/src/Formalism/FrobeniusOrbits/Statement.lean#L119) · [WindowsSat, lines 120–128](lean/src/Formalism/SizeWindowBrackets/WindowSettingSatisfiable.lean#L120)
- **For the existing estimates with the numerical schedule opened up**, the sharp *leading exponent* as \(\varepsilon\downarrow0\) is \(2\). One interface explicitly requires \(x^2\le 2^e\). Even after deleting that requirement and the prescribed window for \(n\), the rank inequalities below recover a quadratic exponent. Conversely the existing dyadic schedule costs \(O_\eta(x^{2+\eta})\) for every fixed \(\eta>0\), by choosing \(8\varepsilon<\eta\). This establishes the infimum of the power exponents. An exact fixed-\(\varepsilon\) optimum for a redesigned proof, or a universal lower bound for every Bost argument, would require more than these source inequalities. [Windows, lines 95–99](lean/src/Formalism/SizeWindowBrackets/WindowSettingSatisfiable.lean#L95) · [Concrete derivation of \(x^2\le2^e\), lines 1242–1263](lean/src/Formalism/LocalToGlobal/GlobalTheory/PowFourLtCeilThresholdPrime.lean#L1242)

## 1. Where the degree is spent

Write \(H=2^e\), \(n=\texttt{D.R.n}\), \(f=[E^+:\mathbb Q]=2n\), \(L=x^\varepsilon\), and \(\tau=\varepsilon/100\). In the pure host \(n=H\). In the general GRH frame \(H\le n\le oH\). For a fixed target character group \(\Xi\), Lean proves that eventually \(n=c_\Xi H\) with \(1\le c_\Xi\le|\Xi|\), so this distinction costs no power of \(x\). Even before fixing \(\Xi\), `SizeN` and \(o\le x^\tau\) give \(H\ge x^{2+8\varepsilon-2\tau}\). The host also requires \(o^{64}\le H\) and \(Q_S\le n^2\). [Ranks, lines 19–32](lean/src/Formalism/LocalRingCardinality/Params.lean#L19) · [Fixed-target order, lines 86–88](lean/src/Development/AutomorphicArithmetic/CharacterBoxes/OrdAny.lean#L86) · [Host inequalities, lines 46–50](lean/src/Formalism/LocalRingCardinality/DataHost.lean#L46) · [Conductor and \(o\) bounds, lines 129–140](lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L129)

The concrete schedule has
\[
\delta_1=x^{-\varepsilon/8},\qquad
x^{1/2-\varepsilon/16}\le m\le2x^{1/2-\varepsilon/16},\qquad
x^{9/2+10\varepsilon}\le k\le2x^{9/2+10\varepsilon}.
\]
The distinction between fixing these \(m,k\) and allowing \(k\) to vary changes the answer by a measurable power of \(x^\varepsilon\). [RankVal, lines 26–32](lean/src/Development/AbelianVarietyTheory/Definitions/GlobalTwisting/PairRowIffQdRows.lean#L26) · [Scale definitions, lines 27–45](lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L27) · [Second occurrence in the numerical interface, lines 137–144](lean/src/Formalism/SharpRestriction/InertJacobiLevels/AsmIface.lean#L137)

| Constraint retained | Necessary lower bound |
|---|---|
| `SizeWindows` alone, using \(xm\le k\le n^2x^{1/2-\varepsilon}\) and \(m\ge x^{1/2-\varepsilon}\) | \(n\ge x^{1/2}\). [Lines 109–117](lean/src/Formalism/SizeWindowBrackets/GrowthBoundGivesRiemannHypothesis.lean#L109) |
| `StandingHypotheses`, \(m^4\le f=2n\) | \(n\ge m^4/2\). This gives \(\tfrac12x^{2-4\varepsilon}\) with the abstract window, or \(\tfrac12x^{2-\varepsilon/4}\) with the concrete \(m\). [Lines 106–121](lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L106) |
| First rank cap, \(k\le\sqrt{x}\,n^2x^{-\varepsilon}\), with concrete \(k\) | \(n\ge x^{2+11\varepsilon/2}\). [SizeKRel, lines 35–39](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L35) |
| Second rank cap, \(\sqrt{k/m}\le n x^{-\varepsilon}\), with concrete \(m,k\) | \(n\ge x^\varepsilon\sqrt{k/m}\ge 2^{-1/2}x^{2+193\varepsilon/32}\). This is the stronger of the two caps. [SizeKRel, lines 35–39](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L35) · [rankBudget, line 202](lean/src/Formalism/LocalRingCardinality/DataArith.lean#L202) |
| Concrete \(m\), freely retuned \(k\), first lower bound in `SizeKRel` and second rank cap | \(n\ge 2m^4x^{4\varepsilon+\tau}\ge 2x^{2+94\varepsilon/25}\). This survives deletion of the explicit \(m^4\le f\) assumption. [Lines 35–40](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L35) |
| `SizeLa` and `SizeRho`, retaining the second rank cap | \(k\ge8n x^{2+15\varepsilon/8}\), hence \(n\ge8x^{2+31\varepsilon/8}/m\ge4x^{3/2+63\varepsilon/16}\) for concrete \(m\). [Definitions of `szNst`, `SizeLa`, `SizeRho`](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L65) |
| Smaller direct rank and conductor conditions | \(n\ge m/2\), \(n\ge x^{\varepsilon+\tau}/(2\log k)\), \(n\ge\sqrt{Q_S}\), and \(n\ge Q_S/(4x^\tau)\). The conductor bounds depend on the host chosen. [Ranks, line 19](lean/src/Formalism/LocalRingCardinality/Params.lean#L19) · [Logarithmic rank condition, line 47](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L47) · [Conductor tie, line 132](lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L132) |

The retuned-\(k\) calculation is the most consequential one. Substituting \(f=2n\) and \(L=x^\varepsilon\) gives
\[
  2n m^5x^{2\varepsilon+\tau}\ \le\ k\ \le\ m n^2x^{-2\varepsilon}.
\]
Division gives \(n\ge2m^4x^{4\varepsilon+\tau}\). The left side has a concrete origin. The construction injects at least \(3\exp(2C_\Gamma m^5fL)x^{C_F}\) distinct labels into Boolean words of length \(k-2\). Counting forces
\[
(k-2)\log 2\ \ge\ 2C_\Gamma m^5fL+C_F\log x+\log 3
\]
whenever that encoding is retained. Thus even weakening convenient numerical hypotheses leaves an actual counting problem. Also, the local variable called `n` inside `StandingHypotheses` is **`D.R.r = k+m-1`**. Reading its \(n^{19}\) gap condition as a nineteenth power of the tower degree gives a spurious obstruction. [Word injection, line 40](lean/src/Development/AbelianVarietyTheory/Proofs/GlobalInterpolation/MPowFiveMulFMulLLe.lean#L40) · [GamL and ChCode](lean/src/Formalism/SharpRestriction/GlobalSchurBounds/Chosen.lean#L14) · [StandingHypotheses, lines 106–136](lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L106)

## 2. What `phic`, \(N_d\), and short order actually force

**The scalar `phic` budget costs a square root.** The only two rows of `SizeConditions` containing \(H\), apart from positivity, are exactly
\[
 H\ge K^{-1}x^{1/2-\varepsilon},\qquad
 HR\ge \frac{k\delta_2}{K\delta_1}x^{-1/2-\varepsilon}.
\]
The abstract record leaves \(R\) free. If one identifies \(H=n\) and \(R=nx^{-\varepsilon}\), the second row becomes
\[
 n\ge K^{-1/2}\sqrt{k\delta_2/\delta_1}\,x^{-1/4}.
\]
With concrete \(k,\delta_1\) and the smallest permitted \(\delta_2=x^{-\varepsilon}\), this gives \(n\ge K^{-1/2}x^{2+73\varepsilon/16}\). `N_d` by itself bounds lengths from above. The factor \(1/(HR)\) enters through the **separate** `phi_ii` sum. Neither inequality gives a lower bound on the actual loss. [ExplicitFormulaData and SizeConditions, lines 81–127](lean/src/Formalism/ThickAverageLoss/Statement.lean#L81) · [LossBound, lines 21–39](lean/src/Formalism/ThickAverageLoss/ParametersAveragedDifferenceBound.lean#L21)

One can check that distinction against **every conjunct** of abstract `SizeConditions`. Fix \(K=4\), \(0<\varepsilon<1/52\), and take
\[
 m=H=\lceil x^{1/2-\varepsilon}\rceil,\quad k=\lceil x^2\rceil,\quad
 R=x^3,\quad p_0=x,\quad b=e^{x^\varepsilon},\quad
 b_1=w_2=\delta_1=\delta_2=1.
\]
Set \(h_c=2\) and \(\kappa=L_{\rm rd}=\log c=m_{\rm thin}=0\). For large \(x\), positivity and density hold, the \(m,H\) rows follow from the ceiling and \(m\le2x^{1/2-\varepsilon}\), and the \(k,HR,p_0\) rows follow by powers of \(x\). The three products involving \(\kappa,L_{\rm rd},m_{\rm thin}\) vanish, and \(e^{x^{\varepsilon/4}}\le xe^{x^\varepsilon}\). Thus the abstract numerical record itself admits square-root \(H\). Realizing it by a CM host is exactly where the other constraints enter. [Full record, lines 112–127](lean/src/Formalism/ThickAverageLoss/Statement.lean#L112)

There are two different opportunities to improve the concrete estimates.

1. **Central Frobenius.** `Ephic` enters the gain inequality as a supplied error. The concrete local evaluator calls `EatC` on the branch `IsResidueClassZero D p ∧ hP D p = 0`. `EatC` includes both a digit term and a weight sum divided by \(p^2-1\). For the pure host the vanishing tower coordinate implies \(p\equiv\pm1\pmod{4H}\), so \(p\ge4H-1\). This eliminates the class below that threshold. The evaluator runs to \(X''=xnX'\), well beyond it. A better estimate needs to bound this weighted branch over the actual remaining primes. [Gain inequality, lines 194–198](lean/src/Formalism/ThickAverageLoss/PartnersToFactorsAt.lean#L194) · [EatC, line 121, and dispatch at line 168](lean/src/Formalism/LocalRingCardinality/DataErr.lean#L121) · [HostFrob, lines 171–181](lean/src/Formalism/FrobeniusOrbits/Statement.lean#L171)
2. **Divisibility.** In `ExportBoundOfAdmissible`, the final proof adds \((\log x)^2N_c\) to an already proved upper bound using only \(N_c\ge0\). **That occurrence can be removed.** Earlier in the same argument, the local length estimate has terms proportional to \(frh_B/\ell^2\). The proof of `rowd_sum` puts the short-order primes into two congruence classes, proves \(R_0+1\le H/L_w\), and explicitly uses \(k/m\le R_0^2\), where \(R_0=nx^{-\varepsilon}\). This is the second rank cap in the table. Removing the final nonnegative summand does not remove the earlier use. [Length terms, lines 23–41](lean/src/Formalism/SharpRestriction/LevelLetterCocycles/ExportBoundOfAdmissible.lean#L23) · [Radius comparison and `rowd_sum`, lines 720–775](lean/src/Formalism/SharpRestriction/LevelLetterCocycles/NEqRZeroMulXPow.lean#L720) · [Addition of \(N_c\), lines 1038–1051](lean/src/Formalism/SharpRestriction/LevelLetterCocycles/ExportBoundOfAdmissible.lean#L1038)

Globally \(N_c=|T_2|kb\,x^{2\varepsilon}/n^2\). In the growth bracket its contribution is \(2k\delta_2 x^{2\varepsilon}/(\delta_1 n^2)\), and the coefficient of \(G_z\) on the other side is \(\delta_2/2\). **Shrinking \(T_2\) alone gives zero improvement to this normalized contribution.** [budgetNc, lines 202–209](lean/src/Formalism/LocalRingCardinality/DataArith.lean#L202) · [Growth bracket, lines 102–116](lean/src/Formalism/SizeWindowBrackets/GrowthBracketBoundOfSizeWindows.lean#L102)

There is also an independent **linear** short-order cost. For order at most \(J\), the concrete dyadic lemma gives
\[
 \ell\ge4H/J-1,\qquad
 \sum\frac{\log\ell}{\ell^2}\ll\frac{J^2\log H}{H^2},\qquad
 \sum_{\ell\le Y}\frac{\log\ell}{\ell}\ll\frac{J\log^2(HY)}{H}.
\]
The named `ShortOrdSq` only asks \(H\ge8L_w\) to invoke it, and the actual \(L_w=O_\varepsilon(\log x)\). The power cost appears when the **linear** estimate must fit `SizeOrders`. Dividing `tOrders` by \(mTb\) and imposing its target gives, for fixed \(C_{\rm ord}>0\),
\[
 H\ \ge\ \frac{C_{\rm ord}}{25K}\,
 x^{2-4\varepsilon}\lfloor x^{\varepsilon/4}\rfloor
 \log^2\!\bigl(H\max(Y,X'')\bigr).
\]
With the present scales this majorant requires \(H\gg x^{2-37\varepsilon/12}\). With polynomial \(X'\) and polynomial \(n,H\) it still requires \(H\gg x^{2-15\varepsilon/4}(\log x)^2\). This conclusion concerns the budget charged by the proof. A stronger arithmetic estimate for the actual prime sum could change it. [ShortOrdLarge/Sq/Lin, lines 31–46](lean/src/Formalism/BehrendSets/Statement.lean#L31) · [Concrete prime bounds, lines 595–607](lean/src/Formalism/SharpRestriction/GlobalSchurBounds/GlobalRankLatticeProofs/GenericFramesLetters.lean#L595) · [tOrders and sg, lines 147–161](lean/src/Formalism/SizeWindowBrackets/WindowSettingSatisfiable.lean#L147) · [SizeOrders proof, line 601](lean/src/Formalism/SizeWindowBrackets/ChainSlopeWindows/OneLeThresholdMulPowers.lean#L601)

## 3. Small-degree hosts, averaging, and Engine 1

**A family of bounded-degree CM fields.** Suppose field \(i\) has real degree \(f_i\le F\) and satisfies the current standing hypotheses. Then \(m_i\le F^{1/4}\) for every \(i\). The square-root target requires \(m_i\ge x^{1/2-\varepsilon}\) in the existing growth window, hence \(F\ge x^{2-4\varepsilon}\), independently of family size. The same issue is visible one step earlier. For positive normalized weights and \(H_i\le D\),
\[
 \sum_i w_i\,\frac{x}{H_i}\ \ge\ \frac{x}{D}.
\]
Averaging the available upper estimates therefore supplies no family-size saving. A family method would need an estimate on the aggregate *actual* losses before the positive upper bounds are applied, and a replacement for the per-field rank condition. The current translate identity averages \(u_0\) inside one host with one character group. Also, fixing the field itself across all \(x\) conflicts with `WinPair`, which makes both \(\log q\) and \(\log d\) grow. [StandingHypotheses, lines 117–124](lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L117) · [Translate identity, lines 43–53](lean/src/Formalism/SizeWindowBrackets/GrowthBoundGivesRiemannHypothesis.lean#L43) · [WinPair, lines 27–37](lean/src/Development/AutomorphicArithmetic/CharacterBoxes/ExistsPageN.lean#L27)

**Alternative abelian hosts.** Their degree and their Frobenius order distribution are separate requirements.

- A multiquadratic host has exponent \(2\). Every unramified Frobenius has order at most \(2\), however large the degree. Already the contribution of \(\ell=3\), when unramified, prevents the dyadic `ShortOrdSq` bound from tending to zero for fixed \(L_w\). The served-prime condition \(\operatorname{ord}(h_p)\ge x^{\varepsilon/4}\) also becomes empty. [ShortOrdSq, lines 36–39](lean/src/Formalism/BehrendSets/Statement.lean#L36) · [Served-prime filter, lines 23–25](lean/src/Formalism/SharpRestriction/GlobalSchurBounds/Chosen.lean#L23)
- A prime-conductor real cyclotomic host already fails a verbatim transfer of `ShortOrdLarge`. Take prime conductor \(1093\), so its real degree is \(546\). The class of \(3\) modulo \(\{\pm1\}\) has order \(7\), since \(3^7=2\cdot1093+1\) and \(3\not\equiv\pm1\). With \(L_w=2\), the proposed analogue would assert \(546\le2(3+1)=8\). Cyclicity alone is insufficient. A growing odd conductor also falls outside the bounded odd part of \(Q_S\) used for the concrete thin-character estimate. [ShortOrdLarge, lines 31–32](lean/src/Formalism/BehrendSets/Statement.lean#L31) · [ThinChoice, lines 55–80](lean/src/Development/AutomorphicArithmetic/CharacterBoxes/ThinChoice.lean#L55) · [Milne, *Algebraic Number Theory*, cyclotomic Frobenius](https://www.jmilne.org/math/CourseNotes/ANT.pdf)
- An odd-order component, including a cyclic cubic factor, changes the inert-prime classification. If \(h\ne1\) has odd order \(d\), then \((c_0,h)^d=(c_0,1)\). Thus complex conjugation lies in the cyclic subgroup of an element other than complex conjugation itself. The pure dyadic `HostOrders` asserts exactly the opposite implication. The generalized GRH statement explicitly tracks `Odd (orderOf φ.2)`. [Pure HostOrders, lines 103–108](lean/src/Formalism/FrobeniusOrbits/Statement.lean#L103) · [Generalized inertness criterion, lines 86–100](lean/src/Formalism/SharpRestriction/GlobalSchurBounds/ConclusionR7abs.lean#L86)

**`IncomingBound`, stabilizers, and tops.** `IncomingBound` assumes \(\ell\ge3\) and **even \(d\ge2\)**. It includes \(d=2\). Its conclusion bounds the mass on sites with large optimal dual weight by \(\sum D/\ell\). `dTop`, `Wcap`, `topTerm`, and `baseTerm` record additional information about the position of tops on the orbit. The LP itself imposes no power lower bound on \(H\). `HostStab` needs \(4Hk<g-1\), an **upper** bound on \(H\) for fixed \(g,k\). `CountIdentity` has no degree-growth premise. The selector for the first top set needs \(16\le\delta_1 n\), giving just \(n\ge16x^{\varepsilon/8}\). [IncomingBound, lines 83–91 and 107–148](lean/src/Formalism/IncomingBounds/IncomingBound.lean#L83) · [HostTops and HostStab, lines 39–59](lean/src/Formalism/FrobeniusOrbits/HostThickExists.lean#L39) · [SelectTops, TrivStab, CountIdentity, lines 81–103](lean/src/Formalism/BehrendSets/StatementE.lean#L81)

**Engine 1 can use a fixed dyadic layer.** Its `admitted A1 Ct e t` requires \(2\le e(x)\), \(2^{e(x)}\le x^{A_1}\), and the indicated bounds on \(t\), for \(x\ge2\). Set \(e(x)=2\), \(A_1=4\). The hypotheses on \(e\) hold identically. In `admissible_of_pageN`, the lower half of `PageN` is used to deduce \(e\ge2\). The later conductor estimate uses the upper half. `PairGood` fixes its input modulus before choosing the lower threshold for \(Y\) and has no growing-\(H\) premise. This isolates a genuine simplification of the Vandiver/cohomology input, though the exported `VWinAt` still phrases the result using `PageN`. [Engine 1 admissibility and theorem quantifiers, lines 23–67](lean/src/Development/AutomorphicArithmetic/AutomorphicVarieties/PrimeSetBoundDataOfPrimitiveChar.lean#L23) · [PageN wrapper, lines 24–49](lean/src/Development/AutomorphicArithmetic/AutomorphicVarieties/CMFieldExponentialBounds/AdmissibleOfPageN.lean#L24) · [Conductor bound, line 50](lean/src/Development/AutomorphicArithmetic/AutomorphicVarieties/CMFieldExponentialBounds/LogConductorMulHeightLeOfPageN.lean#L50) · [PairGood and PairEx, lines 18–30](lean/src/Development/AutomorphicArithmetic/CharacterBoxes/PairGood.lean#L18)

## 4. The two-stage bootstrap

There is an elementary obstruction to substituting \(X'=x^B\) while keeping the existing \(\theta=\exp(-c x^{\varepsilon/8})\). `ThinScales` quantifies over **every** host character and **every real** \(y\ge X'/3\). For the principal character, `GPsi` is \(G_z\). On each \([N,N+1]\), \(G_z(y)\) is an affine function minus \(y\log y\), since the new summand at \(N+1\) vanishes at its endpoint. Its second finite difference at \(N,N+\tfrac12,N+1\) thus has absolute value at least \(1/[4(N+1)]\). The bound \(|G_z(y)|\le y\theta\) gives an upper bound \(4(N+1)\theta\) for the same difference. Hence
\[
 \boxed{\theta\ge\frac{1}{16(N+1)^2}\qquad(N\in\mathbb N,\ N\ge X'/3,\ N\ge1).}
\]
Taking \(N=\lceil X'/3\rceil\) rules out the existing \(\theta\) at **every fixed polynomial cutoff**, even under RH. [ThinScales, lines 55–56](lean/src/Formalism/SizeWindowBrackets/GrowthBoundGivesRiemannHypothesis.lean#L55) · [Principal branch, lines 68–70](lean/src/Formalism/SizeWindowBrackets/FirstPrimeNeSecondPrime.lean#L68) · [Definition of \(G_z\), lines 11–13](lean/src/Formalism/StatementOC.lean#L11) · [Concrete thin rate, lines 47–49](lean/src/Formalism/SharpRestriction/GlobalSchurBounds/Chosen.lean#L47)

A polynomial bootstrap **with a new \(\theta\)** has a precise target. If stage one supplies \(\lvert G_\psi(y)\rvert\le Cx^A y^{1-\delta}\) uniformly for all required host characters, and \(f\ll x^h\), then \(X'=x^B\) with \(B\delta>A+h+2\) suffices for the thin-character row \(2f(x+1)\theta\le1/x\). A zero-free strip for \(\zeta\) alone leaves the other characters uncontrolled. Also \(b'/b=x/X'\) and \(w''=b/(nX')\), so the window \(\sqrt b\le w''\) gives an **upper** bound \(n\le\sqrt b/X'\). Shortening \(X'\) relaxes it. The auxiliary primes must still fit below \(X'\), and their present existence bounds would have to be rechecked. [SmallCosts, lines 96–97](lean/src/Formalism/SizeWindowBrackets/GrowthBoundGivesRiemannHypothesis.lean#L96) · [Scale formulas, lines 27–39](lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L27) · [SizeW, line 115](lean/src/Formalism/SharpRestriction/ElevenLe.lean#L115) · [Auxiliary primes, line 138](lean/src/Formalism/SharpRestriction/InertJacobiLevels/AsmIface.lean#L138)

Consequently, **the tower exponent drops by zero if the only successful change is a polynomial `ThinScales` theorem**. The linear short-order budget improves by \(2\varepsilon/3\) in its exponent. Both rank caps, the word count, and \(m^4\le f\) survive. A first-stage \(m=x^\delta\) would itself require \(n\ge x^{4\delta}/2\) under the standing hypotheses. It also needs its own growth theorem whenever \(\delta<1/2-\varepsilon\).

## 5. Behrend from the tower side

The host stores `second_set_no_relation : NoRel T2 Lw` as data. An interval containing three consecutive integers violates it with \(i=1,j=2\). A Bernoulli set of density \(p=x^{-\varepsilon}\) fails with probability tending to one at the published size. Among \(\lfloor n/3\rfloor\) disjoint consecutive triples the probability that none is fully selected is at most \((1-p^3)^{\lfloor n/3\rfloor}\). The argument also works inside the allowed interval of length \(\asymp n/L_w\). Translation preserves those triples. The existing translate mean computes a one-point incidence exactly, whereas `WindowTwo` asks for a bound on triple occupancy in every window. An averaged replacement would have to bound the **weighted loss from windows with three or more hits** and propagate it through the local inequalities. [NoRel and HostThickOrbit, lines 13–32](lean/src/Formalism/FrobeniusOrbits/HostThickExists.lean#L13) · [Stored host data, lines 100–107](lean/src/Formalism/LocalRingCardinality/DataHost.lean#L100) · [WindowTwo and TranslateMean, lines 66–80](lean/src/Formalism/BehrendSets/Statement.lean#L66)

There is a useful boundary case. For \(n\le x^\varepsilon\), \(T_2=\{0\}\) satisfies `NoRel` and the numerical density requirement \(|T_2|\ge n x^{-\varepsilon}\). Thus a genuinely tiny host would make this part of Behrend disappear automatically. At polynomial \(n\) with logarithmic \(L_w\), the existing Behrend lower density is already \(x^{-o(1)}\). The work it does is controlling local occupancy. The quadratic degree comes from elsewhere. [HostThickExists, lines 30–32](lean/src/Formalism/FrobeniusOrbits/HostThickExists.lean#L30) · [Concrete density requirement, lines 78–84](lean/src/Development/AbelianVarietyTheory/Definitions/GlobalTwisting/PairRowIffQdRows.lean#L78)

**The decisive target for a subquadratic construction is the conjunction**
\[
 m\approx\sqrt x,\qquad f=2n,\qquad m^5 f L\lesssim k,\qquad k\le m(nx^{-\varepsilon})^2.
\]
It already recreates a fourth power of \(m\) in the required degree, independently of the explicit standing assumption \(m^4\le f\). A construction reaching \(O(1)\), \(O(\log x)\), or \(x^\varepsilon\) must break this conjunction **and** replace the separate fourth-power and short-order requirements. I found a constant-layer specialization for Engine 1 and a removable \(N_c\) charge in one export proof. I did not find a construction meeting all the current hypotheses at smaller leading degree. This was a read-only source and inequality audit. I made no repository edits and did not run a Lean build.