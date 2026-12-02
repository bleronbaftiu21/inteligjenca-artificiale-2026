"""
Detyra 2 - Pjesa 3: Killer Sudoku me Constraint Programming (CSP)

Formulimi si CSP:
  - Variablat: 81 qelizat (r, c), r, c ∈ 0..8
  - Domenet:   {1, ..., 9}
  - Kufizimet:
      1. AllDifferent në çdo rresht, kolonë dhe katror 3x3   (Sudoku klasik)
      2. AllDifferent brenda çdo kafaze ("cage")             (Killer)
      3. Shuma e qelizave të kafazës = shuma e dhënë         (Killer)

Algoritmi: Backtracking + MRV (zgjidh qelizën me domenin më të vogël)
           + Forward Checking (heq vlerën nga domenet e fqinjëve)
           + kontroll i shumës së kafazës (a mund të arrihet ende shuma?)
"""
import random, time
from itertools import combinations

QELIZAT = [(r, c) for r in range(9) for c in range(9)]
NJESITE = ([[(r, c) for c in range(9)] for r in range(9)] +                       # rreshtat
           [[(r, c) for r in range(9)] for c in range(9)] +                       # kolonat
           [[(br + i, bc + j) for i in range(3) for j in range(3)]                # katrorët 3x3
            for br in (0, 3, 6) for bc in (0, 3, 6)])


class KillerSudoku:
    def __init__(self, kafazet):
        """kafazet: lista [(shuma, [(r,c), ...]), ...] që mbulon të 81 qelizat."""
        self.kafazet = kafazet
        self.kafaza_e = {q: i for i, (_, qq) in enumerate(kafazet) for q in qq}
        # fqinjët: qelizat që s'mund të kenë të njëjtën vlerë (rresht, kolonë, katror, kafaz)
        self.fqinjet = {q: set() for q in QELIZAT}
        for njesia in NJESITE + [qq for _, qq in kafazet]:
            for q in njesia:
                self.fqinjet[q] |= set(njesia) - {q}
        self.nyje = 0

    # --- kufizimi i shumës: filtron domenet e kafazës sipas kombinimeve të mundshme ---
    def shuma_e_mundshme(self, i, vlerat, domenet):
        """Gjen të gjitha kombinimet e shifrave të ndryshme që plotësojnë shumën e mbetur
        dhe lë në domenin e çdo qelize vetëm shifrat që shfaqen në ndonjë kombinim.
        Kthen False nëse s'ka asnjë kombinim (kafaza s'mund të plotësohet)."""
        shuma, qelizat = self.kafazet[i]
        mbetur = [q for q in qelizat if q not in vlerat]
        mbetet = shuma - sum(vlerat[q] for q in qelizat if q in vlerat)
        if not mbetur:
            return mbetet == 0
        perdorura = {vlerat[q] for q in qelizat if q in vlerat}
        lejuara = set().union(*(domenet[q] for q in mbetur)) - perdorura
        kombinimet = [set(k) for k in combinations(sorted(lejuara), len(mbetur)) if sum(k) == mbetet]
        if not kombinimet:
            return False
        te_mundshme = set().union(*kombinimet)
        for q in mbetur:
            domenet[q] &= te_mundshme
            if not domenet[q]:
                return False
        return True

    # --- Forward checking ---
    def cakto(self, q, v, vlerat, domenet):
        """Cakton q=v dhe kthen domenet e reja, ose None nëse ndonjë domen mbetet bosh."""
        vlerat[q] = v
        domenet = {k: set(d) for k, d in domenet.items()}
        domenet[q] = {v}
        for f in self.fqinjet[q]:
            if f not in vlerat:
                domenet[f].discard(v)
                if not domenet[f]:
                    return None
        # kontrollojmë kafazën e q-së dhe kafazet e fqinjëve që humbën vlera
        for i in {self.kafaza_e[q]} | {self.kafaza_e[f] for f in self.fqinjet[q]}:
            if not self.shuma_e_mundshme(i, vlerat, domenet):
                return None
        return domenet

    def zgjidh(self, vlerat=None, domenet=None, mrv=True, rastesisht=False):
        if vlerat is None:
            self.nyje = 0
            vlerat, domenet = {}, {q: set(range(1, 10)) for q in QELIZAT}
            for i in range(len(self.kafazet)):          # filtrimi fillestar sipas shumave
                self.shuma_e_mundshme(i, vlerat, domenet)
        if len(vlerat) == 81:
            return dict(vlerat)
        self.nyje += 1
        te_lira = [q for q in QELIZAT if q not in vlerat]
        q = min(te_lira, key=lambda x: len(domenet[x])) if mrv else te_lira[0]   # MRV
        rendi = list(domenet[q])
        if rastesisht:
            random.shuffle(rendi)
        for v in sorted(rendi) if not rastesisht else rendi:
            if any(vlerat.get(f) == v for f in self.fqinjet[q]):
                continue
            domenet_e_reja = self.cakto(q, v, vlerat, domenet)
            if domenet_e_reja is not None:
                rez = self.zgjidh(vlerat, domenet_e_reja, mrv, rastesisht)
                if rez:
                    return rez
            del vlerat[q]                     # backtrack
        return None


# ---------- Krijimi i një enigme (si ato në sudoku.com/killer) ----------
def krijo_enigmen(seed):
    random.seed(seed)
    # 1) një Sudoku i plotë i rastësishëm (CSP-ja vetë pa kafaze)
    zgjidhja = KillerSudoku([(0, [q]) for q in QELIZAT])
    zgjidhja.shuma_e_mundshme = lambda *a: True
    plote = zgjidhja.zgjidh(rastesisht=True)
    # 2) e ndajmë tabelën në kafaze të lidhura me 1-4 qeliza
    pa_kafaz, kafazet = set(QELIZAT), []
    while pa_kafaz:
        q = min(pa_kafaz)
        kafaz = [q]; pa_kafaz.remove(q)
        madhesia = random.choice([2, 2, 3, 3, 4])
        while len(kafaz) < madhesia:
            kandidatet = [(r + dr, c + dc) for r, c in kafaz for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0))
                          if (r + dr, c + dc) in pa_kafaz and plote[(r + dr, c + dc)] not in [plote[k] for k in kafaz]]
            if not kandidatet:
                break
            n = random.choice(kandidatet); kafaz.append(n); pa_kafaz.remove(n)
        kafazet.append((sum(plote[k] for k in kafaz), kafaz))
    return kafazet


def shfaq(zgjidhja, kafazet):
    for r in range(9):
        if r % 3 == 0: print("+-------+-------+-------+")
        print("| " + " | ".join(" ".join(str(zgjidhja[(r, c)]) for c in range(b, b + 3)) for b in (0, 3, 6)) + " |")
    print("+-------+-------+-------+")


def verifiko(zgj, kafazet):
    assert all(sorted(zgj[q] for q in n) == list(range(1, 10)) for n in NJESITE)
    assert all(sum(zgj[q] for q in qq) == s and len({zgj[q] for q in qq}) == len(qq) for s, qq in kafazet)
    print("Verifikimi: rreshtat, kolonat, katrorët dhe kafazet janë në rregull ✔")


if __name__ == "__main__":
    kafazet = krijo_enigmen(seed=7)
    print(f"Enigma: {len(kafazet)} kafaze, p.sh.:",
          ", ".join(f"{s} -> {[(r + 1, c + 1) for r, c in qq]}" for s, qq in kafazet[:3]), "...\n")

    ks = KillerSudoku(kafazet)
    for emri, mrv in (("Backtracking + FC + MRV", True), ("Backtracking + FC (pa MRV)", False)):
        t = time.perf_counter()
        zgj = ks.zgjidh(mrv=mrv)
        print(f"{emri:<28}: {ks.nyje:>7} nyje, {(time.perf_counter() - t) * 1000:.0f} ms")
    print()
    shfaq(zgj, kafazet)
    verifiko(zgj, kafazet)
