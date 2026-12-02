"""
Detyra 2 - Pjesa 4: Torso Decompositions (ESA SpOC-3) me metaheuristika (Local Search)

Problemi (shkurt):
  - Input: graf i padrejtuar G me n nyje (data/easy.gr, medium.gr, hard.gr)
  - Zgjidhja: x = [p1, ..., pn, t]  -> një permutacion i nyjeve + pragu t
  - Procesi i eliminimit: lexojmë permutacionin nga e majta në të djathtë; për çdo
    nyje u, fqinjët e saj që vijnë MË VONË ("dalës") lidhen të gjithë mes tyre
    (shtohen brinjë të reja). outdeg(u) = sa fqinjë dalës ka u në atë moment.
  - Torso = n - t nyjet e fundit;  gjerësia = max outdeg brenda torsos.
  - Dy objektiva: torso sa më e madhe (t i vogël) dhe gjerësi sa më e vogël.
    Vlerësohet me hypervolume të frontit Pareto (max 20 zgjidhje).

Ideja kryesore: me NJË eliminim marrim outdeg për çdo pozicion, pra gjerësinë për
ÇDO t njëherësh:  w(t) = max(outdeg[t:]).  Kështu një permutacion jep gjithë frontin.

Metaheuristika: Iterated Greedy (shkatërro + rindërto) me kriter pranimi si te
Simulated Annealing, duke nisur nga renditja greedy "min-degree".
"""
import json, math, os, random, sys, time

DIR = os.path.dirname(os.path.abspath(__file__))

W_MAX = 501      # sipas ESA: gjerësitë > 500 llogariten si 501


def lexo_grafin(path):
    brinjet = [tuple(map(int, l.split())) for l in open(path) if l.strip()]
    n = max(max(b) for b in brinjet) + 1
    adj = [set() for _ in range(n)]
    for u, v in brinjet:
        adj[u].add(v); adj[v].add(u)
    return n, adj


# ---------- Vlerësimi i një permutacioni ----------
def eliminimi(adj, perm):
    """Kthen outdeg[i] për nyjen në pozicionin i (përfshirë brinjët e shtuara)."""
    g = [set(s) for s in adj]                 # kopje, sepse shtojmë brinjë
    outdeg = []
    for u in perm:
        dales = g[u]                          # nyjet e eliminuara janë hequr -> mbeten vetëm ato më vonë
        outdeg.append(len(dales))
        if len(dales) > W_MAX:                # zgjidhje e keqe -> ndërpresim
            return None
        for v in dales:
            g[v].discard(u)
            g[v] |= dales - {v}               # fqinjët dalës bëhen klikë
    return outdeg


def gjeresite(outdeg):
    """w[t] = gjerësia e torsos kur pragu është t (max i outdeg nga t deri në fund)."""
    w, mx = [0] * len(outdeg), 0
    for i in range(len(outdeg) - 1, -1, -1):
        mx = max(mx, outdeg[i]); w[i] = mx
    return w


def kosto(outdeg):
    """Sa më e vogël aq më mirë: hypervolume = Σ_t (W_MAX - w(t)), pra minimizojmë Σ_t w(t)."""
    return math.inf if outdeg is None else sum(gjeresite(outdeg))


def hypervolume(n, outdeg):
    return 1 - kosto(outdeg) / (n * W_MAX)    # i normalizuar në [0, 1]


# ---------- Ndërtimi greedy: min-degree i rastësuar ----------
def greedy_nga(g, mbetur, perm, zhurma=0.0):
    """Vazhdon eliminimin nga gjendja (g, mbetur): zgjedh gjithmonë nyjen me shkallën
    më të vogël (+ pak zhurmë e rastësishme që çdo rindërtim të dalë ndryshe)."""
    while mbetur:
        u = min(mbetur, key=lambda x: len(g[x]) + zhurma * random.random())
        perm.append(u); mbetur.remove(u)
        for v in g[u]:
            g[v].discard(u); g[v] |= g[u] - {v}
    return perm


def min_degree(n, adj, zhurma=0.5):
    return greedy_nga([set(s) for s in adj], set(range(n)), [], zhurma)


def gjendja_pas(adj, prefiksi):
    """Grafi pasi janë eliminuar nyjet e prefiksit (me brinjët e shtuara)."""
    g = [set(s) for s in adj]
    for u in prefiksi:
        for v in g[u]:
            g[v].discard(u); g[v] |= g[u] - {v}
        g[u] = set()
    return g


# ---------- Metaheuristika: Iterated Greedy me pranim Simulated Annealing ----------
def iterated_greedy(n, adj, kohe_s, arkivi, zhurma=2.0):
    """1) Zgjidhja fillestare: min-degree.
       2) Përsërit: SHKATËRRO pjesën pas një pozicioni të rastësishëm k,
          RINDËRTO atë me min-degree të rastësuar, PRANO sipas Simulated Annealing.
       Çdo permutacion i vlerësuar shtohet në arkivin e frontit Pareto."""
    aktual = min_degree(n, adj)
    od = eliminimi(adj, aktual)
    k_aktual = kosto(od); shto_ne_arkiv(arkivi, aktual, od)
    print(f"  Min-degree:  HV(20 pika)={hv_i_pikave(n, zgjidh_20(n, arkivi)):.5f}, gjerësia e plotë={max(od)}")
    T0 = 0.002 * k_aktual                    # temperatura fillestare
    fillimi, iter_, pranuar = time.time(), 0, 0
    while (koha := time.time() - fillimi) < kohe_s:
        T = T0 * (1 - koha / kohe_s) + 1e-9  # ftohje lineare
        k = random.randrange(n)              # pika e prerjes
        g = gjendja_pas(adj, aktual[:k])
        fqinj = greedy_nga(g, set(aktual[k:]), aktual[:k], zhurma)
        od = eliminimi(adj, fqinj)
        k_fqinj = kosto(od); shto_ne_arkiv(arkivi, fqinj, od)
        if k_fqinj <= k_aktual or random.random() < math.exp(-(k_fqinj - k_aktual) / T):
            aktual, k_aktual = fqinj, k_fqinj; pranuar += 1
        iter_ += 1
    print(f"  IG: {iter_} iterime, {pranuar} të pranuara")


# ---------- Arkivi i frontit Pareto dhe dorëzimi ----------
def shto_ne_arkiv(arkivi, perm, outdeg):
    """arkivi[w] = (t më i vogël, permutacioni) që jep gjerësi <= w.
    Çdo vektor dorëzimi mund të ketë permutacion tjetër, prandaj ruajmë të mirin për çdo w."""
    if outdeg is None:
        return
    w = gjeresite(outdeg)
    for t in range(len(w)):
        if t == 0 or w[t] < w[t - 1]:
            if w[t] not in arkivi or t < arkivi[w[t]][0]:
                arkivi[w[t]] = (t, perm[:])


def hv_i_pikave(n, pikat):
    """Hypervolume (i normalizuar) i pikave (t, w) me pikë reference (n, W_MAX)."""
    pikat = sorted(pikat)
    hv, w_min = 0, W_MAX
    for i, (t, w) in enumerate(pikat):
        w_min = min(w_min, w)
        t_tjeter = pikat[i + 1][0] if i + 1 < len(pikat) else n
        hv += (t_tjeter - t) * (W_MAX - w_min)
    return hv / (n * W_MAX)


def zgjidh_20(n, arkivi, max_pika=20):
    """Zgjedhja greedy e max 20 pikave që japin hypervolume-in më të madh."""
    kandidatet = [(t, w) for w, (t, _) in arkivi.items()]
    zgjedhura = []
    while kandidatet and len(zgjedhura) < max_pika:
        me_e_mira = max(kandidatet, key=lambda p: hv_i_pikave(n, zgjedhura + [p]))
        zgjedhura.append(me_e_mira); kandidatet.remove(me_e_mira)
    return sorted(zgjedhura)


def zgjidh(emri, path, problem_id, kohe_s):
    random.seed(0)
    n, adj = lexo_grafin(path)
    print(f"\n=== {emri}: n={n}, m={sum(map(len, adj)) // 2} ===")
    arkivi = {}
    iterated_greedy(n, adj, kohe_s, arkivi)
    pikat = zgjidh_20(n, arkivi)
    print(f"  Pas IG:      HV(20 pika)={hv_i_pikave(n, pikat):.5f}, gjerësia e plotë={pikat[0][1]}")
    print("  (madhësia e torsos, gjerësia):", [(n - t, w) for t, w in pikat])
    vektoret = [arkivi[w][1] + [t] for t, w in pikat]
    for x in vektoret:                                   # kontroll: a përputhet vlerësimi?
        assert sorted(x[:-1]) == list(range(n))
        assert max(eliminimi(adj, x[:-1])[x[-1]:]) == dict((t, w) for t, w in pikat)[x[-1]]
    json.dump([{"decisionVector": vektoret, "problem": problem_id,
                "challenge": "spoc-3-torso-decompositions"}], open(os.path.join(DIR, "rezultatet", f"dorezimi_{emri}.json"), "w"))
    print(f"  U ruajt: rezultatet/dorezimi_{emri}.json")


if __name__ == "__main__":
    kohe = float(sys.argv[1]) if len(sys.argv) > 1 else 60      # sekonda për çdo graf
    grafet = sys.argv[2:] or ["easy", "medium", "hard"]
    ids = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}
    for g in grafet:
        zgjidh(g, os.path.join(DIR, "data", f"{g}.gr"), ids[g], kohe)
