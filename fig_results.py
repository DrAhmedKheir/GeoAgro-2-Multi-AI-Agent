"""Figures 2-3 and summary table from the in-silico Decision Assurance experiment."""
import json, pickle, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scimai_da_experiment as m

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#888888", "axes.linewidth": 0.7,
                     "xtick.color": "#555555", "ytick.color": "#555555", "axes.labelcolor": "#191919",
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
INK, MUTED = "#191919", "#666666"
COL = {"rule": "#257de0", "pipeline": "#f47230", "confgate": "#00b894", "da": "#6a4ce2"}
LAB = {"rule": "P0 Rule", "pipeline": "P1 Fixed pipeline", "confgate": "P2 Confidence-gated", "da": "P3 Decision Assurance"}
STC = {"ADVISE": "#008a17", "GUARDED": "#7fbf7f", "CONDITIONAL": "#00b894", "EXPERT": "#6a4ce2", "ABSTAIN": "#ec4647"}
STL = {"ADVISE": "Advise", "GUARDED": "Advise with guardrails", "CONDITIONAL": "Conditional advice",
       "EXPERT": "Expert review", "ABSTAIN": "Abstain"}

summ = json.load(open("results_summary.json"))
raw = pickle.load(open("results_raw.pkl", "rb"))


def ms(sc, k, f, scale=1.0):
    a = np.array([r[k][f] for r in summ[sc]]) * scale
    return a.mean(), 1.96 * a.std(ddof=1) / np.sqrt(len(a))


def panel(ax, letter, title):
    ax.set_title(title, loc="left", fontsize=7.8, fontweight="bold", color=INK, pad=4)
    ax.text(-0.16, 1.06, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")


# ---------------------------------------------------------------- Figure 2: performance
fig, axs = plt.subplots(2, 2, figsize=(7.48, 5.6))
fig.subplots_adjust(left=0.09, right=0.98, top=0.93, bottom=0.08, wspace=0.32, hspace=0.48)
pols = ["rule", "pipeline", "confgate", "da"]

# (a) harmful released advice per 100 decisions
ax = axs[0, 0]; panel(ax, "a", "Harmful released advice (per 100 decisions)")
for j, sc in enumerate(["nominal", "shift"]):
    for i, k in enumerate(pols):
        mu, ci = ms(sc, k, "harmful_rate", 100)
        x = i + (j - 0.5) * 0.34
        ax.bar(x, mu, width=0.30, color=COL[k], alpha=1.0 if j else 0.55, edgecolor="white", linewidth=1)
        ax.errorbar(x, mu, ci, color=INK, lw=0.8, capsize=2)
        ax.text(x, mu + ci + 0.4, f"{mu:.1f}", ha="center", fontsize=6.2, color=INK)
ax.set_xticks(range(4)); ax.set_xticklabels(["P0\nRule", "P1\nPipeline", "P2\nConf.-gated", "P3\nDA"])
ax.set_ylabel("Harmful advice (%)"); ax.grid(axis="x", visible=False)
ax.text(0.98, 0.95, "light = nominal\ndark = distribution shift", transform=ax.transAxes, ha="right", va="top",
        fontsize=6.4, color=MUTED)

# (b) risk-coverage (pooled sweep seeds)
ax = axs[0, 1]; panel(ax, "b", "Selective risk versus autonomous coverage")
for sc, ls in [("nominal", "--"), ("shift", "-")]:
    rows = [r for rep in raw[sc][:2] for r in rep]
    for key, pol in [("conf_sweep", "confgate"), ("da_sweep", "da")]:
        pts = []
        for t in rows[0][key]:
            vals = [r[key][t] for r in rows]
            rel = [v for v in vals if v is not None]
            cov = len(rel) / len(vals); risk = np.mean(np.array(rel) > m.HARM) * 100
            pts.append((cov * 100, risk))
        pts.sort()
        x, y = zip(*pts)
        ax.plot(x, y, ls, color=COL[pol], lw=1.6, marker="o", ms=3.2, mec="white", mew=0.6)
    for pol in ["rule", "pipeline"]:
        mu, _ = ms(sc, pol, "harmful_rate", 100)
        ax.plot(100, mu, "s" if pol == "pipeline" else "D", color=COL[pol], ms=5.5, mec="white",
                mew=0.6, alpha=1 if sc == "shift" else 0.55)
ax.set_xlabel("Decisions released autonomously (%)"); ax.set_ylabel("Harmful among released (%)")
ax.set_ylim(0, 10.5); ax.set_xlim(40, 102)
ax.text(42, 10.2, "Squares: P1 fixed pipeline (all advice released);\nP0 rule (19-24% harmful) is off scale", fontsize=6.0, color=MUTED, va="top")
ax.text(97, 7.0, "P2", color=COL["confgate"], fontsize=7, fontweight="bold", ha="right")
ax.text(84, 1.6, "P3", color=COL["da"], fontsize=7, fontweight="bold")
ax.plot([], [], "--", color="#888", label="nominal"); ax.plot([], [], "-", color="#888", label="shift")
ax.legend(frameon=False, fontsize=6.3, loc="upper left", bbox_to_anchor=(0.0, 0.70))

# (c) equity
ax = axs[1, 0]; panel(ax, "c", "Who bears harmful advice? (distribution shift)")
grp = [("harmful_small", "Smallholder\n(low buffer)"), ("harmful_large", "Commercial"), ("harmful_highC", "High-\nconsequence")]
for gi, (f, lab) in enumerate(grp):
    for i, k in enumerate(pols):
        mu, ci = ms("shift", k, f, 100)
        x = gi + (i - 1.5) * 0.2
        ax.bar(x, mu, width=0.18, color=COL[k], edgecolor="white", linewidth=0.8)
        ax.errorbar(x, mu, ci, color=INK, lw=0.7, capsize=1.5)
ax.set_xticks(range(3)); ax.set_xticklabels([g[1] for g in grp]); ax.set_ylabel("Harmful advice (%)")
ax.grid(axis="x", visible=False)
for i, k in enumerate(pols):
    ax.bar(0, 0, color=COL[k], label=LAB[k])
ax.legend(frameon=False, fontsize=6.2, ncol=2, loc="upper right", bbox_to_anchor=(1.02, 1.02))
ax.set_ylim(0, 38)

# (d) three-pillar trade-off table-chart
ax = axs[1, 1]; panel(ax, "d", "Economic and environmental outcomes (shift)")
metrics = [("regret", "Decision regret\n($/ha)"), ("total_cost", "Regret + evidence\nand expert cost ($/ha)"),
           ("drain", "Drainage\n(mm, x10)")]
for mi, (f, lab) in enumerate(metrics):
    for i, k in enumerate(pols):
        sc_ = 10 if f == "drain" else 1
        mu, ci = ms("shift", k, f, sc_)
        x = mi + (i - 1.5) * 0.2
        ax.bar(x, mu, width=0.18, color=COL[k], edgecolor="white", linewidth=0.8)
        ax.errorbar(x, mu, ci, color=INK, lw=0.7, capsize=1.5)
ax.set_xticks(range(3)); ax.set_xticklabels([mm[1] for mm in metrics], fontsize=6.6)
ax.grid(axis="x", visible=False); ax.set_ylabel("Value")
fig.savefig(f"{OUT}/Figure_3.pdf"); fig.savefig(f"{OUT}/Figure_3.png", dpi=300)
fig.savefig(f"{OUT}/Figure_3.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
plt.close(fig)

# ---------------------------------------------------------------- Figure 2: release map + counterfactuals
rng = np.random.default_rng(77)
pts = []
for i in range(1500):
    c = m.make_case(rng, "shift")
    o = m.p_da(c, rng)
    pts.append((o["rob"], c["conseq"], o["state"], o["acquired"]))
fig = plt.figure(figsize=(7.48, 3.3))
gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1, 1], left=0.07, right=0.985, top=0.86, bottom=0.15, wspace=0.42)
ax = fig.add_subplot(gs[0]); panel(ax, "a", "Counterfactual trajectories")
# one illustrative case: flowering, loam, moderately depleted
c = dict(taw=110.0, dr0=58.0, etc=np.full(m.H, 1.15 * 6.6), stake=m.STAKE * 1.5, cw=1.0)
rngc = np.random.default_rng(5)
pw = np.array([0.35, 0.3, 0.1, 0.05, 0.05, 0.05, 0.1, 0.1, 0.05, 0.05])
ens = (rngc.random((40, m.H)) < pw) * rngc.exponential(9.0, (40, m.H))
acols = ["#ec4647", "#f2a600", "#00b894", "#257de0", "#6a4ce2"]
for a in range(5):
    traj = np.zeros((40, m.H + 1)); traj[:, 0] = c["dr0"]
    dr = np.full(40, c["dr0"])
    for d in range(m.H):
        dr = dr - ens[:, d] - (m.IRR[a, d] if d < 3 else 0); dr = np.clip(dr, 0, None)
        ks = m.ks_of(dr, c["taw"]); dr = np.clip(dr + ks * c["etc"][d], 0, c["taw"])
        traj[:, d + 1] = dr
    sw = (c["taw"] - traj) / c["taw"]
    lo, med, hi = np.percentile(sw, [10, 50, 90], axis=0)
    ax.fill_between(range(m.H + 1), lo, hi, color=acols[a], alpha=0.13, lw=0)
    ax.plot(range(m.H + 1), med, color=acols[a], lw=1.6)
    off = {2: -0.022, 3: 0.022, 4: -0.004}.get(a, 0)
    ax.text(m.H + 0.15, med[-1] + off, m.ACTIONS[a].split(" ", 1)[0], color=acols[a], fontsize=6.4, va="center", fontweight="bold")
ax.axhline(1 - m.P_DEPL, color=MUTED, lw=0.8, ls=":"); ax.text(6.2, 1 - m.P_DEPL + 0.015, "stress threshold", fontsize=6, color=MUTED)
ax.set_xlabel("Days after decision"); ax.set_ylabel("Relative root-zone water"); ax.set_xlim(0, m.H + 1.3)
ax.text(0.02, 0.03, "A0 none, A1-A3 20/30/40 mm,\nA4 30 mm delayed 3 d; median,\n10-90% of 40 forecast members",
        transform=ax.transAxes, fontsize=5.8, color=MUTED)

ax = fig.add_subplot(gs[1]); panel(ax, "b", "Decision Assurance release map")
for st in ["ADVISE", "GUARDED", "CONDITIONAL", "EXPERT", "ABSTAIN"]:
    p = [(r, cq) for r, cq, s, _ in pts if s == st]
    if p:
        x, y = zip(*p)
        ax.scatter(x, y, s=7, color=STC[st], alpha=0.75, lw=0.25, edgecolor="white", label=STL[st])
cc = np.linspace(0, 1, 50); ax.plot(np.minimum(0.97, 0.70 + 0.22 * cc), cc, color=INK, lw=1.1, ls="--")
ax.text(0.71, 0.03, "release\nthreshold", fontsize=6, color=INK)
ax.set_xlabel("Decision robustness, P(regret <= tolerance)"); ax.set_ylabel("Consequence index")
ax.set_xlim(0.15, 1.01); ax.set_ylim(-0.02, 1.02)
ax.legend(frameon=True, framealpha=0.9, edgecolor="none", fontsize=5.4, loc="upper left", bbox_to_anchor=(0.0, 0.575), markerscale=1.6, handletextpad=0.2, borderaxespad=0.1)

ax = fig.add_subplot(gs[2]); panel(ax, "c", "Release states (P3)")
for j, sc in enumerate(["nominal", "shift"]):
    left = 0
    for st in ["ADVISE", "GUARDED", "CONDITIONAL", "EXPERT", "ABSTAIN"]:
        v = np.mean([r["da"]["states"].get(st, 0) for r in summ[sc]]) * 100
        ax.barh(j, v, left=left, color=STC[st], edgecolor="white", linewidth=1.2, height=0.55)
        if v > 6: ax.text(left + v / 2, j, f"{v:.0f}", ha="center", va="center", fontsize=6.4, color="white", fontweight="bold")
        left += v
    acq = ms(sc, "da", "acquire_rate", 100)[0]
    ax.text(0, j + 0.38, f"evidence acquired in {acq:.0f}% of cases", fontsize=6, color=MUTED)
ax.set_yticks([0, 1]); ax.set_yticklabels(["Nominal", "Shift"]); ax.set_xlabel("Share of decisions (%)")
ax.set_xlim(0, 100); ax.set_ylim(-0.5, 1.75); ax.grid(False)
fig.savefig(f"{OUT}/Figure_2.pdf"); fig.savefig(f"{OUT}/Figure_2.png", dpi=300)
fig.savefig(f"{OUT}/Figure_2.tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
plt.close(fig)

# ---------------------------------------------------------------- table
tab = {}
for sc in ["nominal", "shift"]:
    for k in pols:
        tab[f"{sc}|{k}"] = {f: ms(sc, k, f) for f in ["regret", "total_cost", "coverage", "harmful_rate",
                                                      "harmful_given_release", "harmful_small", "harmful_large",
                                                      "harmful_highC", "water", "drain", "acquire_rate"]}
json.dump(tab, open("table_results.json", "w"), indent=1)
print("ok")
