"""Fig. 1 (conceptual) and graphical abstract for the SciMAI short communication."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
INK, MUTED = "#191919", "#555555"
BLUE, ORANGE, AQUA, VIOLET, RED, GREEN, YELLOW = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#ec4647", "#008a17", "#f2a600"


def box(ax, x, y, w, h, fc, ec, title=None, lines=(), tsize=8.5, lsize=7.2, alpha=1, bold=True, align="left"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                                fc=fc, ec=ec, lw=1.0, alpha=alpha))
    ty = y + h - 0.022
    if title:
        ax.text(x + (0.012 if align == "left" else w / 2), ty, title, ha=align, va="top",
                fontsize=tsize, fontweight="bold" if bold else "normal", color=INK)
        ty -= 0.032
    for ln in lines:
        ax.text(x + (0.014 if align == "left" else w / 2), ty, ln, ha=align, va="top", fontsize=lsize, color=MUTED)
        ty -= 0.0245


def arrow(ax, p, q, color=MUTED, lw=1.3, style="-|>", rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=10, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls))


def figure1(path):
    fig = plt.figure(figsize=(7.48, 5.3))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.99, "Evidence-governed scientific agency as a subsystem of a wise agricultural system",
            ha="center", va="top", fontsize=9.2, fontweight="bold", color=INK)
    TOP, BOT = 0.865, 0.415
    H_ = TOP - BOT
    box(ax, 0.012, BOT, 0.19, H_, "#eef5fd", BLUE, "Evidence streams", [
        "Earth observation", "In-situ soil-water sensors", "Weather forecast ensembles",
        "Soil maps and terrain", "Process models (APSIM NG)", "Farmer observations and",
        "   local knowledge", "Curated scientific knowledge", "",
        "Every evidence object keeps", "time, spatial support, QC,", "uncertainty, provenance and",
        "domain of applicability"], tsize=7.4, lsize=6.2)
    box(ax, 0.222, BOT, 0.245, H_, "#f4f1fd", VIOLET, "Scientific orchestration", [], tsize=7.4)
    steps = ["1  Canonical farmer-field-season state", "2  Identify missing decision evidence",
             "3  Acquire evidence (sensor, EO, farmer)", "4  Generate feasible actions A0...An",
             "5  Counterfactual simulation", "6  Reconcile scale, timing, conflict"]
    for i, st in enumerate(steps):
        y = TOP - 0.065 - i * 0.064
        ax.add_patch(FancyBboxPatch((0.232, y - 0.042), 0.225, 0.046, boxstyle="round,pad=0.002,rounding_size=0.008",
                                    fc="white", ec="#b9aef0", lw=0.8))
        ax.text(0.240, y - 0.019, st, va="center", fontsize=6.2, color=INK)
        if i < len(steps) - 1:
            arrow(ax, (0.345, y - 0.043), (0.345, y - 0.060), color=VIOLET, lw=0.8)
    box(ax, 0.487, BOT, 0.245, H_, "#fff6e8", YELLOW, "Decision Assurance", [], tsize=7.4)
    dims = [("Validity", "technical quality control"), ("Applicability", "field, season, model"),
            ("Consistency", "agreement across sources"), ("Uncertainty", "state, forecast, model"),
            ("Provenance", "traceable sources"), ("Consequence", "harm, reversibility,"),
            ("", "who bears the loss")]
    for i, (a, b) in enumerate(dims):
        y = TOP - 0.075 - i * 0.035
        ax.text(0.497, y, a, fontsize=6.3, fontweight="bold", color=INK, va="top")
        ax.text(0.592, y, b, fontsize=6.2, color=MUTED, va="top")
    ax.text(0.497, BOT + 0.075, "Evaluates the whole evidence bundle;", fontsize=6.2, color=MUTED)
    ax.text(0.497, BOT + 0.045, "required robustness rises with", fontsize=6.2, color=MUTED)
    ax.text(0.497, BOT + 0.015, "consequence (not a confidence score)", fontsize=6.2, color=MUTED)
    resp = [("ADVISE (± GUARDRAILS)", GREEN), ("CONDITIONAL ADVICE", AQUA), ("ACQUIRE EVIDENCE", BLUE),
            ("EXPERT REVIEW", VIOLET), ("ABSTAIN (farmer decides)", RED)]
    ax.text(0.871, TOP - 0.01, "Governed response", ha="center", va="top", fontsize=7.4, fontweight="bold", color=INK)
    for i, (t, c) in enumerate(resp):
        y = TOP - 0.09 - i * 0.075
        ax.add_patch(FancyBboxPatch((0.758, y - 0.026), 0.226, 0.052, boxstyle="round,pad=0.003,rounding_size=0.01",
                                    fc="white", ec=c, lw=1.6))
        ax.text(0.871, y, t, ha="center", va="center", fontsize=6.0, color=INK, fontweight="bold")
    mid = (TOP + BOT) / 2
    arrow(ax, (0.204, mid), (0.220, mid), color=BLUE)
    arrow(ax, (0.469, mid), (0.485, mid), color=VIOLET)
    arrow(ax, (0.734, mid), (0.756, mid), color="#b07800")
    arrow(ax, (0.871, TOP + 0.005), (0.345, TOP + 0.005), color=BLUE, rad=0.22, ls="--", lw=1.0)
    ax.text(0.60, 0.900, "acquired evidence re-enters the cycle", fontsize=6.3, color=BLUE, ha="center",
            bbox=dict(fc="white", ec="none", pad=0.5))
    FB = 0.325
    box(ax, 0.012, 0.06, 0.455, FB - 0.06, "#f3f8f3", GREEN, "Farm and landscape system", [
        "Water, soil, crop, weather and people interact across scales",
        "Farmers and advisers keep authority over the final action",
        "Expert dispositions and outcomes return as structured evidence",
        "Model, threshold and knowledge updates are versioned"], tsize=7.4, lsize=6.3)
    pil = [("Economic\nviability", "regret, input\ncost", ORANGE),
           ("Environmental\nsustainability", "water use,\ndrainage", AQUA),
           ("Social justice\nand equity", "who bears errors,\nautonomy", VIOLET)]
    ax.text(0.735, 0.285, "Outcome pillars", ha="center", va="top", fontsize=7.4, fontweight="bold", color=INK)
    for i, (t, sub, c) in enumerate(pil):
        x = 0.49 + i * 0.167
        ax.add_patch(FancyBboxPatch((x, 0.07), 0.155, 0.17, boxstyle="round,pad=0.003,rounding_size=0.012",
                                    fc="white", ec=c, lw=1.6))
        ax.text(x + 0.0775, 0.222, t, ha="center", va="top", fontsize=6.5, fontweight="bold", color=INK)
        ax.text(x + 0.0775, 0.145, sub, ha="center", va="top", fontsize=6.1, color=MUTED)
    arrow(ax, (0.871, BOT - 0.005), (0.40, FB + 0.003), color=GREEN, rad=-0.12)
    ax.text(0.70, 0.385, "released, conditioned or withheld action", fontsize=6.3, color=GREEN, ha="center",
            bbox=dict(fc="white", ec="none", pad=0.5))
    arrow(ax, (0.469, 0.16), (0.488, 0.16), color=MUTED)
    arrow(ax, (0.10, FB + 0.003), (0.10, BOT - 0.003), color=GREEN, lw=1.0)
    ax.text(0.5, 0.022, "Evidentiary burden increases with autonomy and with the consequence of an erroneous action",
            ha="center", fontsize=6.8, style="italic", color=MUTED)
    fig.savefig(path + ".pdf"); fig.savefig(path + ".tif", dpi=600, pil_kwargs={"compression": "tiff_lzw"})
    fig.savefig(path + ".png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    import sys
    figure1(sys.argv[1] if len(sys.argv) > 1 else "Figure_1")
