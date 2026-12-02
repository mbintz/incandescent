#!/usr/bin/env python3
"""
manin_lattice_demo.py -- "Can one calculate anything physical by number-theoretic means?" (Manin, 1987)

A numerical companion to the formalised Chowla-Selberg formula inside lean/src:

  GroundTheory/HeightsAndTheta/Heights/ChowlaSelberg/Statements.lean
     logPeriod L        := log(Area(L)/pi) + (1/6) log|g2(L)^3 - 27 g3(L)^2|                 (line 27)
     PhTau.Statement    :  logPeriod(Z + tau Z) = log(4 pi Im(tau) |eta(tau)|^4)             (line 50)
     ClassMean.Statement:  mean over Cl(K) of logPeriod = gamma + log(2 pi/sqrt d) - L'/L(1, chi_-d)   (line 137)
  Formalism/RankGapBounds/MeanBoundSecondForm.lean
     Data.logOm         := gam + log(pi / v) - LpL        (the period in the main term of the slope engine; line 88)

Physical reading checked here.  For a unit-area plane lattice L put
     g(L) := lim_{x->0} [ G(x) + log|x| ],     -Laplace G = 2 pi (sum_{l in L} delta_l - 1)
(the regularised self-energy of a lattice of 2D Coulomb charges in a neutralising background = the London /
Tkachenko interaction constant of a vortex lattice).  Then   g(L) = -(1/2) [ logPeriod(L) + log pi ].

Sections
  1. the dictionary: class means of logPeriod  vs  gamma + log(2 pi/sqrt d) - L'/L(1,chi)
  2. the physical side by direct Ewald summation (no modular forms): log gas, and the 2D Wigner crystal (1/r)
  3. the same energies computed from primes, with the proof's own smoothing (ASK / AskMainBalance)
  4. the same energies computed from zeros of L(s, chi_-3), L(s, chi_-4)
  5. the reverse direction in miniature: Rayleigh's lattice sums, Hurwitz numbers and primes = 3 mod 4
  6. figure  ->  manin_lattice_demo.png

Run:  research-python manin_lattice_demo.py [XMAX=1e9] [T=300]        (about 5 minutes)
"""
import sys, math, time
from fractions import Fraction
from math import gcd
import numpy as np
from mpmath import (mp, mpf, mpc, pi, euler, log, sqrt, exp, loggamma, gamma, zeta, dirichlet, erfc, e1,
                    findroot, zetazero, im, re)

XMAX = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10**9
TZ = float(sys.argv[2]) if len(sys.argv) > 2 else 300.0
mp.dps = 34


# ----------------------------------------------------------------------------------------------------------
# arithmetic helpers
# ----------------------------------------------------------------------------------------------------------
def kron(D, n):
    """Kronecker symbol (D/n), D a fundamental discriminant, n >= 0."""
    if n == 0:
        return 1 if abs(D) == 1 else 0
    res, v = 1, 0
    while n % 2 == 0:
        n //= 2; v += 1
    if v:
        if D % 2 == 0:
            return 0
        res *= (1 if D % 8 in (1, 7) else -1) ** v
    a, m, j = D % n, n, 1
    while a:
        while a % 2 == 0:
            a //= 2
            if m % 8 in (3, 5): j = -j
        a, m = m, a
        if a % 4 == 3 and m % 4 == 3: j = -j
        a %= m
    return res * (j if m == 1 else 0)


def chi_table(D):
    return [kron(D, n) for n in range(abs(D))]


def LpL1(D):
    """L'(1,chi_D)/L(1,chi_D), D < 0 fundamental, by Lerch's formula (log Gamma at rational points)."""
    q, chi = abs(D), chi_table(D)
    L0 = -mpf(sum(a*chi[a] for a in range(q)))/q                      # L(0,chi) = 2h/w
    S = sum(chi[a]*loggamma(mpf(a)/q) for a in range(1, q) if chi[a])
    return euler + log(2*pi) - S/L0


def LpL0(D):
    """L'(0,chi)/L(0,chi) via the functional equation."""
    return -log(mpf(abs(D))/(2*pi)) + euler - LpL1(D)


def eta_abs(tau):
    q, prod, n = exp(2j*pi*tau), mpf(1), 1
    while True:
        t = q**n
        if abs(t) < mpf(10)**(-mp.dps - 5): break
        prod *= (1 - t); n += 1
    return abs(exp(2j*pi*tau/24)*prod)


def logPeriod(tau):
    """Lean PhTau.Statement."""
    return log(4*pi*tau.imag*eta_abs(tau)**4)


def reduced_forms(D):
    forms, a = [], 1
    while 3*a*a <= -D:
        for b in range(-a + 1, a + 1):
            if (b*b - D) % (4*a) == 0:
                c = (b*b - D)//(4*a)
                if c >= a and not (a == c and b < 0) and gcd(gcd(a, abs(b)), c) == 1:
                    forms.append((a, b, c))
        a += 1
    return forms


# ----------------------------------------------------------------------------------------------------------
# the physical side: Ewald sums over the lattice itself
# ----------------------------------------------------------------------------------------------------------
def lattice_norms(tau, R=6.0):
    """|v|^2 for the nonzero vectors v of the unit-area lattice (Z + tau Z)/sqrt(Im tau), |v| <= R."""
    x, y = tau.real, tau.imag
    out, nmax = [], int(R/math.sqrt(float(y))) + 2
    for n in range(-nmax, nmax + 1):
        mspan = int(R*math.sqrt(float(y)) + abs(n*float(x))) + 2
        for m in range(-mspan, mspan + 1):
            if m == 0 and n == 0: continue
            r2 = ((m + n*x)**2 + (n*y)**2)/y
            if r2 <= R*R: out.append(r2)
    return out


def ewald_log(tau):
    """g(L) for the 2D Coulomb (log) interaction, Ewald split at alpha = pi (the dual lattice is a rotated copy)."""
    pts = lattice_norms(tau)
    return (sum(exp(-pi*r2)/(2*pi*r2) for r2 in pts) + sum(e1(pi*r2) for r2 in pts)/2
            - mpf(1)/2 - (euler + log(pi))/2)


def ewald_coulomb(tau):
    """Z_L(1/2) = sum' 1/|v| with neutralising background; Wigner-crystal energy per electron = e^2 sqrt(n) Z/2."""
    return 2*sum(erfc(sqrt(pi*r2))/sqrt(r2) for r2 in lattice_norms(tau)) - 4


OMEGA, I = mpc(-0.5, sqrt(3)/2), mpc(0, 1)

print("=" * 110)
print("1. THE DICTIONARY   mean_{Cl(-d)} logPeriod   vs   gamma + log(2 pi/sqrt d) - L'/L(1,chi_-d)     [Lean: ClassMean]")
print("=" * 110)
for d in (3, 4, 7, 8, 11, 15, 19, 23, 47, 71, 163, 311, 1019, 10007):
    forms = reduced_forms(-d)
    mean = sum(logPeriod(mpc(mpf(-b)/(2*a), sqrt(mpf(d))/(2*a))) for a, b, c in forms)/len(forms)
    rhs = euler + log(2*pi/sqrt(mpf(d))) - LpL1(-d)
    print(f"  d={d:6d}  h={len(forms):3d}  class mean = {mp.nstr(mean, 22):>25s}   formula = {mp.nstr(rhs, 22):>25s}"
          f"   diff = {mp.nstr(mean - rhs, 2)}")

print()
print("=" * 110)
print("2. THE PHYSICAL SIDE BY EWALD SUMMATION")
print("=" * 110)
g = {}
for name, tau, d in (("triangular", OMEGA, 3), ("square", I, 4)):
    g_ew = ewald_log(tau)
    g_nt = -(euler + log(2*pi**2/sqrt(mpf(d))) - LpL1(-d))/2
    g[d] = g_nt
    print(f"  log gas / vortex lattice, {name:10s}: Ewald g = {mp.nstr(g_ew, 24)}")
    print(f"      -1/2[gamma + log(2 pi^2/sqrt {d}) - L'/L(1,chi_-{d})]   = {mp.nstr(g_nt, 24)}"
          f"   (= Faltings height {mp.nstr(g_nt + log(pi)/2, 12)} - (1/2) log pi)")
print(f"  square - triangular = {mp.nstr(g[4] - g[3], 20)}")
half = mpf(1)/2
Lh = {d: dirichlet(half, chi_table(-d)) for d in (3, 4)}
Zt_nt = (sqrt(mpf(3))/2)**half*6*zeta(half)*Lh[3]
Zs_nt = 4*zeta(half)*Lh[4]
print(f"  Wigner crystal (1/r), triangular: Ewald Z = {mp.nstr(ewald_coulomb(OMEGA), 20)};"
      f"  6 (sqrt3/2)^(1/2) zeta(1/2) L(1/2,chi_-3) = {mp.nstr(Zt_nt, 20)}")
print(f"  Wigner crystal (1/r), square    : Ewald Z = {mp.nstr(ewald_coulomb(I), 20)};"
      f"  4 zeta(1/2) L(1/2,chi_-4)               = {mp.nstr(Zs_nt, 20)}")
print(f"      energy per electron: triangular {mp.nstr(Zt_nt/2/sqrt(pi), 10)} e^2/a,  square {mp.nstr(Zs_nt/2/sqrt(pi), 10)} e^2/a"
      f"   (pi a^2 n = 1)")
mu = -Zt_nt/16
print(f"      shear modulus  mu = -(energy density)/8 = {mp.nstr(mu, 9)} e^2 n^(3/2);"
      f"   T=0 KTHNY estimate Gamma_m = 2^(9/2) pi^(3/2)/(3^(3/4)|zeta_K(1/2)|) = "
      f"{mp.nstr(2**mpf(4.5)*pi**mpf(1.5)/(3**mpf(0.75)*abs(zeta(half)*Lh[3])), 7)}")
hs = mpf(10)**(-4)
for name, f, pred in (("1/r", lambda t: ewald_coulomb(t)/2, mu), ("log", lambda t: ewald_log(t)/2, mpf(1)/8)):
    y = OMEGA.imag
    d2 = (f(mpc(OMEGA.real + hs*y, y)) - 2*f(OMEGA) + f(mpc(OMEGA.real - hs*y, y)))/hs**2
    print(f"      finite-difference shear stiffness d^2u/dgamma^2 ({name}): {mp.nstr(d2, 9)}   predicted {mp.nstr(pred, 9)}")

# ----------------------------------------------------------------------------------------------------------
print()
print("=" * 110)
print(f"3. THE SAME ENERGIES FROM PRIMES <= {XMAX:.0e}    g_hat(x) = 1/2 [ASK(x)/x - log x + 1 - log(2 pi^2/sqrt d)]")
print("      ASK(x) = sum_{n<=x} Lambda(n) (1 - chi(n)) (x/n - 1)      [Lean: ASK with w = 1; AskMainBalance]")
print("=" * 110)
t0 = time.time()
root = math.isqrt(XMAX) + 1
sv = np.ones(root + 1, dtype=bool); sv[:2] = False
for i in range(2, math.isqrt(root) + 1):
    if sv[i]: sv[i*i::i] = False
small = np.nonzero(sv)[0].astype(np.int64)
ys = np.unique(np.round(np.exp(np.linspace(math.log(20), math.log(XMAX), 1500))).astype(np.int64))
pp_n, pp_l = [], []
for p in small:
    q = int(p)*int(p)
    while q <= XMAX:
        pp_n.append(q); pp_l.append(math.log(p)); q *= int(p)
pp_n, pp_l = np.array(pp_n, dtype=np.int64), np.array(pp_l)
acc = np.zeros(6, dtype=np.longdouble)
SA = np.zeros((len(ys), 3), dtype=np.longdouble); SB = np.zeros((len(ys), 3), dtype=np.longdouble)
lo, ci, SEG = 2, 0, 2*10**7
while lo <= XMAX:
    hi = min(lo + SEG - 1, XMAX)
    seg = np.ones(hi - lo + 1, dtype=bool)
    for p in small:
        if p*p > hi: break
        seg[max(p*p, ((lo + p - 1)//p)*p) - lo::p] = False
    pr = np.nonzero(seg)[0].astype(np.int64) + lo
    msk = (pp_n >= lo) & (pp_n <= hi)
    n_all = np.concatenate([pr, pp_n[msk]]); l_all = np.concatenate([np.log(pr.astype(np.float64)), pp_l[msk]])
    o = np.argsort(n_all, kind='stable'); n_all = n_all[o]; l_all = l_all[o].astype(np.longdouble)
    r3, r4 = n_all % 3, n_all % 4
    c3 = np.where(r3 == 1, 1, np.where(r3 == 2, -1, 0)).astype(np.longdouble)
    c4 = np.where(r4 == 1, 1, np.where(r4 == 3, -1, 0)).astype(np.longdouble)
    nf = n_all.astype(np.longdouble)
    cums = [np.cumsum(c) + acc[i] for i, c in enumerate((l_all/nf, l_all*c3/nf, l_all*c4/nf, l_all, l_all*c3, l_all*c4))]
    while ci < len(ys) and ys[ci] <= hi:
        k = np.searchsorted(n_all, ys[ci], side='right') - 1
        for j in range(3):
            SA[ci, j] = cums[j][k] if k >= 0 else acc[j]
            SB[ci, j] = cums[3 + j][k] if k >= 0 else acc[3 + j]
        ci += 1
    if len(n_all):
        for i in range(6): acc[i] = cums[i][-1]
    lo = hi + 1
print(f"  sieve done in {time.time() - t0:.0f} s;  psi(X)/X = {float(acc[3]/XMAX):.8f}")
yl = ys.astype(np.longdouble); yf = ys.astype(np.float64)
C = {0: float(2 + euler - log(4*pi))}                       # sum over zeros of 1/(rho(1-rho)), by Hadamard
K0 = {}
err, env = {}, {}
for j, d in ((1, 3), (2, 4)):
    C[d] = float(2*LpL1(-d) + log(mpf(d)/pi) - euler)
    K0[d] = float(log(2*pi) - LpL0(-d))                     # constant term of the explicit formula
    ask = (yl*(SA[:, 0] - SA[:, j]) - (SB[:, 0] - SB[:, j]))/yl
    ghat = 0.5*(ask - np.log(yl) + 1 - math.log(2*math.pi**2/math.sqrt(d)))
    err[d] = (ghat - np.longdouble(float(g[d]))).astype(np.float64)
    env[d] = 0.5*(C[0] + C[d])/np.sqrt(yf) + 0.5*abs(K0[d])/yf
    print(f"  d={d}:  exact g = {float(g[d]):.10f};   sum_rho 1/(rho(1-rho)) = {C[d]:.10f}  (zeta: {C[0]:.10f})")
    for X in (1e3, 1e5, 1e7, 1e9):
        if X > XMAX: continue
        k = np.searchsorted(ys, X, side='right') - 1
        print(f"      primes <= {yf[k]:8.2e}:  g_hat = {float(ghat[k]):.9f}   error = {err[d][k]:+.2e}"
              f"   bound if all zeros are on the line: {env[d][k]:.2e}")
    big = yf >= 100
    print(f"      max |error| / bound over all {int(big.sum())} checkpoints x >= 100: {float(np.max(np.abs(err[d][big])/env[d][big])):.3f}")
dgap = 0.5*((yl*(SA[:, 1] - SA[:, 2]) - (SB[:, 1] - SB[:, 2]))/yl + math.log(2/math.sqrt(3)))
print(f"  square - triangular from primes alone: {float(dgap[-1]):.9f}    exact: {float(g[4] - g[3]):.9f}")

# ----------------------------------------------------------------------------------------------------------
print()
print("=" * 110)
print(f"4. THE SAME ENERGIES FROM ZEROS (0 < Im rho < {TZ:g})     g = -1/4 [gamma + log(4 pi^3)] + 1/4 sum_rho 1/(rho(1-rho))")
print("=" * 110)
mp.dps = 18
zeros = {}
for q in (3, 4):
    a1, a2 = (mpf(1)/3, mpf(2)/3) if q == 3 else (mpf(1)/4, mpf(3)/4)
    lq = log(mpf(q)/pi)
    theta = lambda t: t/2*lq + im(loggamma(mpc(0.75, t/2)))
    Zf = lambda t: re(exp(1j*theta(t))*mpf(q)**(-mpc(0.5, t))*(zeta(mpc(0.5, t), a1) - zeta(mpc(0.5, t), a2)))
    zs, t, zprev, h = [], 0.2, Zf(mpf(0.2)), 0.04
    while t < TZ:
        z2 = Zf(mpf(t + h))
        if (zprev > 0) != (z2 > 0):
            zs.append(float(findroot(Zf, (mpf(t), mpf(t + h)), solver='anderson', tol=1e-13)))
        t, zprev = t + h, z2
    zeros[q] = np.array(zs)
    part = 2*np.sum(1/(0.25 + zeros[q]**2)); tail = (math.log(q*TZ/(2*math.pi)) + 1)/(math.pi*TZ)
    print(f"  L(s,chi_-{q}): {len(zs)} sign changes on Re s = 1/2 (main term of the zero count, theta(T)/pi: "
          f"{float(theta(mpf(TZ))/pi):.1f});  first: {', '.join(f'{z:.4f}' for z in zs[:4])}")
    print(f"      2 sum 1/(1/4+gamma^2) = {part:.7f}  + smooth tail {tail:.7f} = {part + tail:.7f}     exact C = {C[q]:.7f}")
mp.dps = 34
C3n = 2*np.sum(1/(0.25 + zeros[3]**2)) + (math.log(3*TZ/(2*math.pi)) + 1)/(math.pi*TZ)
C4n = 2*np.sum(1/(0.25 + zeros[4]**2)) + (math.log(4*TZ/(2*math.pi)) + 1)/(math.pi*TZ)
print(f"  E_square - E_triangular = 1/4 [C(chi_-4) - C(chi_-3)]:  from zeros {0.25*(C4n - C3n):.7f}   exact {float(g[4] - g[3]):.7f}")
zz = []
n = 1
while True:
    gmm = float(zetazero(n).imag)
    if gmm > TZ: break
    zz.append(gmm); n += 1
zz = np.array(zz)

# ----------------------------------------------------------------------------------------------------------
print()
print("=" * 110)
print("5. THE REVERSE DIRECTION IN MINIATURE: RAYLEIGH'S SUMS  S_a = sum'_{l in Z[i]} l^-a = (2w)^a H_a / a!")
print("=" * 110)
AMAX = 1200
N = AMAX//2
c = [Fraction(0)]*(N + 1)
c[2] = Fraction(4, 20)                                     # y^2 = 4x^3 - 4x  (period lattice = w Z[i])
for n_ in range(4, N + 1):
    c[n_] = Fraction(3, (2*n_ + 1)*(n_ - 3))*sum(c[m]*c[n_ - m] for m in range(2, n_ - 1))
H = {a: c[a//2]/(a - 1)*math.factorial(a)/Fraction(2)**a for a in range(4, AMAX + 1, 4)}
varpi = gamma(mpf(1)/4)**2/(2*sqrt(2*pi))
print(f"  lemniscate constant w = {mp.nstr(varpi, 20)};  S_4 = w^4/15 = {mp.nstr(varpi**4/15, 12)};"
      f"  Rayleigh's coefficient 3 S_4^2/pi^4 = {mp.nstr(3*(varpi**4/15)**2/pi**4, 9)}")
print("  H_4 .. H_24 =", ", ".join(str(H[a]) for a in (4, 8, 12, 16, 20, 24)))


def sieve_list(n):
    s = np.ones(n + 1, dtype=bool); s[:2] = False
    for i in range(2, math.isqrt(n) + 1):
        if s[i]: s[i*i::i] = False
    return [int(p) for p in np.nonzero(s)[0]]


inert = [p for p in sieve_list(3*AMAX) if p % 4 == 3]
pure = []
for a in range(4, AMAX + 1, 4):
    m = abs(H[a].numerator)
    for p in inert:
        while m % p == 0: m //= p
    if m & (m - 1) == 0: pure.append(a)
print(f"  numerator of H_a is a product of primes = 3 mod 4 only, for a in {pure}")
val = {}
m = abs(H[AMAX].numerator)
for p in inert:
    v = 0
    while m % p == 0: m //= p; v += 1
    val[p] = v
print(f"  H_{AMAX}:  p : v_p(H_a) | a p/(p^2-1) = a/p + a/p^3 + ...")
print("     " + "   ".join(f"{p}: {val[p]} | {AMAX*p/(p*p - 1):.1f}" for p in inert[:12]))

# ----------------------------------------------------------------------------------------------------------
# 6. figure
# ----------------------------------------------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
BLUE, ORANGE = "#2a78d6", "#eb6834"            # categorical slots 1, 2 (validated pair)
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": MUTED,
                     "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
                     "grid.color": GRID, "grid.linewidth": 0.6, "figure.facecolor": SURF, "axes.facecolor": SURF,
                     "savefig.facecolor": SURF, "legend.frameon": False})
fig, axs = plt.subplots(2, 2, figsize=(12.4, 9.4))
fig.subplots_adjust(left=0.07, right=0.975, top=0.845, bottom=0.07, hspace=0.62, wspace=0.22)
fig.text(0.07, 0.962, "The energy of a vortex lattice, computed from primes and from zeros", fontsize=15, color=INK,
         weight="bold", ha="left")
fig.text(0.07, 0.935, "g(L) = regularised 2D Coulomb self-energy of a lattice = −½[logPeriod(L) + log π];  triangular −1.321117,  "
         "square −1.310533  (Ewald sums, to 30 digits)", fontsize=9.5, color=INK2, ha="left")


def head(ax, title, sub):
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, weight="bold", pad=36)
    ax.text(0, 1.035, sub, transform=ax.transAxes, fontsize=8.6, color=INK2, ha="left", va="bottom")
    ax.grid(True, axis="y"); ax.set_axisbelow(True)


# (a) error of the prime computation
ax = axs[0, 0]
head(ax, "a.  From primes: the error falls like 1/√x",
     "|g computed from primes ≤ x  −  exact|, using the proof's smoothing.\n"
     "Thin lines: the bound that holds if every zero has real part ½.")
for d, col, lab in ((3, BLUE, "triangular (χ₋₃)"), (4, ORANGE, "square (χ₋₄)")):
    ax.plot(yf, np.abs(err[d]), color=col, lw=1.1, label=lab, solid_joinstyle="round")
    ax.plot(yf, env[d], color=col, lw=0.9, alpha=0.55)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(20, XMAX*1.3); ax.set_ylim(1e-9, 0.2)
ax.set_xlabel("x  (largest prime used)")
ax.legend(loc="lower left", fontsize=8.6, handlelength=1.6)
ax.annotate("zero-sum bound  ½(C_ζ + C_χ)/√x", xy=(3e6, 0.5*(C[0] + C[4])/math.sqrt(3e6)), xytext=(2e4, 1.2e-2),
            fontsize=8.4, color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.7))

# (b) the error is the zeros
ax = axs[0, 1]
head(ax, "b.  What is left over is the zeros",
     "2√x × error, triangular lattice: from primes (blue) and rebuilt from the\n"
     "zeros of ζ and L(s, χ₋₃) below height 300 (black).")
sel = yf >= 1e3
lx = np.log(yf[sel])
rec = (2*np.sum(np.cos(np.outer(lx, zz))/(0.25 + zz**2), axis=1)
       - 2*np.sum(np.cos(np.outer(lx, zeros[3]))/(0.25 + zeros[3]**2), axis=1) + K0[3]/np.sqrt(yf[sel]))
ax.plot(yf[sel], 2*np.sqrt(yf[sel])*err[3][sel], color=BLUE, lw=3.4, alpha=0.75, label="from primes", solid_joinstyle="round")
ax.plot(yf[sel], rec, color=INK, lw=0.8, label="from zeros")
ax.set_xscale("log"); ax.set_xlim(1e3, XMAX)
bnd = C[0] + C[3]
ax.axhline(bnd, color=AXIS, lw=0.8); ax.axhline(-bnd, color=AXIS, lw=0.8)
ax.text(XMAX*0.9, bnd*0.985, f"± (C_ζ + C_χ) = ±{bnd:.4f}", fontsize=8.2, color=INK2, ha="right", va="top")
ax.set_ylim(-bnd*1.12, bnd*1.12); ax.set_xlabel("x")
ax.legend(loc="upper left", fontsize=8.6, ncol=2, handlelength=1.6, bbox_to_anchor=(0.0, 0.93))

# (c) energies assembled from zeros
ax = axs[1, 0]
head(ax, "c.  From zeros: each zero lifts the energy by ½/(¼+γ²)",
     "−¼[γ + log 4π³] + ¼ Σ over zeros below height T. The gap between the curves is the\n"
     "square − triangular energy; the shortfall to the Ewald lines is the zeros above 300.")
c0 = -0.25*float(euler + log(4*pi**3))
Tg = np.linspace(0, TZ, 1200)
for q, col, lab in ((3, BLUE, "zeros of L(s, χ₋₃) → triangular"), (4, ORANGE, "zeros of L(s, χ₋₄) → square")):
    cum = np.array([0.5*np.sum(1/(0.25 + zeros[q][zeros[q] <= T]**2)) for T in Tg])
    ax.plot(Tg, c0 + cum, color=col, lw=2.0, label=lab, drawstyle="steps-post")
    ax.axhline(float(g[q]), color=col, lw=0.8, alpha=0.55)
ax.text(TZ*0.995, float(g[4]) + 0.0006, f"Ewald, square  −{abs(float(g[4])):.6f}", fontsize=8.2, color=INK2, ha="right", va="bottom")
ax.text(TZ*0.995, float(g[3]) + 0.0006, f"Ewald, triangular  −{abs(float(g[3])):.6f}", fontsize=8.2, color=INK2, ha="right", va="bottom")
ax.text(40, c0 + 0.0007, f"with no zeros at all: −{abs(c0):.6f}", fontsize=8.2, color=INK2, ha="left", va="bottom")
ax.set_xlim(0, TZ); ax.set_ylim(c0 - 0.002, float(g[4]) + 0.005); ax.set_xlabel("T  (height of zeros included)")
ax.legend(loc="center right", fontsize=8.6, handlelength=1.6, bbox_to_anchor=(1.0, 0.36))

# (d) Hurwitz numbers
ax = axs[1, 1]
ps = np.array([p for p in inert if p <= AMAX]); vs = np.array([val[p] for p in ps]); vs_all = vs
head(ax, "d.  The reverse direction: primes inside Rayleigh's sum S₁₂₀₀",
     "Exponent of each prime p ≡ 3 mod 4 in the Hurwitz number H₁₂₀₀ (dots),\n"
     f"against 1200·(1/p + 1/p³ + …) (line). {int((vs_all > 0).sum())} of the {len(vs_all)} such primes below 1200 divide it.")
pp = np.exp(np.linspace(math.log(2.6), math.log(AMAX*1.05), 300))
ax.plot(pp, AMAX*pp/(pp*pp - 1), color=AXIS, lw=1.2)
nz = vs > 0
ax.scatter(ps[nz], vs[nz], s=22, color=BLUE, edgecolor=SURF, linewidth=0.8, zorder=3)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(2.6, AMAX*1.05); ax.set_ylim(0.7, 700)
ax.set_xlabel("prime p ≡ 3 mod 4"); ax.set_ylabel("exponent")
ax.annotate(f"3^{val[3]}", xy=(3, val[3]), xytext=(4.2, val[3]*0.95), fontsize=8.4, color=INK2, va="center")
ax.annotate(f"7^{val[7]}", xy=(7, val[7]), xytext=(9.6, val[7]*0.97), fontsize=8.4, color=INK2, va="center")
out = __file__.rsplit(".", 1)[0] + ".png"
fig.savefig(out, dpi=170)
print("\nfigure written to", out)
