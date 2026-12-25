import copy, statistics as st
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from kurir import *

cfg = muat(); W = cfg["bobot_prioritas"]
titik, rute, prio = siapkan(cfg, "astar")

print("== 1. PENCARIAN (waktu rata-rata 10x) ==")
for a, b in [("S","P1"),("S","P6"),("P2","P5"),("P3","P4"),("P7","P8")]:
    for al in ["bfs","dfs","greedy","astar"]:
        h = [cari(cfg, titik[a], titik[b], al) for _ in range(10)]
        r = h[0]
        print(f"{a}-{b} {al:6} langkah={r['langkah']} biaya={r['biaya']} diperiksa={r['diperiksa']} waktu={st.mean(x['waktu_ms'] for x in h):.3f}ms")

print("== 2. FUZZY ==")
for s, m in [(0,0),(100,100),(75,20),(55,50),(35,90),(100,0),(0,100)]:
    print(f"suhu={s} macet={m} -> {prioritas(s,m):.2f}")
fig, axs = plt.subplots(3, 1, figsize=(7, 8))
for ax, (nama, himp) in zip(axs, [("Suhu (C)",SUHU),("Kepadatan (%)",MACET),("Prioritas",PRIO)]):
    for k, p in himp.items():
        ax.plot(range(101), [trapesium(x,*p) for x in range(101)], label=k)
    ax.set_title(nama); ax.legend()
fig.tight_layout(); fig.savefig("grafik_fuzzy.png", dpi=130)

print("== 3. GA (5 seed) ==")
plt.figure(figsize=(7,4))
for pop, gen, pm in [(10,30,0.05),(30,60,0.1),(60,100,0.2),(100,150,0.4)]:
    hasil = [ga(rute, prio, W, pop, gen, 0.9, pm, 2, s) for s in range(1,6)]
    f = [h[1] for h in hasil]
    print(f"pop={pop} gen={gen} pm={pm}: terbaik={min(f):.2f} rata={st.mean(f):.2f} std={st.stdev(f):.2f}")
    plt.plot([st.mean(v) for v in zip(*[h[2] for h in hasil])], label=f"pop={pop}, pm={pm}")
plt.xlabel("Generasi"); plt.ylabel("Fitness rata-rata terbaik"); plt.legend()
plt.tight_layout(); plt.savefig("konvergensi.png", dpi=130)

print("== 4. GA vs BRUTE FORCE ==")
t = time.perf_counter(); ub, fb = brute_force(rute, prio, W); tb = time.perf_counter()-t
t = time.perf_counter(); ug, fg, _ = ga(rute, prio, W, **cfg["ga"]); tg = time.perf_counter()-t
print(f"brute {ub} {fb:.2f} {tb:.2f}s\nga    {ug} {fg:.2f} {tg:.2f}s")

print("== 5. PENGARUH FUZZY ==")
for label, ubah in [("awal",{}), ("P4 dingin+macet, P3 panas+lengang",{"P4":{"suhu":20,"macet":100},"P3":{"suhu":90,"macet":0}})]:
    c = copy.deepcopy(cfg); [c["pelanggan"][n].update(v) for n,v in ubah.items()]
    tt, rr, pp = siapkan(c, "astar")
    u, f = brute_force(rr, pp, W)
    print(label, f"prio P4={pp["P4"]:.1f}", u)
    gambar(c, tt, rr, u, f"rute_{label.split()[0]}.png")
