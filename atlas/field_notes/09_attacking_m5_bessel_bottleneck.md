**The current proof incurs \(b^{O(m^5f)}\) in three places inside weighted Theorem B. Improving `momL_le` alone does not remove it.** The three costs are the iterated minor moment, the conversion from arithmetic minors to local minors, and the change to the normalized Bessel frame. The last has an exact coordinate identity whose cost on the full product of minor weights is already \(b^{\Omega(m^5)}\) at one place on the standing family. This is a lower bound on the cost of moving that weight across frames in isolation. I found no matching lower bound on the normalized Bessel integral, the arithmetic sum, or the diagonal Gram error.

`RowMainEqP` and `RowNGP` import the same weighted Theorem B. Their final unipotent and mass calculation adds at most a **cubic** cost in \(m\). `RowsOneE` produces a genuinely separate fifth power in a counting majorant for **generic nonscalar** corank-one pairs. It enters the loop estimate. Even a new quartic weighted Theorem B would leave that estimate, the standing \(m^4\le f\) requirement, and independent \(x^2\le n\) windows to deal with.

## 1. The exact objects being bounded

Write \(s=\texttt{D.R.rS}\), \(t=s+1=m/2\), and \(N=2s+k+1=k+m-1\). Here \(t\) is local notation for the number of minors. The global degree parameter is \(n=\texttt{D.R.n}\), \(f=2n\), \(L=x^\varepsilon\), and \(b=e^L\). In particular the ambient dimension in the Pieri calculation is \(N\), which can be much larger than \(m\). [Rank definitions](../../lean/src/Formalism/LocalRingCardinality/Params.lean#L28) · [Exact identity for \(m\)](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/CriticalLevelLowOfRefined.lean#L12) · [Scale definitions](../../lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L27)

**The one-place moment.** For \(c=(c_0,\ldots,c_s)\in\mathbb C^t\), `bigPt` is the list of singleton blocks with entries \(c_i\). Its matrix is diagonal. With zero-based \(j\), `mnr hj` is therefore \(d_j(c)=\prod_{i=0}^j c_i\). For a coefficient \(F\) of the specified discrete series, the exact moment and its normalization are
\[
 M_{j,q}(F)=\int_{\mathbb C^t}|d_j(c)|^{2q}E_F(c)\,dc,
 \qquad J(F)=M_{j,0}(F)=\texttt{jN2}(F).
\]
On the regular positive cell,
\[
 E_F(c)=
 \left(\prod_{i=0}^{s-1}|c_i|^{\,2(2(s-i)+k-1)}\right)
 (|c_s|^2-TT')^{k-1}\,
 \|V_F(\operatorname{bigPt}(c))\|_{\rm HS}^2 .
\]
The density vanishes off the admissible positive locus. In these coordinates \(G(c)=|\prod_{i<s}c_i|^2(|c_s|^2-TT')\). Thus even the *unweighted* energy contains a substantial Jacobian and an orbital transform. The \(2q\) is an additional power of a leading determinant. [Definition of `momL`](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L435) · [Top-cell energy](../../lean/src/Formalism/HermitianCurvature/HermitianCurvatureProofs/TriangleInequalityAtPlace.lean#L267) · [Jacobian](../../lean/src/Formalism/FormalDegreeBessel/StatementBF.lean#L144) · [Identification in big-cell coordinates](../../lean/src/CompanionTheory/AutomorphicTheory/NumberFieldModels/StepCpt.lean#L34) · [Support and positivity](../../lean/src/Formalism/HermitianCurvature/HermitianCurvatureProofs/RegularityAtPlaceOfSubadditive.lean#L66)

**The global estimate actually consumed by the rows.** At a representative \(g\), the operator-valued orbital integral is
\[
 \int \psi_z(n)\overline{\psi_{z'}(n')}\,
 \pi(w)F(w^{-1}n^{-1}gn'w')\pi'(w'^{-1})\,d\nu(w,n,w',n').
\]
The quotient measure \(\nu\) disintegrates the product measure along the relative stabilizer, whose root-coordinate measure has a prescribed normalization. `orbSq` takes the supremum of its squared Hilbert–Schmidt norm over admissible representatives and measures. `theoremBRotated` bounds
\[
 \sum_{\gamma\in\mathrm{IsBPt}}
 w_{\rm Pt}(\gamma)n_{\rm glob}(\gamma)\,
 W(\gamma)^p
 \prod_{v}\operatorname{orbSq}_v\bigl(\operatorname{turnPt}(\gamma_v)\bigr)
 \ \le\ b^{C_Bm^5f}\prod_v J_v(F_v).
\]
Here \(n_{\rm glob}=\texttt{ptWeightG}\). The sum ranges over points admitting an integral matrix representative with nonzero integral \(G_{\rm glob}\). Writing \(D_\ell\) for the arithmetic leading minors, its extra weight is
\[
 W=N_F(G_{\rm glob})\prod_{\ell\ {\rm block\ end}}N_E(D_\ell),\qquad
 G_{\rm glob}=D_t\overline{D_t}-TT'D_{t-1}\overline{D_{t-1}}.
\]
The norms in this formula are the absolute products specified in the source. The distinction between a continuous energy integral and a discrete weighted evaluation sum is essential for assessing an \(L^2\) replacement. [Orbital integrand and measures](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/RootMeasBig.lean#L17) · [`orbSq` and big-cell norm](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/LeadMinorK.lean#L86) · [Arithmetic point and weight](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/LeadMinorK.lean#L145) · [Rotated sum and exact theorem](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/FlagStabilizerTensors/ThmBUseR.lean#L20)

There is a source-level detail relevant to any attempted improvement. `ThmBFinal` obtains the result from the Zuckerman gap hypotheses. The endpoint proof handles equal and different types and feeds the weighted expansion. Its live `In91` input calls **`Gp91.WG.momL_le` in `WaveBallEstimateWeightedDualAlt.lean`**. That version shares the `momL` definition and repeats the induction in `ProductMoment.lean` with the gap-aware discrete-series hypothesis. Changing only the latter lemma would leave the active estimate in place. [ThmBFinal](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ThmBFinal.lean#L7) · [Endpoint assembly](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedBoundRotatedUniformOfCubicThreshold.lean#L23) · [Actual call](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WaveInputsOfHypothesesGlobal.lean#L48) · [Active induction](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WaveBallEstimateWeightedDualAlt.lean#L850)

## 2. Where the fifth powers come from

**Why the row asks for a quadratic weight.** The finite-place row calculation supplies local amplitude and mass-ratio bounds with height powers \(C_1t^2\) and \(C_0t^2+2m\). Their assembled exponent is \(e_7=(C_1+C_0)t^2+2m+5\). The generic mass comparison costs \(e_N=10t^2+6m+1\), and the normals contribute another six. The point-sum theorem must therefore take
\[
 A_{\exp}\ \ge\ e_7+e_N+6=(C_1+C_0+10)t^2+8m+12.
\]
Lean uses \(A_{\exp}=A_wt^2\) with a sufficiently large fixed \(A_w\). In particular the \(10t^2\) survives even if the two other leading constants could be removed. The equal-word generic proof has the corresponding local amplitude hypothesis `ZAt` and uses the same exponent comparison. The reason for \(p\asymp m^2\) is these specific arithmetic estimates. It is already present when the analytic theorem is called. [Local amplitude, mass ratio and \(e_7\)](../../lean/src/Formalism/HermitianCurvature/StatementPN.lean#L103) · [Generic mass and point-sum input](../../lean/src/Formalism/HermitianCurvature/StatementPN.lean#L228) · [Exponent comparison](../../lean/src/Formalism/HermitianCurvature/StatementPN.lean#L269) · [Equal-word version](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/CokernelGLCounts/RankPointCounts/MainEqCut.lean#L60)

**Why a cubic moment is requested.** Set \(A=\lceil10m^2\rceil\), a separate exponent controlling the determinant singularity. The exact multiplicities of the minor weights, now indexed from \(1\) to \(t\), are
\[
 N_\ell=2+\lceil p\rceil+
 {\bf1}_{\ell=t}\bigl(\lfloor(A+1)/2\rfloor+\lceil p\rceil\bigr),\qquad
 S=\sum_\ell N_\ell=t(2+\lceil p\rceil)+\lfloor(A+1)/2\rfloor+\lceil p\rceil .
\]
With \(p=A_wt^2\) and fixed \(A_w>0\), \(S=\Theta(m^3)\). `weight_le` selects a largest local minor and bounds the *square* of the product of \((1+\sigma_\ell |D_\ell^{\rm loc}|^2)^{N_\ell}\) by \((2\sigma_{\max})^{2S}|D_j^{\rm loc}|^{2q}\). It takes \(q=0\) if the maximum is at most one and \(q=2S\) otherwise. The cubic degree is intrinsic to this scalar reduction. On the ray where all the scalar arguments equal \(R\) and all coefficients are positive, the left side grows as \(R^{4S}\). A uniform version of this scalar inequality with \(q<2S\) fails as \(R\to\infty\). This argument says nothing about how much Bessel energy that ray carries. [Exact multiplicities and sum](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/TheoremBConstants.lean#L592) · [`AQ` and cubic bound](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/TheoremBConstants.lean#L942) · [Maximum-minor lemma](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedUniformRotatedOfExpansion.lean#L275) · [Application to the local weights](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedUniformRotatedOfExpansion.lean#L368)

**Why each moment step costs \(X^3H^2\).** Multiplication by a leading minor expands a Bessel vector in shifted vectors \(V(J_{\nu+e_I})\), where \(|I|=j+1\). The coefficients are two-sided Pieri coefficients \(\tau_{\nu,I}\). There is a second integral behind their bound. If \(l_i(g)\) are the successive Gram–Schmidt residual lengths of \(g^{-1}f_i(z)\), the squared exterior-vector norm is \(\prod_{i=0}^j l_i(g)^2\). For a chosen smooth unit lowest vector \(w\), the proof bounds
\[
 \int\!\left(\prod_{i=0}^j l_i(g)^2\right)
 d_\nu\,\|\ell_\nu(\sigma_\nu(g)w)\|^2\,d\nu_q(g)
 \ \le\ \operatorname{Hsq}(s,T,b)^t.
\]
The density without the length product has integral one. The scalar lemma uses moments of \(l_0\) and of the successive ratios \(l_{i+1}/l_i\). With \(A_0=N^2Tb^4(6b_v)^{4t}\) and \(R_0=b^2\), its intermediate bound is \((A_0R_0^{2j})^{j+1}\). Applying the two one-sided bounds yields \(|\tau_{\nu,I}|\le H\). [Exterior norm and integral](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L44) · [Constants and unit mass](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L114) · [Scalar moment lemma](../../lean/src/Development/AbelianVarietyTheory/Proofs/JetHarmonics/ProductMomentBoundDensityMassOne.lean#L33) · [Two-sided coefficient](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L335)

The three \(X\)'s have identifiable sources. The number of shifts satisfies \(\binom N{j+1}\le N^{j+1}\le X=b^t\). Pointwise Cauchy–Schwarz gives one \(\sum_I|\tau_I|\le XH\) outside the sum of energies. After integration and induction, summing the coefficients inside gives a second \(XH\). Comparing the shifted formal degree, hence \(J(J_{\nu+e_I})\), to the original gives the third \(X\). Consequently
\[
 M_{j,q}(F)\le (X^3H^2)^q J(F).
\]
The exact arithmetic is particularly informative. Since \(\operatorname{Hsq}(s,T,b)=\max(1,T)b^{20t}\) and \(H=(\operatorname{Hsq}(s,T,b)\operatorname{Hsq}(s,T',b))^{t/2}\),
\[
 \boxed{\ \log_b(X^3H^2)=3t+40t^2+
 t\log_b\!\bigl(\max(1,T)\max(1,T')\bigr).\ }
\]
The assumptions \(T,T'\le b^{Cm}\) give the published \((C+12)m^2\) per step. Even at \(T=T'=1\), the chosen multiplier contains \(10m^2+\tfrac32m\) in its base-\(b\) logarithm. Removing **all three** cardinality and degree factors would save only \(3tq=O(m^4)\) in the logarithm at cubic \(q\). Improving orthogonality solely to remove the sums over \(I\) cannot change the leading power. [Definition of `Hsq`](../../lean/src/Development/AbelianVarietyTheory/Definitions/Jets/SideFam.lean#L34) · [Counting and shifted degree](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L488) · [Integrated recurrence](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L572) · [Final numerical estimate](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L598)

`PowFourLeRpowNineHalves` separates three costs particularly clearly. Before rounding, the pointwise estimate contains
\[
 (2N+1)^{2tq}\ b^{C'm^4}\ b^{(C+12)m^2q}.
\]
The first has base-\(b\) logarithm \(O(m^4)\), the second is quartic, and the third is quintic at cubic \(q\). The shift budget is \(q_0=tq+40t^3+t(t+1)=O(m^4)\). The numerical family requires gaps at least \(100(q_0+1)\), as well as \(10^6N^7\le b_v\). The \(9/2\) in the filename belongs to the **gap threshold** \(m^{9/2}(3tN^2+N^3)\). It gives no \(m^{9/2}\) bound on the moment. [Gap threshold](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/PowFourLeRpowNineHalves.lean#L13) · [Shift budget](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/PowFourLeRpowNineHalves.lean#L196) · [Three factors before rounding](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/PowFourLeRpowNineHalves.lean#L276) · [Numerical family](../../lean/src/Development/AbelianVarietyTheory/Definitions/Jets/SumIoPrAlt.lean#L155)

**Two more fifth-power costs survive an improved moment.** `WeightedUniformRotatedOfExpansion` separately charges
\[
 (2b^{(3+C_h)m^2})^{2S},
 \qquad \bigl((b^{C_h})^{m^2}\bigr)^{2q}.
\]
The first controls the arithmetic-to-local coefficients \(\sigma_\ell\). In one-based notation their exact values are \(\mathrm{rd}_E^{\,4(\ell s-\ell(\ell-1)/2)}\). The second transports the chosen minor across the frame change. Both majorants have a quadratic exponent multiplied by a cubic one. The remaining `FrC` term is only quadratic before rounding, and the reciprocal-\(G\) conversion costs quartic. Finally the shell summation adds \(64^{ft}\). Its numerical lemma works for every exponent \(e\ge1\), so this summation introduces no new fifth power. [Arithmetic coefficient](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/TheoremBConstants.lean#L768) · [Minor scaling `alf`](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BesselShellMomentBounds.lean#L602) · [Separate charges `n1` through `n5`](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedUniformRotatedOfExpansion.lean#L391) · [Shell estimate for general \(e\)](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BesselShellMomentBounds.lean#L921)

One can test whether the frame loss is wholly due to replacing all minors by the largest. Put \(\kappa=\texttt{kaRe}=2\pi/(\mathrm{rd}_E g_0g_1)\). In the frame \((\kappa^{-1},\kappa^s)\), the \(i\)-th diagonal multiplier is exactly \(\kappa^i\). The determinant identity gives \(\widetilde D_\ell=\kappa^{\ell(\ell-1)}D_\ell^{\rm loc}\). Therefore on the all-singleton cell the minor portion of \(W^p\), expressed in local coordinates before and after the frame change, satisfies
\[
 \prod_{\ell=1}^t |D_\ell^{\rm loc}|^{2p}
 =\kappa^{-\,2p\,t(t+1)(t-1)/3}
   \prod_{\ell=1}^t|\widetilde D_\ell|^{2p}.
\]
Since \(g_i\ge(kb)^8\) and \(\mathrm{rd}_E\ge1\), \(\log\kappa^{-1}\gtrsim L\) on the standing family. For fixed \(A_w>0\) the displayed multiplier is \(b^{\Omega(m^5)}\). This calculation uses each minor’s exact degree. Any improvement along this route must recover a compensating factor from the transformed Bessel evaluation, the measure, the arithmetic sampling, or a smaller required weight. The coordinate identity alone gives no positive lower estimate for any of those evaluations. [Frame parameters](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/ContinuousCjIT.lean#L12) · [Determinant identity](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/RatioInvLeFrameFactor.lean#L101) · [Frame used in the proof](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedUniformRotatedOfExpansion.lean#L218) · [Host normalization](../../lean/src/Formalism/LocalRingCardinality/DataHost.lean#L143) · [Standing prime sizes](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L125)

## 3. What the two row proofs add, and what `RowsOneE` does

Starting at the requested entry point, `rowNGP_of_siegelWeil` uses the pinned nongeneric Theorem B input, while `rowMainEqP_of_siegelWeil` uses the generic Theorem B input. Both are discharged in `UniformLocalFormulas/Closed` by `theoremB_uniform_rotated` applied to the same `weighted_bound_rotated_uniform`. The Siegel–Weil and finite-place inputs supply additional mass, unfolding and amplitude statements. `ThmBUseR.pointSum_of_B3R` is the identifiable step that transfers the analytic sum to the row’s finite point sums. The norm comparison there adds \(O(m^2fL)\) and may replace \(b\) by \(b^{C_\beta}\). [Entry point](../../lean/src/Development/AutomorphicArithmetic/ThetaCorrespondence/ThetaPairLifts/ThirdPlaceSeries/HypothesesNonemptyOfUnramifiedExponents.lean#L57) · [Nongeneric wrapper](../../lean/src/Development/AbelianVarietyTheory/Proofs/FlagMeasures/RowPositivityOfSiegelWeilConstants.lean#L11) · [Equal-word wrapper](../../lean/src/Development/AbelianVarietyTheory/Proofs/FlagMeasures/RowMainEqPOfSiegelWeilConstants.lean#L14) · [Common analytic input](../../lean/src/CompanionTheory/AutomorphicTheory/UniformLocalFormulas/Closed.lean#L20) · [Point-sum transfer](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/FlagStabilizerTensors/ThmBUseR.lean#L57) · [Norm comparison](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/FlagStabilizerTensors/RootLatticeThresholds/BDataOf.lean#L353)

The row quantity is \(\mathrm{Gam}_1\sum_{(t_1,t_2)\in Q}\Re\langle v_{t_1},v_{t_2}\rangle\) over same-row pairs. `RowMain` selects generic scalar pairs of corank one; `RowNG` selects nongeneric pairs of corank one. The unipotent argument groups vectors by class, arithmetic point and normal label, applies weighted Cauchy–Schwarz, then sums squared local amplitudes against the Jacobian bound. In the equal-word proof `genT_pairSum` identifies exactly the generic scalar sum under a relabeling. After the normalization by \(dd=d_ud_{u'}/D_*\), both proofs have the same residual factor
\[
 64^{ft}c_{\rm St}e_1\,
 \mathrm{rd}^{12stf}(TT')^{6f}
 (g^f)^{A_wt^2}(\mathrm{rd}/2)^{ft}g^{ft(2s+3)}.
\]
The nongeneric proof also retains \(2^{-(k-2s-5)}\). Under the stated premises \(c_{\rm St}\le b^{C_{\rm St}m^3f}\), \(e_1\le2\), \(\mathrm{rd}\le b\), \(g\le b^{C_g}\), and \(TT'\le b^{2C_Tm}\). Taking logarithms shows that the whole residual factor is \(b^{O(m^3f)}\). Thus a weighted point-sum exponent \(a\) would give the row exponent **\(\max(a,3)\)** with these estimates. For \(a<3\) the abstract premise permits \(c_{\rm St}\) to saturate its cubic allowance. Getting a better row statement would require more information there as well. [Exact pair sets and signed sum](../../lean/src/Formalism/HermitianCurvature/StatementPB.lean#L65) · [Grouping and amplitude sum](../../lean/src/Formalism/HermitianCurvature/HermitianCurvatureProofs/UnipotentBlockMeasure.lean#L963) · [Nongeneric numerical factors](../../lean/src/Formalism/HermitianCurvature/HermitianCurvatureProofs/UnipotentBlockMeasure.lean#L1045) · [Size premises](../../lean/src/Formalism/HermitianCurvature/HermitianCurvatureProofs/UnipotentBlockMeasure.lean#L745) · [Equal-word identification](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/CokernelGLCounts/RankPointCounts/MainEqCut.lean#L47) · [Equal-word numerical factors](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/CokernelGLCounts/RankPointCounts/MainEqCut.lean#L273)

`RowsOneE` bounds a different sum. Its class `clsOne` requires both terms generic, corank one, and a nonscalar pair. It bounds finite sums of the positive majorant \(w_{\rm row}\|J_{t_1}\|_{\rm HS}\|J_{t_2}\|_{\rm HS}\). Its unreduced base-\(b\) exponent is
\[
 1+12ft^2+p_e(6cs^2+6t^2),\qquad
 p_e=m^3f\bigl(c^2+2\max(C_h-c,0)\bigr).
\]
For fixed \(c>0,C_h\), this expression itself is \(\Theta(m^5f)\). `oneB` carries this height-counting factor, an existing \(\Gamma\), a separate \(e^{Cm^6fL}\), and the strong decay \((C g^{-(2s+1)}k^{-s})^{kf/2}\). The \(q\) hypothesis at `RowsOneE:149` is also a different parameter from the order of `momL`. `RowsOne` feeds the loop-pair bound together with `RowsND` and `RowsDeg`. It is an independent reason to revisit the loop inequalities when lowering \(k\). It is not an additional multiplicand in `gamB` or `epsNG`. [Class and summand](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/FamilyPacketOfEquivalentStatement.lean#L74) · [Class predicate](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/FamilyPacketOfEquivalentStatement.lean#L131) · [Exact counting exponent](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/CayleyDegreeNondegeneracy/RowsOneE.lean#L53) · [Separate \(q\) requirement](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/CayleyDegreeNondegeneracy/RowsOneE.lean#L145) · [Loop bound and decay](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/FamilyPacketOfEquivalentStatement.lean#L374)

## 4. Actual size and the proposed analytic replacements

For \(0<J(F)<\infty\), define the probability measure \(d\mu_F=E_F\,dc/J(F)\). The quantity whose sharp size matters locally is exactly \(\|d_j\|_{L^{2q}(\mu_F)}^{2q}\). The proof gives \(\|d_j\|_{L^{2q}(\mu_F)}\le X^{3/2}H\) throughout its admissible range of \(q\). It also gives a tail bound \(\mu_F(|d_j|\ge R)\le (X^3H^2/R^2)^q\). There is a geometric lower comparison for \(s\ge1\),
\[
 M_{s,q}(F)\ \ge\ (TT')^q M_{s-1,q}(F),
\]
because \(|c_s|^2>TT'\) on the support. It leaves \(M_{s-1,q}/J(F)\) undetermined. Scaling \(F\) changes both raw integrals by the same squared modulus. The finite energy, mass identity, gap and height conditions give neither a matching normalized lower bound nor an asymptotic law for \(\mu_F\). In particular the calculation of \(X^3H^2\) determines the size of the **majorant** exactly. It cannot determine the true worst-case moment. The discrete sum and the signed row sums would each require an additional lower-bound argument even if one had a sharp moment example. [Moment theorem and hypotheses](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L458) · [Homogeneity](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/ProductMoment.lean#L590) · [Support comparison](../../lean/src/CompanionTheory/AutomorphicTheory/NumberFieldModels/StepCpt.lean#L39)

**Spectral filters and direct \(L^2\).** Unequal words have a coordinate at which the two parameters are \(v_\ell-\tfrac12\) and \(v_\ell-\tfrac12-\Delta\). The proof constructs an interval between their negatives. At equal words those two numbers coincide, so this very separation argument has an empty interior to work with. The large gaps *inside* the common Harish–Chandra parameter still control the shifted family. For a central Casimir or central Capelli operator \(Z\), however, \(P(Z)\) on one infinitesimal character is multiplication by \(P(\chi(Z))\). A Gaussian or Chebyshev filter preserving that character acts by the same scalar on both sides of the diagonal energy ratio. A filter on a different operator would need a spectral decomposition distinguishing the offending row contributions and a bound on its interaction with weighted evaluation. The present gap hypotheses give neither. [Differing-letter interval](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/ShiftedParametersOfDifferingLetters.lean#L238) · [Parameters and standing gaps](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L84) · [How the shifted gap is actually used](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/PowFourLeRpowNineHalves.lean#L237)

A direct weighted \(L^2\) sampling inequality **would** suffice. The precise one-place target is
\[
 w_v^2(1+d_v)^A n_v W_v^p\,\operatorname{orbSq}_v
 \ \le\ b^{Cm^a}\max(1,|G_v|^{-1})^A J_v(F_v).
\]
The existing shell lemma then gives the global exponent \(a\) for \(a\ge1\). A direct arithmetic sampling bound on the whole sum could bypass this stronger pointwise requirement. For fixed choices of representatives such a proof could bound the positive quadratic form \(\sum_\gamma w_\gamma E_\gamma^*E_\gamma\), where \(E_\gamma\) is the orbital evaluation operator; it must also justify uniformity over the choices entering `orbSq`. Plain \(L^2\) control does not imply this inequality. Unit-mass functions can concentrate near a sample or at arbitrarily large minor. That elementary example diagnoses the missing inference; it is not a counterexample within the discrete-series family. A Schur test needs quantitative kernel bounds for that family with the arithmetic weights included. [Exact one-place target](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BesselShellMomentBounds.lean#L815) · [Global implication](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BesselShellMomentBounds.lean#L947)

**Bargmann–Fock positivity.** The repository’s Bargmann reproducing formula assumes an entire function with a prescribed Gaussian growth bound. The orbital energy above has a positive-cell cutoff, a Jacobian, and a relative stabilizer quotient. Applying that formula requires an intertwining map and quantitative control of the transported evaluations and norms. Also, the available tensor Parseval identity has signs \(\epsilon_I=\pm1\); discarding them does not produce a positive contraction estimate for the Pieri coefficients. There is a simple check even in the ordinary positive Gaussian Fock space. For the unit monomial \(e_d=z^d/\sqrt{d!}\),
\[
 \|z^q e_d\|^2=(d+q)!/d!.
\]
Thus positivity of a reproducing kernel alone gives no degree-uniform control even of a single coordinate multiplier. A relative Fock realization could matter if it controls the **weighted evaluation operator in the original frame**. I found no such estimate in the row chain. [Repository Bargmann hypotheses](../../lean/src/Development/AbelianVarietyTheory/Proofs/TwistedOperators/FockBargmannReproducingFormula.lean#L30) · [Signed tensor Parseval identity](../../lean/src/CompanionTheory/AutomorphicTheory/PieriRules/ThetaBesselIsometries/FrepDiscreteSeriesSum.lean#L101)

**Concentration and free probability.** The target is a deterministic normalized Gram block for each selected word. The summands share a row, arithmetic data and orbital evaluations. The hypotheses provide absolute convergence, orthogonality of specific different rows, and a positive-semidefinite comparison. They provide no distribution, independence, martingale differences, or variance bound for the same-row pairs. Inserting independent signs would remove cross terms on taking expectations and thereby change the expression being estimated. A limiting normalized trace law would also miss finite-rank exceptional directions. A rank-one projection in growing dimension has all positive normalized trace moments tending to zero and operator norm one. To use a strong-convergence theorem one would first need a comparison in the relevant norm with a specified random model. The off-diagonal constant \(1+b^{-6}\) is a deterministic upper-bound factor obtained using separation; it supplies no such comparison on the diagonal. [Gram and orthogonality hypotheses](../../lean/src/Formalism/HermitianCurvature/StatementPB.lean#L81) · [Actual HS and scalar bounds](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/CongruenceAtSplitFrobeniusHolds.lean#L664) · [Tropp’s independent-matrix bounds](https://arxiv.org/abs/1004.4389) · [Haagerup–Thorbjørnsen’s Gaussian strong-convergence result](https://arxiv.org/abs/math/0212265)

**What exponent can be defended?** For the stated positive quadratic weight, I cannot justify any \(a<5\). There is a concrete conditional quartic improvement. If the arithmetic row argument could request \(p=O(m)\), the exact formula for \(S\) gives \(S=O(m^2)\), including the determinant term \(A=O(m^2)\). Then \(q=O(m^2)\), \(m^2q=O(m^4)\), both frame and arithmetic conversion exponents are \(O(m^4)\), the translation exponent \(tq\) is \(O(m^3)\), and the pre-existing pointwise and reciprocal-\(G\) costs are \(O(m^4)\). Retaining those powers before the final rounding gives a quartic estimate under the same sufficiently large gap hypotheses. This applies in particular to the \(p=0\) power count. It does **not** discharge the current row premise \(p\ge e_7+e_N+6\). Quartic is therefore a target with a precise sufficient condition. Cubic or better would additionally require replacing or bypassing the surviving quartic estimates. [Weights](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/TheoremBConstants.lean#L595) · [Unrounded pointwise calculation](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/PowFourLeRpowNineHalves.lean#L280) · [Conversion powers](../../lean/src/CompanionTheory/AutomorphicTheory/BesselWaveGrids/WeightedUniformRotatedOfExpansion.lean#L398) · [Unweighted quartic shell interface](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BesselShellMomentBounds.lean#L985)

## 5. What happens to \(n\) and \(k\)

Currently \(\log\Gamma=C_\Gamma m^5 fL\) is an **equality in the data**. The auxiliary-prime target is \(X_u\Gamma^{-2/(fk)}\), the standing dimension comparison is \(d_u\asymp D_*/\Gamma^2\), and the equal-word HS calculation turns \(\Gamma d_u^2/D_*\) into at most \(C_0d_u/\Gamma\). The construction injects \(\lceil3\Gamma^2x^{C_F}\rceil\) labels into \(k-2\) Boolean positions. If \(\log\Gamma=C_\Gamma m^afL\), cardinality alone requires
\[
 (k-2)\log2\ \ge\ \log3+2C_\Gamma m^afL+C_F\log x.
\]
`SizeWords` even reserves an additional bit of room. Shrinking \(\Gamma\) while leaving the nongeneric bound quintic would also leave the separate requirement to pay \(C_4m^5fL\) out of \((k-2s-5)\log2\). [Gamma equality](../../lean/src/Formalism/LocalRingCardinality/DataParams₂.lean#L174) · [Prime target](../../lean/src/Formalism/LocalRingCardinality/DataKernels.lean#L157) · [Dimension comparison](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L97) · [Diagonal HS calculation](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/PairTermsOfFlagRigidity.lean#L349) · [Word injection](../../lean/src/Development/AbelianVarietyTheory/Proofs/GlobalInterpolation/MPowFiveMulFMulLLe.lean#L75) · [Nongeneric absorption](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/ShiftedParametersOfDifferingLetters.lean#L613)

For a counterfactual calculation, let \(\theta=\varepsilon/100\), retain the concrete \(m\asymp x^{1/2-\varepsilon/16}\), and replace the fifth power in **both** lower clauses of `SizeKRel`. Its stronger asymptotic lower clause and its second upper cap give
\[
 2nm^a x^{2\varepsilon+\theta}\le k\le mn^2x^{-2\varepsilon},
 \qquad n\ge 2m^{a-1}x^{4\varepsilon+\theta}.
\]
The table gives leading powers of \(x\) in lower bounds on \((n,k)\), suppressing \(O(\varepsilon)\). Column two uses only these two inequalities. Columns three and four successively restore independent constraints. None of the counterfactual columns asserts existence of a retuned global family. [All rank inequalities](../../lean/src/Formalism/SharpRestriction/ElevenLe.lean#L24) · [Definition of the radius](../../lean/src/Formalism/LocalRingCardinality/DataArith.lean#L202)

| Proposed \(a\) | Modified rank inequalities alone | Also retain `SizeLa`, `SizeRho` | Also retain \(x^2\le n\) |
|---|---:|---:|---:|
| 4 | \((3/2,\,7/2)\) | \((3/2,\,7/2)\) | \((2,\,4)\) |
| 3 | \((1,\,5/2)\) | \((3/2,\,7/2)\) | \((2,\,4)\) |
| 2 | \((1/2,\,3/2)\) | \((3/2,\,7/2)\) | \((2,\,4)\) |
| 1 | \((0,\,1/2)\) | \((3/2,\,7/2)\) | \((2,\,4)\) |

Five gates determine how to interpret those numbers.

1. **The present schedules already prescribe \((2,9/2)\).** `RankVal`, `AsmIface.win`, and `SizeN`/`SizeK` explicitly place \(n,k\) in those windows. `jG` is defined as 5 and appears in another `k_low` interface. If concrete \(k\) is retained, the two radius caps alone give \(n\ge x^{2+11\varepsilon/2}\) and \(n\ge 2^{-1/2}x^{2+193\varepsilon/32}\), respectively. Changing only the Bessel theorem or only the formula for \(\Gamma\) gives **no rank reduction** in the current construction. [Concrete ranks](../../lean/src/Development/AbelianVarietyTheory/Definitions/GlobalTwisting/PairRowIffQdRows.lean#L28) · [Second concrete interface](../../lean/src/Formalism/SharpRestriction/InertJacobiLevels/AsmIface.lean#L142) · [`jG`](../../lean/src/Formalism/LocalRingCardinality/DataParams.lean#L11) · [`k_low` and both caps](../../lean/src/Formalism/LocalRingCardinality/DataParams.lean#L137)

2. **The loop estimates independently request the old fifth-power lower bound on \(k\).** `LatticeSumBounds.Params` requires \(K_0m^5f\log b\le k\) even when its supplied `Gam` is small. `LoopsCut.params_at` explicitly pulls that inequality out of the standing hypotheses. The nondegenerate and degenerate row majorants contain \(H^{C(s_0+m)m^2}\) with \(H=b^{Cm^2f}\), which itself gives a fifth power at small corank \(s_0\). The degenerate branch also contains \(e^{Cm^6fL}(C/k)^{kf}\). Correspondingly `SizeKRel` separately requires \(x^\theta m^6L\le k\log k\), a leading \(x^3\) floor up to logarithms. There is decay available to reanalyze, but the existing loop theorem cannot be invoked with its fifth-power premise deleted. [Loop parameters and both majorants](../../lean/src/Formalism/FlagUnipotentLattices/CardSubmodulesAndLinearEquivBounds.lean#L694) · [Actual invocation of the rank premise](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/CokernelGLCounts/RankPointCounts/LoopsCut.lean#L140) · [Independent sixth-power inequality](../../lean/src/Formalism/SharpRestriction/ElevenLe.lean#L42)

3. **`SizeRho` and `SizeLa` give the \(3/2\) wall directly.** Their first nonnegative term gives \(4(2n\delta_1)x^\varepsilon\mathrm{LaG}/k\le x^{-2}\). With \(\delta_1=x^{-\varepsilon/8}\) and \(\mathrm{LaG}\ge x^\varepsilon\), this yields
   \[
   k\ge8n x^{2+15\varepsilon/8},\qquad
   n\ge 8x^{2+31\varepsilon/8}/m\ge4x^{3/2+63\varepsilon/16}.
   \]
   For \(a=4\) this even beats the modified lower clause in its \(\varepsilon\)-power at concrete \(m\). For \(a<4\) it beats it in leading power. The second rank cap also has a downstream use in divisibility: it pays the error \(2r\log R_0/R_0^2\). `LinkDIV_at` itself has no explicit \(m^5\) clause. [Definitions of \(\mathrm{szNst},\mathrm{LaG},\rho\)](../../lean/src/Formalism/SharpRestriction/ElevenLe.lean#L13) · [Exact \(\rho\) inequality](../../lean/src/Formalism/SharpRestriction/ElevenLe.lean#L68) · [`LinkDIV_at`](../../lean/src/Formalism/SharpRestriction/GlobalTheoremInputs.lean#L77) · [Radius in the divisibility proof](../../lean/src/Formalism/SharpRestriction/LevelLetterCocycles/NEqRZeroMulXPow.lean#L773)

4. **\(m^4\le f\) is an independent standing premise.** It gives \(n\ge m^4/2\ge \tfrac12x^{2-\varepsilon/4}\) and, with the preceding \(\rho\) inequality, \(k\ge4x^{4+13\varepsilon/8}\). `SizeN` and `SizeM` even prove \(m^4\le n\) under the original schedules. Actual consumers include the differing-letter separation numerics, the shifted-parameter gap comparison, and the prime-ideal sum. The last use illustrates the distinction between a current dependency and mathematical necessity: its numerical application only needs sufficient \(k-m\) and \(32f\le2^{k-m}\). [Standing premise](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/StandingNumericalData.lean#L117) · [Derivation from the original windows](../../lean/src/Formalism/LocalRingCardinality/FourthPowerRankLeNF.lean#L8) · [Separation](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/BruhatCellsKronecker/ShiftedParametersOfDifferingLetters.lean#L716) · [Shifted gap](../../lean/src/Formalism/LocalToGlobal/SiegelLatticeTheory/TraceIntegralEstimates/MomTie.lean#L133) · [Prime-sum comparison](../../lean/src/Formalism/SharpRestriction/CuspSpanNormBounds/SchurRelationsDiscreteSeries.lean#L850)

5. **The size-window argument explicitly needs \(x^2\le 2^{e_2}\le n\).** With `SizeRho` this gives \(k\ge8x^{4+15\varepsilon/8}\). There is also a quantitative reason why merely deleting that line would accomplish little. Put \(H_0=2^{e_2}\). Dividing the `tOrders` charge by its allowed `sg * unitU`, for a fixed positive short-order constant, requires
   \[
   H_0\ \ge\ \frac{C_{\rm ord}}{25K}\,
   x^{2-4\varepsilon}\lfloor x^{\varepsilon/4}\rfloor
   \log^2\!\bigl(H_0\max(Y,X'')\bigr).
   \]
   Since \(X''=xnX'\) and \(\log X'=x^{\varepsilon/3}\), that majorant alone requires \(H_0\gg x^{2-37\varepsilon/12}\) for fixed \(\varepsilon>0\). A separate level-letter estimate also extracts \(x^2\le n\) directly from `SizeN`. Reaching the \(3/2\) column would require changing the short-order analysis as well as the Bessel and loop arguments. [Hard window](../../lean/src/Formalism/SizeWindowBrackets/WindowSettingSatisfiable.lean#L95) · [Short-order charge and allowance](../../lean/src/Formalism/SizeWindowBrackets/WindowSettingSatisfiable.lean#L147) · [Use in the window proof](../../lean/src/Formalism/SizeWindowBrackets/ChainSlopeWindows/OneLeThresholdMulPowers.lean#L601) · [Direct level-letter use](../../lean/src/Formalism/SharpRestriction/LevelLetterCocycles/ThetaScalarFamilyOfEigenvalue.lean#L245)

The most consequential open estimate is the **quadratically weighted arithmetic sampling bound in its original frame**. A quartic proof of that bound would improve both problematic row amplitudes. A quartic proof only for the normalized continuous moment would leave two fifth-power conversion costs. Even the stronger sampling result would leave independent global work before the leading ranks could move from \((2,9/2)\) toward \((2,4)\). The \((3/2,7/2)\) pair requires further changes outside the Bessel theory. These are deductions from the source inequalities in a read-only audit. No revised Lean theorem or retuned family was compiled or constructed.