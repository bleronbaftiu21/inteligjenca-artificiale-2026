# Inteligjenca Artificiale 2026

Detyrat semestrale për lëndën **Inteligjenca Artificiale** (Universiteti i Prishtinës), në Python 3.

| Detyra | Tema | Problemet | Folderi |
|---|---|---|---|
| **1** | Teknikat e painformuara të kërkimit | Social Golfers (DFS), Sudoku (BFS), Latin Square (IDDFS), Search Trees | [`detyra1-uninformed-search`](detyra1-uninformed-search) |
| **2** | Kërkimi i informuar, SAT, CSP, metaheuristika | Blocked N-Queens (A*), ulja e mysafirëve (SAT), Killer Sudoku (CSP), Torso Decompositions (Iterated Greedy + SA) | [`detyra2-informed-csp-sat`](detyra2-informed-csp-sat) |

Çdo folder ka README-në e vet me shpjegimin e modelimit, mënyrën e ekzekutimit dhe rezultatet.

## Ekzekutimi

```bash
cd detyra1-uninformed-search && python 2_sudoku.py
cd detyra2-informed-csp-sat  && python 1_blocked_queens.py
```

Detyra 1 nuk kërkon paketa shtesë. Detyra 2 kërkon vetëm `pip install python-sat` (për pjesën SAT).
