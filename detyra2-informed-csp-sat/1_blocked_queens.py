"""
Detyra 2 - Pjesa 1: Blocked N-Queens me A*

Formulimi:
  - Gjendja: tuple me rreshtat e mbretëreshave të vendosura, kolonë pas kolone.
             p.sh. (2, 4) = mbretëresha në (rreshti 2, kolona 1) dhe (rreshti 4, kolona 2)
  - Veprimi: vendos mbretëreshën në kolonën e radhës, në një katror që s'është
             i bllokuar dhe s'sulmohet nga asnjë mbretëreshë tjetër.
  - Kostoja: çdo mbretëreshë kushton 1  ->  g(n) = sa mbretëresha janë vendosur
  - Qëllimi: janë vendosur N mbretëresha.
"""
import heapq, itertools, random, re, sys, time

INF = float("inf")


# ---------- Leximi i inputit (formati i ASP competition) ----------
def lexo_instancen(teksti):
    n = len(re.findall(r"num\(\d+\)", teksti))
    bllok = {(int(i), int(j)) for i, j in re.findall(r"block\((\d+),\s*(\d+)\)", teksti)}
    return n, bllok


def instance_rastesishme(n, sa_bllok, seed):
    random.seed(seed)
    qelizat = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
    return n, set(random.sample(qelizat, sa_bllok))


# ---------- Ndihmëse ----------
def sulmohet(r, c, gjendja):
    """A sulmohet katrori (r, c) nga ndonjë mbretëreshë e vendosur?"""
    for kol, rr in enumerate(gjendja, start=1):
        if rr == r or abs(rr - r) == abs(kol - c):
            return True
    return False


def katroret_e_lira(n, bllok, gjendja):
    """Për çdo kolonë që ka mbetur: lista e rreshtave ku ende mund të vendoset mbretëresha."""
    k = len(gjendja)
    return {c: [r for r in range(1, n + 1)
                if (r, c) not in bllok and not sulmohet(r, c, gjendja)]
            for c in range(k + 1, n + 1)}


# ---------- Heuristikat ----------
def h1_mbetura(n, bllok, gjendja):
    """H1: sa mbretëresha kanë mbetur. E pranueshme: na duhen saktësisht kaq hapa."""
    return n - len(gjendja)


def h2_katroret_humbura(n, bllok, gjendja):
    """H2: sa katrorë në kolonat e mbetura janë humbur (të bllokuar ose të sulmuar).
    Preferon vendosjet që 'zënë' më pak vend. JO e pranueshme (mund të jetë >> N-k)."""
    lira = katroret_e_lira(n, bllok, gjendja)
    return sum(n - len(r) for r in lira.values())


def h3_kolona_kritike(n, bllok, gjendja):
    """H3: (N-k) + shuma e 1/(katrorë të lirë) për çdo kolonë të mbetur.
    Kolona me pak hapësirë rrisin vlerën; kolona pa hapësirë -> INF. JO e pranueshme."""
    lira = katroret_e_lira(n, bllok, gjendja)
    if any(len(r) == 0 for r in lira.values()):
        return INF
    return (n - len(gjendja)) + sum(1 / len(r) for r in lira.values())


def h4_pranueshme(n, bllok, gjendja):
    """H4 (e propozuar, E PRANUESHME): si H1, por kthen INF kur gjendja s'mund të
    përfundohet kurrë:
      - ndonjë kolonë e mbetur s'ka asnjë katror të lirë, ose
      - rreshtat e lirë të ndryshëm janë më pak se mbretëreshat që mbeten.
    INF jepet vetëm kur s'ka zgjidhje, ndryshe jep N-k -> kurrë s'e mbivlerëson."""
    lira = katroret_e_lira(n, bllok, gjendja)
    mbetura = n - len(gjendja)
    if any(len(r) == 0 for r in lira.values()):
        return INF
    rreshta_te_lire = set(r for rr in lira.values() for r in rr)
    if len(rreshta_te_lire) < mbetura:
        return INF
    return mbetura


HEURISTIKAT = {"H1 mbetura": h1_mbetura,
               "H2 katrore te humbur": h2_katroret_humbura,
               "H3 kolona kritike": h3_kolona_kritike,
               "H4 e pranueshme": h4_pranueshme}


# ---------- A* ----------
def a_yll(n, bllok, h):
    numerator = itertools.count()          # për barazime në heap
    fillimi = ()
    open_list = [(h(n, bllok, fillimi), 0, next(numerator), fillimi)]
    vizituar = set()
    zgjeruar = 0

    while open_list:
        f, neg_g, _, gjendja = heapq.heappop(open_list)
        if gjendja in vizituar:
            continue
        vizituar.add(gjendja)
        zgjeruar += 1

        if len(gjendja) == n:                       # qëllimi
            return gjendja, zgjeruar

        kol = len(gjendja) + 1
        for r in range(1, n + 1):
            if (r, kol) in bllok or sulmohet(r, kol, gjendja):
                continue
            femija = gjendja + (r,)
            g = len(femija)
            hv = h(n, bllok, femija)
            if hv == INF:                           # rrugë pa dalje -> s'e shtojmë
                continue
            # barazimet zgjidhen në favor të g më të madh (më afër qëllimit)
            heapq.heappush(open_list, (g + hv, -g, next(numerator), femija))
    return None, zgjeruar


# ---------- Output ----------
def shfaq(n, bllok, zgjidhja):
    print(" ".join(f"queen({r},{c})." for c, r in enumerate(zgjidhja, start=1)))
    for r in range(1, n + 1):
        rreshti = []
        for c in range(1, n + 1):
            if zgjidhja[c - 1] == r: rreshti.append("Q")
            elif (r, c) in bllok:    rreshti.append("#")
            else:                    rreshti.append(".")
        print(" ".join(rreshti))


def krahaso(instancat):
    print(f"{'Instanca':<16}" + "".join(f"{e:>24}" for e in HEURISTIKAT))
    for emri, (n, bllok) in instancat:
        rreshti = f"{emri:<16}"
        for h in HEURISTIKAT.values():
            t = time.perf_counter()
            zgj, nyje = a_yll(n, bllok, h)
            ms = (time.perf_counter() - t) * 1000
            rreshti += f"{(f'{nyje} nyje, {ms:.0f}ms' if zgj else 'pa zgjidhje'):>24}"
        print(rreshti)


if __name__ == "__main__":
    if len(sys.argv) > 1:                            # python blocked_queens.py instanca.lp
        n, bllok = lexo_instancen(open(sys.argv[1]).read())
        zgj, nyje = a_yll(n, bllok, h4_pranueshme)
        print(f"Nyje te zgjeruara: {nyje}")
        shfaq(n, bllok, zgj) if zgj else print("Nuk ka zgjidhje.")
    else:
        # shembulli nga faqja e ASP competition
        n, bllok = lexo_instancen("num(1). num(2). num(3). num(4). block(1,1). block(2,2). block(4,3).")
        zgj, _ = a_yll(n, bllok, h4_pranueshme)
        shfaq(n, bllok, zgj)
        print()
        instancat = [(f"N={n}, {n} bllok", instance_rastesishme(n, n, seed=n))
                     for n in (8, 10, 12, 14)]
        krahaso(instancat)
