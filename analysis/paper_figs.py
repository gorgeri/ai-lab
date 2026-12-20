# Figures for the paper, computed from the run logs (Sprint Sim numbers from analysis/sprint results).
# Usage: <venv>/python analysis/paper_figs.py en|uk   -> paper/fig/<lang>/*.png
import sys, math, json, os, random, statistics as st
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "lore-generator")
from lore import evalrun, stats

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
OUT = f"paper/fig/{LANG}"
os.makedirs(OUT, exist_ok=True)

BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1-2 (validated pair)
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": INK2,
    "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
    "legend.frameon": False, "savefig.dpi": 300, "savefig.bbox": "tight",
})

T = {
 "en": dict(ds="DeepSeek v4.1 Flash", so="Claude Sonnet 5.5",
   cond={"A": "A: one agent", "B": "B: five repeats", "П": "N: five neutral texts", "Л": "P: five personas"},
   t0="T0", t1="T1", nomodel="no-model baselines",
   err="Mean error, |log2(estimate / team estimate)|  (lower is better)",
   cmp={"ЛB": "P vs B (main)", "ЛП": "P vs N", "ЛA": "P vs A", "BA": "B vs A"},
   gain="Gain of the first condition, % (95% interval)", worse="worse", better="better",
   rep1="Error of answer 1, log2", rep2="Error of answer 2, log2",
   neff="five answers ≈ {n:.2f} independent", tasks="circle area = number of tasks",
   rows=["Average error of one agent", "Diversity of answers", "Error of the team"],
   before="without discussion", after="with discussion", sq="Squared error, story points²"),
 "uk": dict(ds="DeepSeek v4.1 Flash", so="Claude Sonnet 5.5",
   cond={"A": "A: один агент", "B": "B: п'ять повторів", "П": "N: п'ять нейтральних текстів", "Л": "P: п'ять персон"},
   t0="T0", t1="T1", nomodel="розрахунки без моделі",
   err="Середня похибка, |log2(оцінка / оцінка команди)|  (менше — краще)",
   cmp={"ЛB": "P проти B (основне)", "ЛП": "P проти N", "ЛA": "P проти A", "BA": "B проти A"},
   gain="Виграш першої умови, % (95% інтервал)", worse="гірше", better="краще",
   rep1="Похибка відповіді 1, log2", rep2="Похибка відповіді 2, log2",
   neff="п'ять відповідей ≈ {n:.2f} незалежних", tasks="площа кола = кількість задач",
   rows=["Середня похибка одного агента", "Різноманітність відповідей", "Похибка команди"],
   before="без обговорення", after="з обговоренням", sq="Квадрат похибки, story points²"),
}[LANG]

def load(p):
    tasks, ans = [], {}
    for l in open(p):
        r = json.loads(l)
        if r["kind"] == "task":
            tasks.append(r)
        elif r.get("text"):
            ans[(r["task"], r["variant"], r["no"])] = r
    return tasks, list(ans.values())

RUNS = {"ds": load("lore-generator/runs/eval-20261202-180921.jsonl"),
        "so": load("lore-generator/runs/sonnet-20261203.jsonl")}
SC = {k: evalrun.score(*v) for k, v in RUNS.items()}
MOD = [("ds", BLUE, "o", -0.12), ("so", ORANGE, "s", 0.12)]
mean = lambda xs: sum(xs) / len(xs)

def boot_ci(xs, rounds=2000, seed=1):
    rnd, n = random.Random(seed), len(xs)
    ms = sorted(sum(rnd.choice(xs) for _ in range(n)) / n for _ in range(rounds))
    return ms[int(0.025 * rounds)], ms[int(0.975 * rounds)]

def style(ax, n):
    ax.set_ylim(-0.6, n - 0.4)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right", ncol=2, fontsize=8, bbox_to_anchor=(1, 1.0), borderaxespad=0)

def dots(ax, key, col, mk, y, m, lo, hi, first):
    ax.plot([lo, hi], [y, y], color=col, lw=1.6, solid_capstyle="round")
    ax.plot(m, y, mk, ms=6, color=col, mec="white", mew=1, label=T[key] if first else None)

# Fig 1: mean error by condition, dots + 95% interval, no-model baselines as reference lines
def fig_errors():
    order = ["Л", "П", "B", "A"]
    fig, ax = plt.subplots(figsize=(6.3, 2.5))
    for key, col, mk, dy in MOD:
        for i, v in enumerate(order):
            xs = SC[key][v]
            dots(ax, key, col, mk, i + dy, mean(xs), *boot_ci(xs), i == 0)
    for v, ls in (("Т0", (0, (1, 2))), ("Т1", (0, (4, 2)))):
        m = mean(SC["ds"][v])
        ax.axvline(m, color=INK2, lw=1, ls=ls)
        ax.text(m + 0.003, -0.55, f"{T['t' + v[-1]]} = {m:.3f}", fontsize=7.5, color=INK2, va="bottom")
    ax.set_yticks(range(len(order)), [T["cond"][v] for v in order])
    ax.set_xlabel(T["err"])
    style(ax, len(order))
    fig.savefig(f"{OUT}/fig1_errors.png"); plt.close(fig)

# Fig 2: forest plot of the pre-registered comparisons
def fig_gain():
    pairs = [("B", "A"), ("Л", "A"), ("Л", "П"), ("Л", "B")]
    fig, ax = plt.subplots(figsize=(6.3, 2.3))
    for key, col, mk, dy in MOD:
        for i, (x, y) in enumerate(pairs):
            c = stats.compare(SC[key][x], SC[key][y], 1, 10000)
            dots(ax, key, col, mk, i + dy, 100 * c["gain"], 100 * c["low"], 100 * c["high"], i == 0)
    ax.axvline(0, color=INK, lw=0.9)
    ax.set_yticks(range(len(pairs)), [T["cmp"][x + y] for x, y in pairs])
    ax.set_xlim(-16, 12)
    ax.text(-15.5, -0.55, "← " + T["worse"], fontsize=7.5, color=INK2, va="bottom")
    ax.text(11.5, -0.55, T["better"] + " →", fontsize=7.5, color=INK2, va="bottom", ha="right")
    ax.set_xlabel(T["gain"])
    style(ax, len(pairs))
    fig.savefig(f"{OUT}/fig2_gain.png"); plt.close(fig)

def signed(tasks, answers, v="B"):
    by = {(a["task"], a["no"]): a["estimate"] for a in answers if a["variant"] == v}
    real = {t["id"]: t["real"] for t in tasks}
    e = lambda x, t: math.log2(x / real[t]) if x and x > 0 else None
    return [[e(by.get((t["id"], n)), t["id"]) for t in tasks] for n in range(1, 6)]

def mean_rho(cols):
    rs = []
    for i in range(5):
        for j in range(i + 1, 5):
            pr = [(a, b) for a, b in zip(cols[i], cols[j]) if a is not None and b is not None]
            rs.append(st.correlation(*zip(*pr)))
    return st.mean(rs)

# Fig 3: answer 1 vs answer 2 of the same task. Discrete scale -> sized circles, not jitter
def fig_corr():
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 3.1), sharex=True, sharey=True)
    for ax, (key, col, mk, _) in zip(axs, MOD):
        cols = signed(*RUNS[key]); r = mean_rho(cols)
        cnt = Counter((round(a, 2), round(b, 2)) for a, b in zip(cols[0], cols[1]) if a is not None and b is not None)
        xs, ys, ss = zip(*[(a, b, n) for (a, b), n in cnt.items()])
        ax.plot([-5, 5], [-5, 5], color=INK2, lw=0.7, ls=(0, (4, 2)), zorder=0)
        ax.scatter(xs, ys, s=[6 * n for n in ss], color=col, alpha=0.55, edgecolors="white", linewidths=0.5)
        ax.set_title(T[key], fontsize=9, loc="left")
        ax.text(0.03, 0.97, f"ρ = {r:.2f}\n" + T["neff"].format(n=5 / (1 + 4 * r)),
                transform=ax.transAxes, va="top", fontsize=8)
        ax.set_xlim(-4.5, 4.5); ax.set_ylim(-4.5, 4.5); ax.set_aspect("equal")
        ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
        ax.set_xlabel(T["rep1"])
    axs[0].set_ylabel(T["rep2"])
    fig.text(0.99, -0.02, T["tasks"], ha="right", fontsize=7.5, color=INK2)
    fig.savefig(f"{OUT}/fig3_corr.png"); plt.close(fig)

# Fig 4: Sprint Sim, diversity prediction decomposition, cycles 6-10 (values from the Sprint Sim analysis)
def fig_sprint():
    team, div = (8.05, 7.88), (2.07, 1.00)
    avg = (team[0] + div[0], team[1] + div[1])  # avg member error = team error + diversity
    rows = list(zip(T["rows"], (avg, div, team)))[::-1]
    fig, ax = plt.subplots(figsize=(6.3, 1.8))
    for i, (lab, (a, b)) in enumerate(rows):
        ax.plot([a, b], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
        ax.plot(a, i, "o", ms=7, color="#9c9c9c", mec="white", mew=1, zorder=2, label=T["before"] if i == 0 else None)
        ax.plot(b, i, "o", ms=7, color=BLUE, mec="white", mew=1, zorder=3, label=T["after"] if i == 0 else None)
        ax.text(max(a, b) + 0.25, i, f"{a:.2f} → {b:.2f}", va="center", fontsize=8)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(0, 12.5)
    ax.set_xlabel(T["sq"])
    style(ax, len(rows))
    fig.savefig(f"{OUT}/fig4_sprint.png"); plt.close(fig)

for f in (fig_errors, fig_gain, fig_corr, fig_sprint):
    f()
print("ok", OUT)
