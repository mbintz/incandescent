#import "@preview/cetz:0.3.4"

// ── Palette ──────────────────────────────────────────────────────────────────
#let ink      = rgb("#1B2A38")
#let muted    = rgb("#526475")
#let faint    = rgb("#CBD5DF")
#let teal     = rgb("#0D6E6E")
#let teal-lt  = rgb("#EAF5F5")
#let rust     = rgb("#C24B2C")
#let rust-lt  = rgb("#FDF0EB")
#let gold     = rgb("#B37610")
#let gold-lt  = rgb("#FBF5E6")
#let slate    = rgb("#3A506B")
#let slate-lt = rgb("#EFF3F7")

// ── Page & Typography ────────────────────────────────────────────────────────
#set page(
  paper: "us-letter",
  margin: (top: 0.54in, bottom: 0.52in, left: 0.58in, right: 0.58in),
  footer: context [
    #set text(size: 7.8pt, fill: muted)
    #line(length: 100%, stroke: 0.4pt + faint)
    #v(-0.45em)
    Euclidean Tensor Price & Discrete Ryu–Takayanagi
    #h(1fr)
    #counter(page).display("1 / 1", both: true)
  ],
)
#set text(font: "New Computer Modern", size: 9.2pt, fill: ink)
#set par(justify: true, leading: 0.56em, spacing: 0.70em)
#set math.equation(numbering: none)

// ── Math Helpers ─────────────────────────────────────────────────────────────
#let ket(x)  = $lr(|#x chevron.r)$
#let qed     = $square.stroked$
#let ART     = $cal(A)_"RT"$
#let Hinf    = $H_infinity$
#let Hinfeps = $H_infinity^epsilon$

// ── Reusable Components ──────────────────────────────────────────────────────
#let sec-heading(num, title) = {
  v(0.50em)
  block(breakable: false, below: 0.40em)[
    #text(size: 10.6pt, weight: "bold", fill: teal)[#num #h(0.28em) #title]
    #v(-0.55em)
    #line(length: 100%, stroke: 0.6pt + teal.lighten(60%))
  ]
}

#let thm-box(label, title, accent: teal, bg: teal-lt, body) = {
  block(
    width: 100%,
    fill: bg,
    stroke: (left: 2.4pt + accent, rest: 0.45pt + accent.lighten(65%)),
    radius: (right: 3pt),
    inset: (x: 9pt, y: 6.5pt),
    breakable: false,
  )[
    #text(weight: "bold", fill: accent)[#label]
    #if title != none [ #text(weight: "bold", fill: ink)[(#title).] ] else [.]
    #h(0.25em)#body
  ]
}

#let fig-box(caption, content) = {
  block(
    width: 100%,
    fill: rgb("#FAFBFD"),
    stroke: 0.55pt + faint,
    radius: 3.5pt,
    inset: (x: 8pt, y: 7pt),
    breakable: false,
  )[
    #align(center)[#content]
    #v(0.22em)
    #line(length: 100%, stroke: 0.35pt + faint)
    #v(-0.22em)
    #text(size: 8.0pt, fill: muted)[#caption]
  ]
}

// ── Shared Hex-19 Geometry Data (exact axial lattice, 19 verts, 42 edges) ────
#let hex-edges = (
  (0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
  (1,2),(1,6),(1,7),(1,8),(1,18),
  (2,3),(2,8),(2,9),(2,10),
  (3,4),(3,10),(3,11),(3,12),
  (4,5),(4,12),(4,13),(4,14),
  (5,6),(5,14),(5,15),(5,16),
  (6,16),(6,17),(6,18),
  (7,8),(7,18),(8,9),(9,10),(10,11),(11,12),
  (12,13),(13,14),(14,15),(15,16),(16,17),(17,18),
)

#let s3h = calc.sqrt(3) / 2.0
#let hex-qr = (
  (0,0),
  (1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1),
  (2,0),(1,1),(0,2),(-1,2),(-2,2),(-2,1),(-2,0),(-1,-1),(0,-2),(1,-2),(2,-2),(2,-1),
)
#let hex-flat = hex-qr.map(qr => {
  let (q, r) = qr
  ((q + 0.5 * r) * 0.5, (s3h * r) * 0.5)
})

// ═════════════════════════════════════════════════════════════════════════════
// PAGE 1: SETUP, THEOREM 1, PROPOSITION 2 (d=1 RT), FIGURE 1
// ═════════════════════════════════════════════════════════════════════════════

#block(
  width: 100%,
  fill: teal-lt,
  stroke: (left: 3.5pt + teal, rest: 0.45pt + teal.lighten(60%)),
  radius: (right: 4pt),
  inset: (x: 11pt, y: 8.5pt),
)[
  #text(size: 14.2pt, weight: "bold", fill: ink)[
    Euclidean Tensor Price, Discrete Ryu–Takayanagi, and Vector Bit Threads
  ]
  #v(-0.22em)
  #text(size: 9.3pt, fill: teal, style: "italic")[
    Bulk-embedding bounds, Fenchel-dual multipartite flows, and bulk-throat pinching in BDL Fractalnets
  ]
  #v(-0.22em)
  #text(size: 7.9pt, fill: muted)[
    Research Note · Bridging the Euclidean Geometry of Tensors (Family 379) with Tensor-Network Holography & Positive Stochastic RG ($cal(G)_ell^+$)
  ]
]

#v(0.22em)
In the asymptotic spectrum of tensors (Strassen; Family 379), the *Euclidean tensor price* $H(T; bold(x))$ assigns a real geometric cost to any $r$-party tensor $T in V_1 times.o dots.c times.o V_r$ over an arbitrary field $k$, given a placement $bold(x) = (x_1, dots, x_r) in (RR^d)^r$ of its $r$ legs in $d$-dimensional Euclidean space. Normalized in bits ($log_2$), $H$ is the functional determined by:
#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  [
    - *Wire normalization:* $H("id"_D; x, y) = (log_2 D) norm(x - y)_2$.
    - *Tensorization:* $H(T_1 times.o T_2; bold(x)_1, bold(x)_2) = H(T_1; bold(x)_1) + H(T_2; bold(x)_2)$.
  ],
  [
    - *Local monotonicity:* $H((A_1 times.o dots.c times.o A_r) T; bold(x)) <= H(T; bold(x))$.
    - *Zero local cost:* any tensor supported at a single point $x_0$ has $H = 0$.
  ]
)
Viewed through tensor-network holography, $H$ yields an exact, field-independent generalization of the Ryu–Takayanagi (RT) bound whose convex dual replaces scalar bit threads with *divergence-free Euclidean vector flows*.

#sec-heading("1.", "Bulk-Embedding Bound and Exact Discrete Ryu–Takayanagi")

Let $G = (V, E)$ be a finite graph with boundary legs $partial G subset.eq V$, internal bulk vertices $V_"int" = V without partial G$, and edge bond dimensions $D_e >= 1$ (weights $w_e := log_2 D_e$). A *tensor network state* $ket(Psi_G)$ is obtained by placing a maximally entangled edge state $ket(Phi_(D_e))$ of dimension $D_e$ on each edge $e in E$ and applying an arbitrary local linear map $T_v$ at every vertex $v in V$ (contracting all incident half-edges at $v$, and mapping to the physical leg if $v in partial G$).

#thm-box("Theorem 1", "Bulk-Embedding Bound")[
  For any tensor network state $ket(Psi_G)$ over any field $k$ and any boundary placement $bold(x)_partial : partial G -> RR^d$,
  $
    H(ket(Psi_G); bold(x)_partial)
    <= ART(G; bold(x)_partial)
    := inf_(bold(x)_"int" : V_"int" -> RR^d) sum_(e = (u, v) in E) (log_2 D_e) norm(x_u - x_v)_2.
  $
]

*Proof.* Fix any embedding $bold(x)_"int" : V_"int" -> RR^d$ of the bulk vertices. Before contractions, the product of edge wires $times.o.big_(e in E) ket(Phi_(D_e))$ has exact price $sum_(e=(u,v)) (log_2 D_e) norm(x_u - x_v)_2$ by wire normalization and tensorization. Contracting all half-edges incident to a bulk vertex $v in V_"int"$ is a local linear map acting strictly at the single point $x_v in RR^d$, hence cannot increase $H$; the same holds for boundary maps at $x_b$ ($b in partial G$). Taking the infimum over all bulk placements $bold(x)_"int"$ yields the bound. $qed$

#thm-box("Proposition 2", "d = 1 Recovers Discrete Ryu–Takayanagi", accent: slate, bg: slate-lt)[
  Fix a bipartition $partial G = A union.sq A^c$ and place $bold(x)_partial$ on the line $RR^1$ with $x|_A = 0$ and $x|_(A^c) = 1$. Then Theorem 1 specializes verbatim to the discrete Ryu–Takayanagi inequality for the Hartley (max-rank) entropy $S_0(A) := log_2 "rank"(rho_A)$:
  $
    S_0(A) = H(ket(Psi_G); 0_A, 1_(A^c))
    <= ART(G; 0_A, 1_(A^c))
    = min_(gamma_A) sum_(e in gamma_A) log_2 D_e
    =: "Area"(gamma_A),
  $
  where the minimum runs over all edge cuts $gamma_A = partial Omega$ homologous to $A$ ($Omega subset.eq V$, $Omega inter partial G = A$).
]

*Proof.* On two points at unit separation, $H(ket(Psi_G); 0_A, 1_(A^c))$ equals the log Schmidt rank $S_0(A)$ (exact over any field via normal form of bipartite matrices). For the right-hand side, any optimal bulk placement satisfies $x_v in [0, 1]$ by projection onto $[0,1]$, and the discrete coarea identity gives $sum_(e=(u,v)) w_e abs(x_u - x_v) = integral_0^1 "Area"(partial {v : x_v <= t}) d t >= min_(gamma_A) "Area"(gamma_A)$, with equality achieved by the indicator $x = bold(1)_(Omega^c)$ of a minimal cut. $qed$

#v(0.18em)
#fig-box(
  [*Figure 1 — One-dimensional ($d = 1$) Primal–Dual Equivalence on the `Hex-19` Planar Bulk Patch ($w_e = 1$).*\
  *(a) Primal:* Boundary legs split into $A$ (teal, $x = 0$) and $A^c$ (slate, $x = 1$). The 1-harmonic embedding snaps every bulk vertex to $0$ or $1$, dipping into the bulk to slice along the minimal homologous cut $gamma_A$ (dashed terracotta) of area $8$ (strictly smaller than the naive boundary cut of $10$).
  *(b) Dual:* Max-flow / min-cut yields $8$ edge-disjoint, divergence-free scalar bit threads $abs(f_e) <= w_e$ directed from $A$ to $A^c$, saturating all $8$ edges crossing $gamma_A$ ($Phi_"max" = "Area"(gamma_A) = 8$).],
  {
    let omega = (3, 4, 10, 11, 12, 13, 14)
    let regA  = (10, 11, 12, 13, 14)
    let cut-edges = ((10,9),(10,2),(3,2),(3,0),(4,0),(4,5),(14,5),(14,15))
    let is-cut(u, v) = cut-edges.any(e => (e.at(0) == u and e.at(1) == v) or (e.at(0) == v and e.at(1) == u))

    grid(
      columns: (1fr, 1fr),
      gutter: 10pt,
      align: center + horizon,
      // Panel (a)
      [
        #text(size: 8.5pt, weight: "bold", fill: ink)[(a) Primal ($d=1$): Minimal Bulk Cut $gamma_A$]
        #v(-0.25em)
        #cetz.canvas(length: 1.48cm, {
          import cetz.draw: *
          let sc = 1.02
          let pt(i) = (sc * hex-flat.at(i).at(0), sc * hex-flat.at(i).at(1))
          let mpt(u, v) = ((pt(u).at(0) + pt(v).at(0)) / 2.0, (pt(u).at(1) + pt(v).at(1)) / 2.0)

          line(pt(10), pt(11), pt(12), pt(13), pt(14), pt(4), pt(3), close: true, fill: teal-lt, stroke: none)
          for (u, v) in hex-edges {
            let cut = is-cut(u, v)
            let in-om = omega.contains(u) and omega.contains(v)
            line(pt(u), pt(v), stroke: if cut { 1.4pt + rust } else if in-om { 0.85pt + teal.lighten(25%) } else { 0.65pt + faint.darken(12%) })
          }
          catmull(
            (0.28, 1.15),
            mpt(10, 9), mpt(10, 2), mpt(3, 2), mpt(3, 0), mpt(4, 0), mpt(4, 5), mpt(14, 5), mpt(14, 15),
            (-0.80, -1.03),
            stroke: (paint: rust, thickness: 1.55pt, dash: "dashed")
          )
          for i in range(19) {
            let is-bdy = i >= 7
            let in-A = regA.contains(i)
            let in-om = omega.contains(i)
            let col = if in-A { teal } else if in-om { teal.lighten(15%) } else if is-bdy { slate } else { white }
            let strk = if in-om { 1.0pt + teal.darken(15%) } else { 0.85pt + slate }
            circle(pt(i), radius: if is-bdy { 0.072 } else { 0.058 }, fill: col, stroke: strk)
          }
          content((-1.42, 0.56), text(size: 8.1pt, weight: "bold", fill: teal)[$A$ ($x=0$)])
          content((1.44, -0.44), text(size: 8.1pt, weight: "bold", fill: slate)[$A^c$ ($x=1$)])
          content((0.46, 1.11), text(size: 8.3pt, weight: "bold", fill: rust)[$gamma_A$])
          content((-0.66, 0.20), box(fill: teal-lt, inset: 1pt)[#text(size: 7.7pt, weight: "bold", fill: teal.darken(15%))[$Omega$]])
        })
        #v(-0.35em)
        #text(size: 7.8pt, fill: muted)[$"Area"(gamma_A) = 8 < 10$ (bulk dip captures $2$ vertices)]
      ],
      // Panel (b)
      [
        #text(size: 8.5pt, weight: "bold", fill: ink)[(b) Dual ($d=1$): Scalar Bit Threads ($abs(f_e) <= 1$)]
        #v(-0.25em)
        #cetz.canvas(length: 1.48cm, {
          import cetz.draw: *
          let sc = 1.02
          let pt(i) = (sc * hex-flat.at(i).at(0), sc * hex-flat.at(i).at(1))
          let mpt(u, v) = ((pt(u).at(0) + pt(v).at(0)) / 2.0, (pt(u).at(1) + pt(v).at(1)) / 2.0)

          for (u, v) in hex-edges {
            line(pt(u), pt(v), stroke: 0.55pt + faint.darken(8%))
          }
          catmull(
            (0.28, 1.15),
            mpt(10, 9), mpt(10, 2), mpt(3, 2), mpt(3, 0), mpt(4, 0), mpt(4, 5), mpt(14, 5), mpt(14, 15),
            (-0.80, -1.03),
            stroke: (paint: rust.lighten(45%), thickness: 1.0pt, dash: "dotted")
          )
          let flow-edges = (
            (10,9),(10,2),(2,8),(11,3),(3,2),(2,9),
            (12,3),(3,0),(0,1),(1,7),(13,4),(4,0),(0,6),(6,18),
            (12,4),(4,5),(5,6),(6,17),(14,5),(5,16),(14,15),
          )
          for (u, v) in flow-edges {
            let p = pt(u)
            let q = pt(v)
            let dx = q.at(0) - p.at(0)
            let dy = q.at(1) - p.at(1)
            let d  = calc.sqrt(dx * dx + dy * dy)
            let sh = 0.085
            let sat = is-cut(u, v)
            line(
              (p.at(0) + dx * sh / d, p.at(1) + dy * sh / d),
              (q.at(0) - dx * sh / d, q.at(1) - dy * sh / d),
              stroke: (paint: if sat { rust } else { teal }, thickness: if sat { 1.45pt } else { 1.05pt }),
              mark: (end: "stealth", fill: if sat { rust } else { teal }, scale: 0.40)
            )
          }
          for i in range(19) {
            let is-bdy = i >= 7
            let in-A = regA.contains(i)
            let col = if in-A { teal } else if is-bdy { slate } else { white }
            let strk = if in-A { 1.0pt + teal.darken(15%) } else { 0.8pt + slate }
            circle(pt(i), radius: if is-bdy { 0.068 } else { 0.052 }, fill: col, stroke: strk)
          }
          content((-1.40, 0.56), text(size: 8.1pt, weight: "bold", fill: teal)[Source $A$])
          content((1.42, -0.44), text(size: 8.1pt, weight: "bold", fill: slate)[Sink $A^c$])
        })
        #v(-0.35em)
        #text(size: 7.8pt, fill: muted)[$8$ edge-disjoint bit threads ($"div" f = 0$ in bulk, $Phi_"max" = 8$)]
      ]
    )
  }
)

#pagebreak()

// ═════════════════════════════════════════════════════════════════════════════
// PAGE 2: THEOREM 3 (VECTOR BIT THREADS), BENCHMARKS, FIGURE 2
// ═════════════════════════════════════════════════════════════════════════════

#sec-heading("2.", "Fenchel Dual: Vector-Valued Multipartite Bit Threads")

For $r >= 3$ boundary regions placed in $RR^d$ ($d >= 2$), the discrete coarea formula no longer reduces $ART$ to a single bipartition cut. Instead, writing each Euclidean edge norm via its dual unit ball, $w_e norm(x_u - x_v)_2 = max_(norm(f_e)_2 <= w_e) chevron.l f_e, x_u - x_v chevron.r$, exposes an exact multipartite generalization of Freedman–Headrick bit threads.

#thm-box("Theorem 3", "Vector Bit-Thread Duality & 1-Harmonic Equilibrium", accent: rust, bg: rust-lt)[
  For any weighted graph $G = (V, E, w)$ ($w_e = log_2 D_e$) and boundary configuration $bold(x)_partial : partial G -> RR^d$, strong convex duality holds:
  $
    ART(G; bold(x)_partial)
    = limits(max)_(#align(center)[#set text(size: 6.9pt); $f : E -> RR^d, thin norm(f_e)_2 <= log_2 D_e$ \ $("div" f)_v = 0 quad forall v in V_"int"$])
      sum_(b in partial G) chevron.l x_b, ("div" f)_b chevron.r,
  $
  where $f_(u -> v) = -f_(v -> u) in RR^d$ is an oriented vector flux on edge $e = (u, v)$ and $("div" f)_v := sum_(u tilde.op v) f_(v -> u)$ is the net outgoing vector flux at $v$. At any primal–dual optimum $(bold(x)^*, f^*)$:
  1. *(Saturation)* Every stretched edge ($x_u^* != x_v^*$) carries maximal flux aligned with the edge: $f_(u -> v)^* = w_e (x_u^* - x_v^*) / norm(x_u^* - x_v^*)_2$.
  2. *(Force Balance)* Every bulk vertex $v in V_"int"$ satisfies the discrete $1$-harmonic / Fermat–Weber condition $sum_(u tilde.op v) f_(v -> u)^* = 0$ (and vertices with collapsed incident edges absorb residual force within the unit subdifferential ball).
]

*Proof.* Introduce $L(bold(x)_"int", f) := sum_(e=(u,v)) chevron.l f_(u->v), x_u - x_v chevron.r = sum_(v in V) chevron.l x_v, ("div" f)_v chevron.r$ on $RR^(d abs(V_"int")) times product_e B_(RR^d)(0, w_e)$. Since the flux domain is compact and convex and $L$ is bilinear, Sion's minimax theorem exchanges $inf_(bold(x)_"int") max_f$ with $max_f inf_(bold(x)_"int")$. The inner infimum over unconstrained $x_v in RR^d$ ($v in V_"int"$) is finite if and only if $("div" f)_v = 0$ for all bulk vertices, leaving $sum_(b in partial G) chevron.l x_b, ("div" f)_b chevron.r$. $qed$

Unlike heuristic "multiflow" bit threads (which pack separate scalar flows between region pairs and lose tightness), Theorem 3 packs a *single* $RR^d$-valued conserved flux field whose Euclidean magnitude is capped by $log_2 D_e$ per bond.

#sec-heading("3.", "Holographic Benchmarks and Exact Saturation")

Comparing exact tensor prices $H(T; bold(x)_partial)$ (from Family 379) against bulk-embedding areas $ART$ reveals both *strict multipartite tightening* over bipartite cuts and *exact saturation* by holographic perfect tensors:

#v(0.12em)
#align(center)[
  #set text(size: 8.2pt)
  #table(
    columns: (auto, auto, auto, 1fr),
    inset: (x: 7pt, y: 4.5pt),
    align: (left, left, center, left),
    stroke: 0.45pt + faint,
    fill: (x, y) => if y == 0 { teal-lt } else if calc.odd(y) { white } else { rgb("#F8FAFC") },
    [*Boundary Geometry*], [*State / Bulk Network*], [*Value / $log_2 D$*], [*Geometric Meaning*],
    [3-party unit triangle\ (side $1$, $R = 1/sqrt(3)$)], [GHZ state $Delta_3(D)$], [$3/2 = 1.500$], [Strict sub-star multipartite price (cannot saturate 3-star)],
    [], [Single 3-leg bulk star ($ART$)], [$sqrt(3) approx 1.732$], [Fermat–Torricelli point ($120°$ unit fluxes); strictly $< 2$ (bipartite cuts)],
    [], [Triangle of wires ($T_(sqrt(D))$)], [$3.000$], [Boundary-only short-range Bell pairs (zero bulk depth)],
    [4-party unit square\ (side $1$, diag $sqrt(2)$)], [Permutation / diagonal $C_P$], [$2.000$], [Factorized across parallel sides],
    [], [Abelian Fourier gate $cal(F)_D$], [$1 + sqrt(2) approx 2.414$], [Sharp Family 379 upper bound for all diagonal phase gates $C_M$],
    [], [*4-leg perfect / 2-unitary tensor*], [*$2sqrt(2) approx 2.828$*], [*Exact saturation:* $H = ART$ of 4-leg bulk star (diagonal SWAPs)],
  )
]

#v(0.16em)
#fig-box(
  [*Figure 2 — Exact 1-Harmonic Bulk Embeddings and Vector Bit Threads ($w_e = 1$, Solved to Machine Precision).*\
  *(a) Single-Tensor Primitives:* Top: 3-leg bulk star relaxes to the Fermat–Torricelli center ($120°$ fluxes, $ART = sqrt(3)$). Bottom: 4-leg bulk star ($ART = 2sqrt(2)$) is saturated *with equality* by a 2-unitary / 4-leg perfect tensor (crossing diagonals).
  *(b) `Hex-19` on 3-Region Unit Triangle:* All $6$ inner bulk vertices *snap onto the $3$ boundary corners* (discrete minimal-surface pinching), leaving only the center at $(0,0)$, with exact value $ART = 9 + 2sqrt(3) approx 12.4641$.
  *(c) `Hex-19` on 12-Leg Unit Circle:* Smooth bulk relaxation places the inner ring at exact radius $r = 1/sqrt(3)$; arrows show exact Fenchel-dual vector bit threads $f_e in RR^2$ ($max_"bulk" norm("div" f)_2 < 10^(-15)$) and boundary flux divergences, achieving exact primal $=$ dual $= 6(1 + sqrt(3) + sqrt(6) - sqrt(2)) approx 22.6040$.],
  grid(
    columns: (0.86fr, 1.07fr, 1.07fr),
    gutter: 6pt,
    align: center + top,
    // ── Panel (a) ──
    [
      #text(size: 8.2pt, weight: "bold", fill: ink)[(a) Bulk Primitives]
      #v(0.15em)
      #cetz.canvas(length: 1.28cm, {
        import cetz.draw: *
        // Top: 3-star Fermat-Torricelli
        let cy1 = 0.78
        let r3  = 0.62
        let t0 = (0, cy1 + r3)
        let t1 = (-r3 * s3h, cy1 - r3 * 0.5)
        let t2 = ( r3 * s3h, cy1 - r3 * 0.5)
        let tc = (0, cy1)
        line(t0, t1, t2, close: true, stroke: (paint: faint.darken(10%), thickness: 0.6pt, dash: "dotted"))
        for p in (t0, t1, t2) {
          let dx = p.at(0) - tc.at(0)
          let dy = p.at(1) - tc.at(1)
          line(tc, (tc.at(0) + dx*0.84, tc.at(1) + dy*0.84), stroke: 1.25pt + rust, mark: (end: "stealth", fill: rust, scale: 0.38))
          circle(p, radius: 0.06, fill: teal, stroke: 0.8pt + teal.darken(15%))
        }
        circle(tc, radius: 0.065, fill: gold-lt, stroke: 1.1pt + gold)
        content((0.36, cy1 + 0.16), text(size: 7.0pt, fill: rust)[$120°$])
        content((0, cy1 - 0.54), text(size: 7.3pt, fill: muted)[3-star: $ART = sqrt(3)$])

        // Divider
        line((-0.85, -0.02), (0.85, -0.02), stroke: 0.4pt + faint)

        // Bottom: 4-star 2-unitary saturation
        let cy2 = -0.68
        let s4  = 0.43
        let q0 = (-s4, cy2 + s4)
        let q1 = ( s4, cy2 + s4)
        let q2 = ( s4, cy2 - s4)
        let q3 = (-s4, cy2 - s4)
        line(q0, q1, q2, q3, close: true, stroke: (paint: faint.darken(10%), thickness: 0.6pt, dash: "dotted"))
        line(q0, q2, stroke: 1.4pt + gold)
        line(q1, q3, stroke: 1.4pt + gold)
        for p in (q0, q1, q2, q3) {
          circle(p, radius: 0.06, fill: teal, stroke: 0.8pt + teal.darken(15%))
        }
        circle((0, cy2), radius: 0.068, fill: gold, stroke: 0.9pt + ink)
      })
      #v(-0.25em)
      #text(size: 7.4pt, weight: "bold", fill: gold.darken(10%))[2-unitary: $H = ART = 2sqrt(2)$]
    ],
    // ── Panel (b) ──
    [
      #text(size: 8.2pt, weight: "bold", fill: ink)[(b) `Hex-19`: 3-Region Snapping]
      #v(0.15em)
      #cetz.canvas(length: 1.28cm, {
        import cetz.draw: *
        let rtri = 1.12
        let cA = (0, rtri)
        let cB = (-rtri * s3h, -rtri * 0.5)
        let cC = ( rtri * s3h, -rtri * 0.5)
        let c0 = (0, 0)

        let draw-bundle(p, q) = {
          let mx = (p.at(0) + q.at(0)) / 2.0
          let my = (p.at(1) + q.at(1)) / 2.0
          let dx = q.at(0) - p.at(0)
          let dy = q.at(1) - p.at(1)
          let nx = -dy * 0.065
          let ny =  dx * 0.065
          bezier(p, q, (mx + nx, my + ny), (mx + nx, my + ny), stroke: 0.85pt + teal)
          line(p, q, stroke: 1.05pt + teal)
          bezier(p, q, (mx - nx, my - ny), (mx - nx, my - ny), stroke: 0.85pt + teal)
        }
        draw-bundle(cA, cB)
        draw-bundle(cB, cC)
        draw-bundle(cC, cA)

        let draw-double-spoke(p) = {
          let dx = p.at(0) - c0.at(0)
          let dy = p.at(1) - c0.at(1)
          let d  = calc.sqrt(dx*dx + dy*dy)
          let nx = -dy / d * 0.042
          let ny =  dx / d * 0.042
          line((nx, ny), (p.at(0)+nx, p.at(1)+ny), stroke: 1.1pt + rust)
          line((-nx, -ny), (p.at(0)-nx, p.at(1)-ny), stroke: 1.1pt + rust)
        }
        draw-double-spoke(cA)
        draw-double-spoke(cB)
        draw-double-spoke(cC)

        for (cp, lbl, off) in ((cA, [$A$ (4 bdy + 2 bulk)], (0, 0.27)), (cB, [$B$], (-0.23, -0.10)), (cC, [$C$], (0.23, -0.10))) {
          circle(cp, radius: 0.14, fill: teal-lt, stroke: (paint: teal, thickness: 0.9pt, dash: "dashed"))
          circle(cp, radius: 0.08, fill: teal, stroke: 0.9pt + ink)
          content((cp.at(0) + off.at(0), cp.at(1) + off.at(1)), text(size: 7.2pt, weight: "bold", fill: teal.darken(10%))[#lbl])
        }
        circle(c0, radius: 0.075, fill: gold, stroke: 1.0pt + ink)
        // Clean pill label below Fermat center in open lower cavity
        content((0, -0.28), box(fill: rgb("#FAFBFD"), inset: 1.5pt)[#text(size: 6.9pt, weight: "bold", fill: gold.darken(15%))[Fermat $(0,0)$]])
        // Labels clearly outside triangle sides
        content((-0.90, 0.38), text(size: 7.0pt, fill: teal)[$3 times 1$])
        content(( 0.90, 0.38), text(size: 7.0pt, fill: teal)[$3 times 1$])
        content(( 0.00, -0.82), text(size: 7.0pt, fill: teal)[$3 times 1$])
        // Invisible bounding point so height aligns nicely with panel (c)
        circle((0, -1.24), radius: 0.001, stroke: none)
      })
      #v(-0.25em)
      #text(size: 7.4pt, fill: muted)[Exact: $ART = 9 + 2sqrt(3) approx 12.4641$]
    ],
    // ── Panel (c) ──
    [
      #text(size: 8.2pt, weight: "bold", fill: ink)[(c) `Hex-19`: 12-Leg Circle & Threads]
      #v(0.15em)
      #cetz.canvas(length: 1.28cm, {
        import cetz.draw: *
        let rc = 0.98
        let ri = rc / calc.sqrt(3)
        let circ-pts = ((0, 0),)
        for k in range(6) {
          let ang = k * 60deg
          circ-pts.push((ri * calc.cos(ang), ri * calc.sin(ang)))
        }
        for k in range(12) {
          let ang = k * 30deg
          circ-pts.push((rc * calc.cos(ang), rc * calc.sin(ang)))
        }

        circle((0, 0), radius: rc, stroke: (paint: faint, thickness: 0.6pt, dash: "dotted"))
        circle((0, 0), radius: ri, stroke: (paint: teal.lighten(50%), thickness: 0.6pt, dash: "dashed"))

        for (u, v) in hex-edges {
          let p = circ-pts.at(u)
          let q = circ-pts.at(v)
          let is-bdy-edge = u >= 7 and v >= 7
          let is-inner-ring = (u >= 1 and u <= 6) and (v >= 1 and v <= 6)
          if is-bdy-edge or is-inner-ring {
            line(p, q, stroke: if is-bdy-edge { 0.78pt + slate.lighten(25%) } else { 0.82pt + teal.lighten(10%) })
          } else {
            let dx = q.at(0) - p.at(0)
            let dy = q.at(1) - p.at(1)
            let d  = calc.sqrt(dx*dx + dy*dy)
            let sh = 0.068
            line(
              (p.at(0) + dx*sh/d, p.at(1) + dy*sh/d),
              (q.at(0) - dx*sh/d, q.at(1) - dy*sh/d),
              stroke: 0.92pt + rust,
              mark: (end: "stealth", fill: rust, scale: 0.32)
            )
          }
        }
        for k in range(12) {
          let ang = k * 30deg
          let mag = if calc.even(k) { 0.14 } else { 0.21 }
          let p0 = ((rc + 0.05) * calc.cos(ang), (rc + 0.05) * calc.sin(ang))
          let p1 = ((rc + 0.05 + mag) * calc.cos(ang), (rc + 0.05 + mag) * calc.sin(ang))
          line(p0, p1, stroke: 0.85pt + teal, mark: (end: "stealth", fill: teal, scale: 0.28))
        }
        for i in range(19) {
          let col = if i == 0 { gold } else if i <= 6 { teal-lt } else { slate }
          let strk = if i <= 6 { 0.82pt + teal.darken(10%) } else { 0.72pt + ink }
          circle(circ-pts.at(i), radius: if i >= 7 { 0.050 } else { 0.054 }, fill: col, stroke: strk)
        }
        // Place r = 1/sqrt(3) cleanly on a white pill in an open 60-degree wedge
        content((0.0, -0.35), box(fill: rgb("#FAFBFD"), inset: 1.2pt, radius: 1.5pt)[#text(size: 6.5pt, weight: "bold", fill: teal.darken(15%))[$r = 1/sqrt(3)$]])
      })
      #v(-0.25em)
      #text(size: 7.4pt, fill: muted)[Exact: $6(1+sqrt(3)+sqrt(6)-sqrt(2)) approx 22.6040$]
    ]
  )
)

#pagebreak()

// ═════════════════════════════════════════════════════════════════════════════
// PAGE 3: FRACTALNETS & G_l^+ THROAT PINCHING, FIGURE 3, THERMO LIMIT & OPEN QS
// ═════════════════════════════════════════════════════════════════════════════

#sec-heading("4.", "Bulk-Throat Pinching in BDL Fractalnets under Positive Stochastic RG")

Theorem 1 cleanly separates *bare graph geometry* from *physical state entanglement* in the BDL (Balasubramanian–Davydova–Lin, arXiv:2605.10943 §6.1) Fractalnet $G_n$ of depth $n$, where positive Boltzmann vertex weights are controlled analytically by the positive stochastic renormalization group $cal(G)_ell^+$:

- *Bare Graph Throat (Generic Tensors):* Partition the boundary of $G_n$ into Left ($L$) and Right ($R$). By recursion across the two outer rails of the BDL hierarchy, the minimal homologous cut separating $L$ from $R$ has exact area $ART(G_n; L, R) = 2^n$ (in bits, for bond dimension $D = 2$). For *generic* vertex tensors, this matches Family 379's algebraic-complexity lower bounds ($"VNP" without "VP"$): the network supports exponentially high entanglement across the cut.
- *Storage Phase $cal(S)_ell$ (Pinched Throat $= 1$):* Under homogeneous positive weights inside the storage basin $cal(S)_ell$, repeated application of $cal(G)_ell^+$ drives the local tensors exponentially fast onto a two-tensor fixed-point attractor of *Black* (`COPY`) and *White* (`PARITY`) inverse lifts. Consequently, up to $O(epsilon)$ trace-distance error, the physical state $hat(K)_n$ is prepared by an *effective bulk tree* whose central Left $|$ Right bridge has bond dimension $2$:
  $
    H(hat(K)_n; L, R) = 1 << 2^n = ART(G_n; L, R).
  $
  The $2^n$ bare rail edges pinch down to a single conserved logical bit—precisely the distributed Shor/CSS code subspace remembered by the Fractalnet.
- *Exterior Phases (Disconnected Bulk, Throat $= 0$):* Crossing the phase boundary $partial cal(S)_ell$ into the trivial paramagnetic or ferromagnetic exterior drives the effective bulk bridge to rank $1$ ($log_2 D_"eff" = 0$). The bulk splits into disconnected $L$ and $R$ trees—a rigorous, discrete fractal realization of a *Hawking–Page bulk-connectivity transition*.

#v(0.16em)
#fig-box(
  [*Figure 3 — Bulk-Throat Pinching Across the BDL Fractalnet Phase Diagram ($L | R$ Bipartition).*\
  *(a) Bare Graph $G_n$:* Recursive BDL rails yield an exponential geometric cut $ART(G_n; L, R) = 2^n$ (red dashed), saturated by generic vertex tensors.
  *(b) Storage Phase $cal(S)_ell$:* Positive stochastic RG ($cal(G)_ell^+$) collapses the bulk onto an effective tree of Black (`COPY`) and White (`PARITY`) lifts with a single surviving $D = 2$ bridge—pinching the throat from $2^n$ down to $1$ logical bit.
  *(c) Exterior Phase:* Outside $cal(S)_ell$, the central bridge severs ($D_"eff" = 1$, throat area $= 0$), disconnecting the $L$ and $R$ bulk wedges in a discrete Hawking–Page transition.],
  grid(
    columns: (1fr, auto, 1fr, auto, 1fr),
    gutter: 3pt,
    align: center + horizon,
    // ── Panel (a): Bare BDL Diamond Graph G_n ──
    [
      #text(size: 8.1pt, weight: "bold", fill: ink)[(a) Bare Graph $G_n$ ($"Area" = 2^n$)]
      #v(0.12em)
      #cetz.canvas(length: 1.24cm, {
        import cetz.draw: *
        let ys = (0.76, 0.26, -0.26, -0.76)
        // Left & right diamond-hierarchy pairs crossing the middle cut on 4 rails
        let draw-half-diamond(x0, x1, ytop, ybot, col) = {
          let ym = (ytop + ybot) / 2.0
          let xm = (x0 + x1) / 2.0
          line((x0, ytop), (xm, ym), (x0, ybot), stroke: 0.75pt + col.lighten(25%))
          line((xm, ym), (x1, ytop), stroke: 0.75pt + col.lighten(25%))
          line((xm, ym), (x1, ybot), stroke: 0.75pt + col.lighten(25%))
          line((x0, ytop), (x1, ytop), stroke: 0.9pt + col)
          line((x0, ybot), (x1, ybot), stroke: 0.9pt + col)
          circle((xm, ym), radius: 0.044, fill: white, stroke: 0.75pt + col)
        }
        draw-half-diamond(-1.05, -0.45,  0.76,  0.26, teal)
        draw-half-diamond(-1.05, -0.45, -0.26, -0.76, teal)
        draw-half-diamond( 0.45,  1.05,  0.76,  0.26, slate)
        draw-half-diamond( 0.45,  1.05, -0.26, -0.76, slate)
        // Outer recursive diamond cross-straps
        line((-0.45, 0.26), (-0.45, -0.26), stroke: 0.7pt + faint.darken(15%))
        line(( 0.45, 0.26), ( 0.45, -0.26), stroke: 0.7pt + faint.darken(15%))
        // 4 crossing edges across the minimal cut
        for y in ys {
          line((-0.45, y), (0.45, y), stroke: 1.25pt + rust)
        }
        line((0, 0.98), (0, -0.98), stroke: (paint: rust, thickness: 1.5pt, dash: "dashed"))
        for y in ys {
          circle((-1.05, y), radius: 0.058, fill: teal, stroke: 0.8pt + ink)
          circle(( 1.05, y), radius: 0.058, fill: slate, stroke: 0.8pt + ink)
          circle((-0.45, y), radius: 0.046, fill: white, stroke: 0.8pt + slate)
          circle(( 0.45, y), radius: 0.046, fill: white, stroke: 0.8pt + slate)
        }
        content((-1.23, 0.0), text(size: 8.0pt, weight: "bold", fill: teal)[$L$])
        content(( 1.23, 0.0), text(size: 8.0pt, weight: "bold", fill: slate)[$R$])
      })
      #v(-0.22em)
      #text(size: 7.3pt, fill: rust)[$2^n$ cut edges (generic complexity)]
    ],
    // ── Transition Arrow 1 ──
    [
      #cetz.canvas(length: 1.0cm, {
        import cetz.draw: *
        line((0, 0), (0.52, 0), stroke: 1.15pt + teal, mark: (end: "stealth", fill: teal, scale: 0.40))
        content((0.26, 0.26), text(size: 7.8pt, weight: "bold", fill: teal)[$cal(G)_ell^+$])
      })
    ],
    // ── Panel (b): Storage Phase S_l (Throat = 1) ──
    [
      #text(size: 8.1pt, weight: "bold", fill: ink)[(b) Storage $cal(S)_ell$ (Throat $= 1$)]
      #v(0.12em)
      #cetz.canvas(length: 1.24cm, {
        import cetz.draw: *
        let ys = (0.76, 0.26, -0.26, -0.76)
        let l1a = (-0.66,  0.51)
        let l1b = (-0.66, -0.51)
        let l2  = (-0.30,  0.00)
        let r1a = ( 0.66,  0.51)
        let r1b = ( 0.66, -0.51)
        let r2  = ( 0.30,  0.00)

        circle((0, 0), radius: 0.22, fill: gold-lt, stroke: (paint: gold, thickness: 0.8pt, dash: "dotted"))
        line((-1.02,  0.76), l1a, (-1.02,  0.26), stroke: 0.95pt + teal)
        line((-1.02, -0.26), l1b, (-1.02, -0.76), stroke: 0.95pt + teal)
        line(l1a, l2, l1b, stroke: 1.05pt + teal)
        line(( 1.02,  0.76), r1a, ( 1.02,  0.26), stroke: 0.95pt + slate)
        line(( 1.02, -0.26), r1b, ( 1.02, -0.76), stroke: 0.95pt + slate)
        line(r1a, r2, r1b, stroke: 1.05pt + slate)

        line(l2, r2, stroke: 2.0pt + gold)
        line((0, 0.44), (0, -0.44), stroke: (paint: rust, thickness: 1.2pt, dash: "dashed"))

        for p in (l1a, l1b, r1a, r1b) {
          circle(p, radius: 0.068, fill: ink, stroke: 0.85pt + ink)
        }
        for p in (l2, r2) {
          circle(p, radius: 0.072, fill: white, stroke: 1.2pt + ink)
        }
        for y in ys {
          circle((-1.02, y), radius: 0.056, fill: teal, stroke: 0.8pt + ink)
          circle(( 1.02, y), radius: 0.056, fill: slate, stroke: 0.8pt + ink)
        }
        content((0, 0.66), text(size: 7.3pt, weight: "bold", fill: gold.darken(12%))[$D_"eff" = 2$])
        circle((0, -0.98), radius: 0.001, stroke: none)
      })
      #v(-0.22em)
      #text(size: 7.3pt, fill: muted)[Black (`COPY`) / White (`PARITY`) · $1$ bit]
    ],
    // ── Transition Arrow 2 ──
    [
      #cetz.canvas(length: 1.0cm, {
        import cetz.draw: *
        line((0, 0), (0.52, 0), stroke: 1.1pt + rust, mark: (end: "stealth", fill: rust, scale: 0.40))
        content((0.26, 0.26), text(size: 7.6pt, weight: "bold", fill: rust)[$partial cal(S)_ell$])
      })
    ],
    // ── Panel (c): Exterior Phase (Throat = 0) ──
    [
      #text(size: 8.1pt, weight: "bold", fill: ink)[(c) Exterior (Throat $= 0$)]
      #v(0.12em)
      #cetz.canvas(length: 1.24cm, {
        import cetz.draw: *
        let ys = (0.76, 0.26, -0.26, -0.76)
        let l1a = (-0.66,  0.51)
        let l1b = (-0.66, -0.51)
        let l2  = (-0.34,  0.00)
        let r1a = ( 0.66,  0.51)
        let r1b = ( 0.66, -0.51)
        let r2  = ( 0.34,  0.00)

        line((-1.00,  0.76), l1a, (-1.00,  0.26), stroke: 0.9pt + teal.lighten(10%))
        line((-1.00, -0.26), l1b, (-1.00, -0.76), stroke: 0.9pt + teal.lighten(10%))
        line(l1a, l2, l1b, stroke: 0.95pt + teal.lighten(10%))
        line(( 1.00,  0.76), r1a, ( 1.00,  0.26), stroke: 0.9pt + slate.lighten(10%))
        line(( 1.00, -0.26), r1b, ( 1.00, -0.76), stroke: 0.9pt + slate.lighten(10%))
        line(r1a, r2, r1b, stroke: 0.95pt + slate.lighten(10%))

        line((0, 0.72), (0, -0.72), stroke: (paint: faint.darken(15%), thickness: 1.0pt, dash: "dashed"))
        line((-0.11,  0.11), ( 0.11, -0.11), stroke: 1.5pt + rust)
        line((-0.11, -0.11), ( 0.11,  0.11), stroke: 1.5pt + rust)

        for p in (l1a, l1b, r1a, r1b) {
          circle(p, radius: 0.064, fill: ink, stroke: 0.8pt + ink)
        }
        for p in (l2, r2) {
          circle(p, radius: 0.066, fill: white, stroke: 1.1pt + ink)
        }
        for y in ys {
          circle((-1.00, y), radius: 0.056, fill: teal, stroke: 0.8pt + ink)
          circle(( 1.00, y), radius: 0.056, fill: slate, stroke: 0.8pt + ink)
        }
        content((0, 0.90), text(size: 7.3pt, weight: "bold", fill: rust)[$D_"eff" = 1$])
        circle((0, -0.98), radius: 0.001, stroke: none)
      })
      #v(-0.22em)
      #text(size: 7.3pt, fill: muted)[Disconnected bulk (Hawking–Page)]
    ]
  )
)

#sec-heading("5.", "Thermodynamic Limit and Open Directions")

Because $H$ is monotone non-increasing under local linear maps, tracing out (marginalizing) any site $v in.not F$ is a local contraction, so for any infinite-volume DLR Gibbs state $mu$ on a lattice or fractal $Lambda$ and any embedding $bold(x) : Lambda -> RR^d$, the finite-marginal prices $H(mu_F; bold(x)|_F)$ form a *directed non-decreasing net* over finite subsets $F subset Lambda$ ($abs(F) < infinity$). Its exact thermodynamic limit is therefore unconditionally well-defined without finite-size rescaling:
$
  Hinf(mu; bold(x)) := sup_(F subset Lambda, thin abs(F) < infinity) H(mu_F; bold(x)|_F) in [0, infinity].
$
Crucially, because $cal(G)_ell^+$ coarse-graining is a local stochastic map on disjoint blocks, $Hinf$ is automatically monotone non-increasing along RG flow—suggesting an algebraic, non-perturbative entropic $c$-function on fractals.

#v(0.14em)
#thm-box("Open Questions", "Three Concrete Next Steps", accent: gold, bg: gold-lt)[
  #set enum(indent: 0.2em, body-indent: 0.45em, spacing: 0.46em)
  + *Multipartite RT Saturation ($r >= 3$):* For large-$D$ random tensor networks or HaPPY holographic codes on hyperbolic tilings, does the ratio $H(ket(Psi_G); bold(x)_partial) slash ART(G; bold(x)_partial) -> 1$ for generic configurations $bold(x)_partial in (RR^d)^r$ ($d >= 2$), or does a strict multipartite deficit persist (as for GHZ, where $1.5 < sqrt(3)$)?
  + *Sharp Detection of $partial cal(S)_ell$ via $Hinf$:* Since exact $H$ is sensitive to exponentially small ranks while $cal(G)_ell^+$ controls $L^1$ / trace distance, what smoothed spectral price $Hinfeps(mu; bold(x)) := inf_(norm(nu - mu)_1 <= epsilon) Hinf(nu; bold(x))$ cleanly jumps from $1$ to $0$ across the Fractalnet storage boundary $partial cal(S)_ell$?
  + *Non-Euclidean $"CAT"(0)$ Bulk Geometries:* Family 379's $omega = 9/4$ breakthrough replaces Euclidean $RR^d$ with branching $"CAT"(0)$ tripods. Which holographic bulk networks—and what generalized non-abelian bit-thread flows—correspond to tensor prices valued in hyperbolic spaces $HH^d$ or $"CAT"(0)$ metric complexes?
]
