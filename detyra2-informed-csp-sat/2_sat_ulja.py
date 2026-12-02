"""
Detyra 2 - Pjesa 2: Problemi SAT - ulja e 100 mysafirëve në 10 tavolina me nga 10 karrige

Variablat:   x(g, t) = TRUE  <=>  mysafiri g ulet në tavolinën t      (100 * 10 = 1000 variabla)

Kushtet (të gjitha në CNF):
  K1  Çdo mysafir ulet në të paktën një tavolinë:   x(g,1) v x(g,2) v ... v x(g,10)
  K2  Çdo mysafir ulet në më së shumti një tavolinë: ¬x(g,t1) v ¬x(g,t2)   për çdo t1 < t2
  K3  Çdo tavolinë ka më së shumti 10 mysafirë:      AtMost10{ x(1,t) ... x(100,t) }
      (100 mysafirë / 10 tavolina -> çdo tavolinë del saktësisht me 10)
  K4  Çiftet "armiq" (a, b) s'ulen bashkë:           ¬x(a,t) v ¬x(b,t)            për çdo t
  K5  Çiftet "miq" (a, b) ulen bashkë:               (¬x(a,t) v x(b,t)) ∧ (x(a,t) v ¬x(b,t))  për çdo t
  K6  Gjinia në çdo tavolinë: |M - F| <= 3.
      Meqë M + F = 10  ->  |2M - 10| <= 3  ->  M ∈ {4, 5, 6}
      pra:  AtMost6{ meshkujt në t }  ∧  AtMost6{ femrat në t }

AtMostK kodohet me "sequential counter" (Sinz, 2005): variabla ndihmëse s(i,j) =
"ndër i mysafirët e parë janë zgjedhur të paktën j", me O(n*k) klauzola.
"""
import os, random
from itertools import combinations
from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Glucose4

MYSAFIRE, TAVOLINA, KARRIGE = 100, 10, 10
MAX_GJINI = 6                       # nga |M - F| <= 3 me 10 karrige


# ---------- Të dhënat (instancë shembull) ----------
def krijo_instancen(seed=1, sa_armiq=200, sa_miq=40):
    """Krijon një ulje 'të fshehtë' të vlefshme dhe nxjerr prej saj miqtë (në të njëjtën
    tavolinë) dhe armiqtë (në tavolina të ndryshme) -> instanca garantohet të jetë SAT."""
    random.seed(seed)
    gjinia = ["M"] * 50 + ["F"] * 50
    random.shuffle(gjinia)
    meshkuj = [g for g in range(MYSAFIRE) if gjinia[g] == "M"]
    femra = [g for g in range(MYSAFIRE) if gjinia[g] == "F"]
    tavolina = {g: i // 5 for i, g in enumerate(meshkuj)} | {g: i // 5 for i, g in enumerate(femra)}
    ciftet = list(combinations(range(MYSAFIRE), 2))
    random.shuffle(ciftet)
    miq = [(a, b) for a, b in ciftet if tavolina[a] == tavolina[b]][:sa_miq]
    armiq = [(a, b) for a, b in ciftet if tavolina[a] != tavolina[b]][:sa_armiq]
    return gjinia, armiq, miq


# ---------- Ndërtimi i formulës ----------
def nderto_formulen(gjinia, armiq, miq):
    pool = IDPool()
    x = lambda g, t: pool.id(("x", g, t))
    cnf = CNF()
    G, T = range(MYSAFIRE), range(TAVOLINA)

    for g in G:
        cnf.append([x(g, t) for t in T])                                   # K1
        for t1, t2 in combinations(T, 2):
            cnf.append([-x(g, t1), -x(g, t2)])                             # K2

    def at_most(literalet, k):
        enc = CardEnc.atmost(lits=literalet, bound=k, vpool=pool, encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)

    for t in T:
        at_most([x(g, t) for g in G], KARRIGE)                             # K3
        for gj in ("M", "F"):
            at_most([x(g, t) for g in G if gjinia[g] == gj], MAX_GJINI)    # K6

    for a, b in armiq:
        for t in T:
            cnf.append([-x(a, t), -x(b, t)])                               # K4
    for a, b in miq:
        for t in T:
            cnf.append([-x(a, t), x(b, t)])                                # K5
            cnf.append([x(a, t), -x(b, t)])
    return cnf, x


# ---------- Zgjidhja dhe verifikimi ----------
def zgjidh(gjinia, armiq, miq, ruaj_dimacs=False):
    cnf, x = nderto_formulen(gjinia, armiq, miq)
    print(f"Formula: {cnf.nv} variabla, {len(cnf.clauses)} klauzola")
    if ruaj_dimacs:
        cnf.to_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rezultatet", "ulja.cnf"))                                            # format DIMACS
    with Glucose4(bootstrap_with=cnf.clauses) as s:
        if not s.solve():
            return None
        modeli = set(l for l in s.get_model() if l > 0)
    return {g: t for g in range(MYSAFIRE) for t in range(TAVOLINA) if x(g, t) in modeli}


def verifiko(ulja, gjinia, armiq, miq):
    for t in range(TAVOLINA):
        ne_t = [g for g in ulja if ulja[g] == t]
        m = sum(gjinia[g] == "M" for g in ne_t)
        assert len(ne_t) == KARRIGE and abs(m - (KARRIGE - m)) <= 3
    assert all(ulja[a] != ulja[b] for a, b in armiq)
    assert all(ulja[a] == ulja[b] for a, b in miq)
    print("Verifikimi: të gjitha kushtet plotësohen ✔")


if __name__ == "__main__":
    gjinia, armiq, miq = krijo_instancen()
    ulja = zgjidh(gjinia, armiq, miq, ruaj_dimacs=True)
    if ulja is None:
        print("UNSAT - nuk ka ulje që plotëson të gjitha kushtet.")
    else:
        verifiko(ulja, gjinia, armiq, miq)
        for t in range(TAVOLINA):
            ne_t = [g for g in ulja if ulja[g] == t]
            m = sum(gjinia[g] == "M" for g in ne_t)
            emrat = " ".join(f"{gjinia[g]}{g + 1}" for g in ne_t)
            print(f"Tavolina {t + 1:>2} ({m}M/{KARRIGE - m}F): {emrat}")

    # Shembull UNSAT: A dhe B miq, B dhe C miq, por A dhe C armiq -> kontradiktë
    print("\nTest UNSAT:", "UNSAT ✔" if zgjidh(gjinia, [(0, 2)], [(0, 1), (1, 2)]) is None else "SAT ✘")
