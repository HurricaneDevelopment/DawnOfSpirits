"""Kockacsata-szimulátor a Dawn of Spirits szabályai szerint.
Használat: python3 csata.py TAMADO_JSON VEDO_JSON [tamado_mod] [vedo_mod] [max_kor]
  egység: "harckocsi", tapasztalat: "harckocsi+" (Jó), "harckocsi++" (Elit)
  mod: {"gyalogság":1} = mindig +1, {"elso_harckocsi":1} = csak az 1. csatakörben
Szimuláció: python3 csata.py ... --sim 300
"""
import random, sys, json
ATT = {"gyalogság": 1, "harckocsi": 3, "repülő": 3, "romboló": 2, "tengeralattjáró": 2, "csatahajó": 4, "szállító": 0, "erőd": 0}
DEF = {"gyalogság": 2, "harckocsi": 2, "repülő": 2, "romboló": 2, "tengeralattjáró": 1, "csatahajó": 4, "szállító": 1, "erőd": 3}
COST = {"szállító": 3, "gyalogság": 2, "erőd": 3, "romboló": 4, "tengeralattjáró": 4, "harckocsi": 4, "repülő": 5, "csatahajó": 8}

def base(u): return u.rstrip("+")

def val(u, tbl, mods, first):
    b = base(u); xp = len(u) - len(b)
    v = tbl[b] + mods.get(b, 0) + (mods.get("elso_" + b, 0) if first else 0)
    if xp == 1 and first: v += 1
    if xp == 2: v += 1 if tbl is ATT else (1 if first else 0)
    return v

def csata(a, d, am, dm, maxr=99, kiir=True):
    A = [k for k, n in a.items() for _ in range(n)]; D = [k for k, n in d.items() for _ in range(n)]
    hA = {i: 2 if base(u) == "csatahajó" else 1 for i, u in enumerate(A)}
    hD = {i: 2 if base(u) == "csatahajó" else 1 for i, u in enumerate(D)}
    def remove(L, hp, n):
        for _ in range(n):
            el = [i for i in hp if hp[i] > 0]
            if not el: return
            bs = [i for i in el if base(L[i]) == "csatahajó" and hp[i] == 2]
            if bs: hp[bs[0]] -= 1; continue
            el.sort(key=lambda i: (COST[base(L[i])], len(L[i]))); hp[el[0]] -= 1
    def left(L, hp):
        c = {}
        for i, u in enumerate(L):
            if hp[i] > 0: c[u] = c.get(u, 0) + 1
        return c
    r = 0
    while r < maxr:
        r += 1
        la = [i for i in hA if hA[i] > 0]; ld = [i for i in hD if hD[i] > 0]
        if not la or not ld: break
        rA = [random.randint(1, 6) for _ in la]; rD = [random.randint(1, 6) for _ in ld]
        tA = sum(1 for i, x in zip(la, rA) if x <= val(A[i], ATT, am, r == 1))
        tD = sum(1 for i, x in zip(ld, rD) if x <= val(D[i], DEF, dm, r == 1))
        remove(D, hD, tA); remove(A, hA, tD)
        if kiir:
            print(f"{r}. csatakör: támadó {rA} -> {tA} találat | védő {rD} -> {tD} találat")
            print("   maradt támadó:", left(A, hA), " védő:", left(D, hD))
    la = left(A, hA); ld = left(D, hD)
    return ("TÁMADÓ NYERT" if la and not ld else "VÉDŐ NYERT" if ld and not la else "MINDKETTŐ ELPUSZTULT" if not la and not ld else "FOLYTATÓDIK"), la, ld

if __name__ == "__main__":
    args = [x for x in sys.argv[1:]]
    sim = 0
    if "--sim" in args:
        i = args.index("--sim"); sim = int(args[i + 1]); del args[i:i + 2]
    a = json.loads(args[0]); d = json.loads(args[1])
    am = json.loads(args[2]) if len(args) > 2 else {}
    dm = json.loads(args[3]) if len(args) > 3 else {}
    mx = int(args[4]) if len(args) > 4 else 99
    if sim:
        w = 0; tot = {}
        for _ in range(sim):
            e, la, _ = csata(a, d, am, dm, mx, False)
            if e == "TÁMADÓ NYERT":
                w += 1
                for k, v in la.items(): tot[k] = tot.get(k, 0) + v
        print(f"SZIMULÁCIÓ: támadó győz {w}/{sim} ({100*w/sim:.0f}%)",
              "| átlag maradt:", {k: round(v / max(w, 1), 1) for k, v in tot.items()})
    else:
        e, la, ld = csata(a, d, am, dm, mx)
        print("EREDMÉNY:", e)
