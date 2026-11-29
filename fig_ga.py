"""Graphical abstract (13 x 5 aspect; Elsevier minimum 1328 x 531 px)."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = sys.argv[1]
plt.rcParams.update({"font.family": "DejaVu Sans"})
INK, MUTED = "#191919", "#555555"
BLUE, ORANGE, AQUA, VIOLET, RED, GREEN, YELLOW = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#ec4647", "#008a17", "#f2a600"
t = json.load(open("table_results.json"))

fig = plt.figure(figsize=(13.0, 5.0))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13); ax.set_ylim(0, 5); ax.axis("off")


def rbox(x, y, w, h, ec, fc="white", lw=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=lw))


def arr(p, q, c=MUTED):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=22, color=c, lw=2.4))


ax.text(6.5, 4.82, "Evidence-governed scientific agency: when should agricultural AI advise, ask, escalate or abstain?",
        ha="center", va="top", fontsize=15, fontweight="bold", color=INK)

# panel 1
rbox(0.15, 0.35, 3.0, 3.95, BLUE, "#eef5fd")
ax.text(1.65, 4.12, "Fragmented evidence", ha="center", va="top", fontsize=12.5, fontweight="bold", color=INK)
items = [("Satellite stress", "cloud gaps"), ("Soil sensor", "drift, dropout"), ("Forecast ensemble", "biased under shift"),
         ("Process model", "outside calibrated domain"), ("Soil map", "misclassified"), ("Farmer knowledge", "on request")]
for i, (a, b) in enumerate(items):
    y = 3.55 - i * 0.5
    ax.plot(0.42, y - 0.02, "o", ms=8, color=BLUE)
    ax.text(0.62, y, a, fontsize=10.5, color=INK, va="center", fontweight="bold")
    ax.text(0.62, y - 0.22, b, fontsize=9, color=MUTED, va="center")
arr((3.2, 2.3), (3.6, 2.3), BLUE)

# panel 2
rbox(3.65, 0.35, 3.75, 3.95, VIOLET, "#f4f1fd")
ax.text(5.52, 4.12, "SciMAI + Decision Assurance", ha="center", va="top", fontsize=12.5, fontweight="bold", color=INK)
for i, s in enumerate(["Canonical farm-field-season state", "Acquire missing evidence actively",
                       "Counterfactual simulation of A0...An", "Check validity, applicability, conflict,",
                       "uncertainty, provenance, consequence"]):
    ax.text(3.88, 3.55 - i * 0.36, ("• " if i != 4 else "   ") + s, fontsize=10, color=INK, va="center")
states = [("ADVISE", GREEN), ("CONDITION", AQUA), ("ACQUIRE", BLUE), ("EXPERT", VIOLET), ("ABSTAIN", RED)]
for i, (s, c) in enumerate(states):
    x = 3.82 + i * 0.715
    rbox(x, 0.62, 0.64, 0.5, c, lw=2)
    ax.text(x + 0.32, 0.87, s, ha="center", va="center", fontsize=7.0, fontweight="bold", color=INK)
ax.text(5.52, 1.42, "Release threshold rises with consequence", ha="center", fontsize=9.5, style="italic", color=MUTED)
arr((7.45, 2.3), (7.85, 2.3), VIOLET)

# panel 3: results
rbox(7.9, 0.35, 4.95, 3.95, GREEN, "#f3f8f3")
ax.text(10.37, 4.12, "In-silico test: 40,000 irrigation decisions", ha="center", va="top", fontsize=12.5,
        fontweight="bold", color=INK)
sub = fig.add_axes([0.655, 0.20, 0.155, 0.53])
pols = [("rule", "Rule", BLUE), ("pipeline", "Pipeline", ORANGE), ("confgate", "Conf.-\ngated", AQUA), ("da", "DA", VIOLET)]
vals = [t[f"shift|{k}"]["harmful_rate"][0] * 100 for k, _, _ in pols]
sub.bar(range(4), vals, color=[c for _, _, c in pols], width=0.68, edgecolor="white")
for i, v in enumerate(vals):
    sub.text(i, v + 0.5, f"{v:.1f}", ha="center", fontsize=9.5, fontweight="bold", color=INK)
sub.set_xticks(range(4)); sub.set_xticklabels([l for _, l, _ in pols], fontsize=8.5)
sub.set_ylabel("Harmful advice per 100\ndecisions (distribution shift)", fontsize=8.5)
sub.spines[["top", "right"]].set_visible(False); sub.tick_params(labelsize=8.5); sub.set_ylim(0, 27)
sub.patch.set_alpha(0)
cg, da = t["shift|confgate"], t["shift|da"]
facts = [(f"−{(1 - da['harmful_rate'][0] / cg['harmful_rate'][0]) * 100:.0f}%", "harmful advice vs\nconfidence gating"),
         (f"−{(1 - da['harmful_highC'][0] / cg['harmful_highC'][0]) * 100:.0f}%", "harm in high-\nconsequence cases"),
         (f"−{(1 - da['drain'][0] / cg['drain'][0]) * 100:.0f}%", "drainage"),
         (f"+{da['total_cost'][0] - cg['total_cost'][0]:.1f} $/ha", "evidence and\nexpert cost")]
for i, (big, small) in enumerate(facts):
    y = 3.45 - i * 0.76
    ax.text(10.75, y, big, fontsize=14, fontweight="bold", color=VIOLET if i < 3 else MUTED, va="center")
    ax.text(10.75, y - 0.36, small, fontsize=8.6, color=MUTED, va="center", linespacing=1.0)
ax.text(6.5, 0.1, "Stylised, reproducible simulation; not field validation. Wise systems balance economic, environmental and equity outcomes.",
        ha="center", fontsize=9.2, color=MUTED, style="italic")
for ext in ("pdf", "png", "tif"):
    kw = {"dpi": 300} if ext != "pdf" else {}
    if ext == "tif": kw["pil_kwargs"] = {"compression": "tiff_lzw"}
    fig.savefig(f"{OUT}/Graphical_Abstract.{ext}", **kw)
