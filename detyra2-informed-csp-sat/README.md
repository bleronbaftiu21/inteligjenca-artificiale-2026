# Detyra 2 – Kërkimi i informuar, SAT, CSP dhe metaheuristika

**Detyra e dytë semestrale – Inteligjenca Artificiale**

Të gjitha pjesët janë në Python 3. Pjesa 2 kërkon `pip install python-sat`, pjesët e tjera s'kanë librari shtesë.

| Pjesa | Skedari | Ekzekutimi |
|---|---|---|
| 1. Blocked N-Queens (A*) | [`1_blocked_queens.py`](1_blocked_queens.py) | `python 1_blocked_queens.py` ose `python 1_blocked_queens.py instanca.lp` |
| 2. SAT – ulja e mysafirëve | [`2_sat_ulja.py`](2_sat_ulja.py) | `python 2_sat_ulja.py` |
| 3. Killer Sudoku (CSP) | [`3_killer_sudoku.py`](3_killer_sudoku.py) | `python 3_killer_sudoku.py` |
| 4. Torso Decompositions (metaheuristika) | [`4_torso.py`](4_torso.py) | `python 4_torso.py [sekonda] [easy medium hard]` |

## 1. Blocked N-Queens me A*
- Gjendja: rreshtat e mbretëreshave të vendosura kolonë pas kolone; g = mbretëresha të vendosura.
- H1 = mbretëresha të mbetura (e pranueshme, por f është gjithmonë N).
- H2 = katrorë të humbur në kolonat e mbetura (jo e pranueshme).
- H3 = (N−k) + Σ 1/katrorë_të_lirë (jo e pranueshme).
- **H4 (e propozuar, e pranueshme)** = N−k, por ∞ kur ndonjë kolonë s'ka katror të lirë ose rreshtat e lirë janë më pak se mbretëreshat e mbetura. ∞ jepet vetëm kur s'ka zgjidhje, pra kurrë s'e mbivlerëson.

## 2. SAT
Variablat x(g,t) = mysafiri g në tavolinën t. Kushtet: K1 të paktën një tavolinë, K2 më së shumti një, K3 AtMost10 për tavolinë,
K4 armiqtë ¬x(a,t) ∨ ¬x(b,t), K5 miqtë x(a,t) ↔ x(b,t), K6 gjinia: |M−F| ≤ 3 me 10 vende ⇒ M ∈ {4,5,6} ⇒ AtMost6 për secilën gjini.
AtMost-k kodohet me sequential counter (Sinz 2005). Formula ruhet edhe në DIMACS (`rezultatet/ulja.cnf`).

## 3. Killer Sudoku (CSP)
Variablat: 81 qeliza, domeni 1–9. Kufizimet: AllDifferent (rreshta, kolona, katrorë 3×3, kafaze) + shuma e kafazës.
Algoritmi: backtracking + MRV + forward checking + filtrimi i domeneve të kafazës sipas kombinimeve të shifrave që japin shumën.

## 4. Torso Decompositions (ESA SpOC-3)
- Me një eliminim llogaritet outdeg për çdo pozicion, prandaj gjerësia për çdo prag t del njëherësh: w(t) = max(outdeg[t:]).
- Objektivi: hypervolume = Σ_t (501 − w(t)), pra minimizojmë Σ_t w(t).
- Metaheuristika: **Iterated Greedy** me pranim **Simulated Annealing**. Nisemi nga min-degree; çdo iterim pret renditjen në një pozicion të rastësishëm, rindërton pjesën e fundit me min-degree të rastësuar dhe e pranon sipas SA.
- Arkivi Pareto ruan për çdo gjerësi t-në më të vogël (çdo vektor mund të ketë permutacion tjetër). Në fund zgjidhen greedy 20 pikat me hypervolume më të madh dhe ruhen në `rezultatet/dorezimi_<graf>.json` në formatin e ESA.
- Të dhënat (`data/*.gr`) janë nga https://github.com/esa/SpOC3.

## Rezultatet në një vështrim

| Problemi | Rezultati |
|---|---|
| **Blocked N-Queens** | Shembulli zyrtar zgjidhet saktë. H4 (e pranueshme) zgjeron 3–4× më pak nyje se H1 (p.sh. N=14: 298 kundrejt 1 061). |
| **SAT** | 15 280 variabla, ~37 500 klauzola; zgjidhet në < 0.5 s dhe verifikohet. Testi kontradiktor jep UNSAT. |
| **Killer Sudoku** | 596 nyje (58 ms) me MRV + filtrim kombinimesh; pa filtrimin e kombinimeve duheshin ~80 000 nyje. |
| **Torso** | easy: gjerësia 21 → 19 (HV 0.9584 → 0.9624); medium: 279 → 267 (HV 0.4960 → 0.5155); hard: pa përmirësim në 150 s. |
