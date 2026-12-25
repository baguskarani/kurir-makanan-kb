"""Kurir Makanan: pencarian jalur + logika fuzzy + Genetic Algorithm."""
import argparse, heapq, itertools, json, random, time
from collections import deque

def muat(path="config.json"):
    with open(path) as f:
        return json.load(f)

# ---------- 1. PENCARIAN JALUR ----------
def cari(cfg, mulai, tujuan, algo="astar"):
    peta, biaya = cfg["peta"], cfg["biaya"]
    mulai, tujuan = tuple(mulai), tuple(tujuan)
    h_min = min(biaya.values())
    h = lambda p: (abs(p[0]-tujuan[0]) + abs(p[1]-tujuan[1])) * h_min  # Manhattan
    t0 = time.perf_counter()
    antrean = deque([(0, 0, mulai)]) if algo in ("bfs", "dfs") else [(h(mulai), 0, mulai)]
    induk, g, tutup, no = {mulai: None}, {mulai: 0}, set(), 0
    while antrean:
        if algo == "bfs":   _, _, p = antrean.popleft()   # FIFO
        elif algo == "dfs": _, _, p = antrean.pop()       # LIFO
        else:               _, _, p = heapq.heappop(antrean)
        if p in tutup: continue
        tutup.add(p)
        if p == tujuan: break
        for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
            r, c = p[0]+dr, p[1]+dc
            if not (0 <= r < len(peta) and 0 <= c < len(peta[0])) or peta[r][c] == "#": continue
            q, gb = (r, c), g[p] + biaya[peta[r][c]]
            if q in tutup: continue
            if algo == "astar":
                if q in g and gb >= g[q]: continue
            elif algo != "dfs" and q in g: continue
            g[q], induk[q] = gb, p
            no += 1
            kunci = gb + h(q) if algo == "astar" else h(q)   # greedy hanya h
            if algo in ("bfs", "dfs"): antrean.append((0, no, q))
            else: heapq.heappush(antrean, (kunci, no, q))
    else:
        raise ValueError(f"Tidak ada jalur {mulai} -> {tujuan}")
    jalur = []
    while p is not None:
        jalur.append(p); p = induk[p]
    jalur.reverse()
    return {"jalur": jalur, "langkah": len(jalur)-1,
            "biaya": sum(biaya[peta[r][c]] for r, c in jalur[1:]),
            "diperiksa": len(tutup), "waktu_ms": (time.perf_counter()-t0)*1000}

# ---------- 2. LOGIKA FUZZY (Mamdani, centroid) ----------
def trapesium(x, a, b, c, d):
    if x < a or x > d: return 0.0
    if x < b: return (x-a)/(b-a)
    if x > c: return (d-x)/(d-c)
    return 1.0

SUHU  = {"dingin": (0,0,35,50), "hangat": (40,55,55,70), "panas": (60,75,100,100)}
MACET = {"lengang": (0,0,20,45), "sedang": (30,50,50,70), "padat": (55,80,100,100)}
PRIO  = {"rendah": (0,0,20,45), "sedang": (30,50,50,70), "tinggi": (55,80,100,100)}
ATURAN = {
 ("dingin","lengang"): "sedang", ("dingin","sedang"): "tinggi", ("dingin","padat"): "tinggi",
 ("hangat","lengang"): "sedang", ("hangat","sedang"): "sedang", ("hangat","padat"): "tinggi",
 ("panas","lengang"): "rendah",  ("panas","sedang"): "rendah",  ("panas","padat"): "sedang"}

def prioritas(suhu, macet):
    suhu, macet = max(0, min(100, suhu)), max(0, min(100, macet))
    kuat = {k: 0.0 for k in PRIO}
    for (s, m), out in ATURAN.items():
        a = min(trapesium(suhu, *SUHU[s]), trapesium(macet, *MACET[m]))
        kuat[out] = max(kuat[out], a)
    atas = bawah = 0.0
    for y in range(101):
        mu = max(min(kuat[k], trapesium(y, *PRIO[k])) for k in PRIO)
        atas += y*mu; bawah += mu
    return atas/bawah if bawah else 50.0

# ---------- 3. GENETIC ALGORITHM ----------
def siapkan(cfg, algo):
    titik = {"S": [(r, b.index("S")) for r, b in enumerate(cfg["peta"]) if "S" in b][0]}
    titik.update({n: d["posisi"] for n, d in cfg["pelanggan"].items()})
    rute = {(a, b): cari(cfg, titik[a], titik[b], algo) for a in titik for b in titik if a != b}
    prio = {n: prioritas(d["suhu"], d["macet"]) for n, d in cfg["pelanggan"].items()}
    return titik, rute, prio

def nilai(urutan, rute, prio, bobot):
    """Makin kecil makin baik: biaya total + penalti (prioritas x waktu tiba)."""
    pos, t, penalti = "S", 0, 0.0
    for n in urutan:
        t += rute[pos, n]["biaya"]
        penalti += prio[n]/100 * t
        pos = n
    return t + bobot*penalti

def order_crossover(a, b):
    i, j = sorted(random.sample(range(len(a)), 2))
    tengah = a[i:j+1]
    sisa = [x for x in b if x not in tengah]
    return sisa[:i] + tengah + sisa[i:]

def ga(rute, prio, bobot, populasi, generasi, pc, pm, elit, seed):
    random.seed(seed)
    fit = lambda k: nilai(k, rute, prio, bobot)
    pop = [random.sample(list(prio), len(prio)) for _ in range(populasi)]
    riwayat = []
    for _ in range(generasi):
        pop.sort(key=fit)
        riwayat.append(fit(pop[0]))
        baru = [k[:] for k in pop[:elit]]                      # elitism
        while len(baru) < populasi:
            a = min(random.sample(pop, 3), key=fit)            # seleksi turnamen
            b = min(random.sample(pop, 3), key=fit)
            anak = order_crossover(a, b) if random.random() < pc else a[:]
            if random.random() < pm:                           # mutasi tukar
                i, j = random.sample(range(len(anak)), 2)
                anak[i], anak[j] = anak[j], anak[i]
            baru.append(anak)
        pop = baru
    terbaik = min(pop, key=fit)
    return terbaik, fit(terbaik), riwayat

def brute_force(rute, prio, bobot):
    k = min(itertools.permutations(prio), key=lambda u: nilai(u, rute, prio, bobot))
    return list(k), nilai(k, rute, prio, bobot)

# ---------- 4. VISUALISASI ----------
def gambar(cfg, titik, rute, urutan, simpan=None):
    import matplotlib.pyplot as plt
    kode = {".": 0, "S": 0, "m": 1, "x": 2, "#": 3}
    from matplotlib.colors import ListedColormap
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.imshow([[kode[c] for c in b] for b in cfg["peta"]], vmin=0, vmax=3,
              cmap=ListedColormap(["white", "gold", "tomato", "dimgray"]))
    for n, (r, c) in titik.items():
        ax.text(c, r, n, ha="center", va="center", weight="bold", bbox=dict(fc="lightblue"))
    ax.set_title("Putih=1  Kuning=3  Merah=5  Abu=tertutup\n" + " > ".join(["S"]+urutan))
    jalur = []
    for a, b in zip(["S"]+urutan, urutan):
        jalur += rute[a, b]["jalur"]
    x, y = [p[1] for p in jalur], [p[0] for p in jalur]
    if simpan:
        ax.plot(x, y, "b-", alpha=.6); fig.savefig(simpan, dpi=130)
    else:
        garis, = ax.plot([], [], "b-", alpha=.6)
        kurir, = ax.plot([], [], "go", ms=14)
        for i in range(len(x)):
            garis.set_data(x[:i+1], y[:i+1]); kurir.set_data([x[i]], [y[i]]); plt.pause(.08)
        plt.show()
    plt.close(fig)

# ---------- 5. PROGRAM UTAMA ----------
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    ap.add_argument("--algo", choices=["bfs","dfs","greedy","astar"], default="astar")
    ap.add_argument("--ubah", nargs="*", default=[], help="contoh: P1:suhu=30 P2:macet=95")
    ap.add_argument("--simpan", help="simpan gambar, tanpa animasi")
    a = ap.parse_args()
    cfg = muat(a.config)
    for u in a.ubah:
        nama, isi = u.split(":"); kunci, v = isi.split("=")
        cfg["pelanggan"][nama][kunci] = float(v)
    titik, rute, prio = siapkan(cfg, a.algo)
    urutan, skor, _ = ga(rute, prio, cfg["bobot_prioritas"], **cfg["ga"])
    pos = "S"
    for n in urutan:
        r, d = rute[pos, n], cfg["pelanggan"][n]
        print(f"{pos}->{n} suhu={d['suhu']} macet={d['macet']} prioritas={prio[n]:.1f} "
              f"langkah={r['langkah']} biaya={r['biaya']} diperiksa={r['diperiksa']} "
              f"waktu={r['waktu_ms']:.3f}ms\n  jalur={r['jalur']}")
        pos = n
    print("Urutan:", " > ".join(urutan), f"| fitness={skor:.2f}")
    gambar(cfg, titik, rute, urutan, a.simpan)
