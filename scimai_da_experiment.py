"""
SciMAI Decision Assurance: reproducible in-silico experiment
=============================================================
Stylised irrigation-advisory test bed used in the short communication
"Evidence-governed scientific agency for wise agricultural systems".

A daily root-zone soil-water balance (FAO-56 style single bucket) acts as the
mechanistic counterfactual service. Each decision case is a farmer-field-day
with a hidden true state (root-zone depletion, soil water-holding capacity,
future weather). Advisory policies only see imperfect evidence streams:
soil-moisture sensor (dropout, drift), satellite canopy-stress index (cloud
gaps), a process-model state estimate (with a machine-readable domain-of-
applicability flag), an ensemble weather forecast, a soil map (misclassification),
and - on request - a farmer report or an expert review.

Policies compared
  P0 Rule      : threshold rule on sensor (model if sensor missing); always released
  P1 Pipeline  : fixed predict-then-optimise pipeline, naive evidence averaging,
                 ensemble-mean forecast; always released
  P2 ConfGate  : P1 + Gaussian posterior + counterfactual ensemble; release when
                 confidence >= tau, otherwise expert review (uncertainty-only gating)
  P3 DA        : SciMAI Decision Assurance - validity (outlier QC), applicability
                 (model-domain + soil-map mixture), consistency, uncertainty,
                 consequence-scaled release thresholds, active evidence acquisition,
                 conditional advice, expert escalation, abstention.

All numbers are synthetic and serve to test the logic of the framework, not to
estimate field performance. Run: python scimai_da_experiment.py  (numpy only)
"""
import json
import numpy as np

H = 10                       # decision horizon (days)
ACTIONS = ["A0 none", "A1 20 mm", "A2 30 mm", "A3 40 mm", "A4 30 mm, day 3"]
IRR = np.array([[0, 0, 0], [20, 0, 0], [30, 0, 0], [40, 0, 0], [0, 0, 30]], float)  # mm on days 0-2
P_DEPL = 0.5                 # FAO-56 depletion fraction p
SOILS = np.array([70.0, 110.0, 150.0])   # total available water, mm (sandy, loam, clay-loam)
STAGES = {"veg": (0.80, 0.5), "flower": (1.15, 1.5), "fill": (0.95, 1.0)}  # Kc, yield sensitivity
STAKE = 260.0                # crop value at stake in the window, $/ha (x stage sensitivity)
C_DRAIN = 1.5                # drainage externality ($/mm; nutrient-leaching proxy)
HARM = 25.0                  # regret above which released advice is counted as harmful ($/ha)
C_ACQ, C_EXPERT = 2.0, 15.0  # cost of farmer report / expert review ($/ha-equivalent)
N_SAMP = 240                 # Monte-Carlo samples for counterfactual evaluation

SCEN = {
    "nominal": dict(et0=(6.0, 0.8), p_sensor=0.90, p_fault=0.10, p_sat=0.70,
                    p_ood=0.10, p_soilerr=0.12, fc_bias=0.0),
    "shift":   dict(et0=(7.6, 1.0), p_sensor=0.80, p_fault=0.25, p_sat=0.45,
                    p_ood=0.45, p_soilerr=0.25, fc_bias=0.6),
}


# ---------------------------------------------------------------- mechanics
def simulate(dr0, taw, rain, etc, irr):
    """Vectorised bucket model. dr0, taw: (...,) ; rain, etc: (..., H); irr: (A,3).
    Returns relative transpiration deficit, drainage (mm), water applied (mm) with
    shape (A, ...)."""
    A = irr.shape[0]
    shp = (A,) + np.shape(dr0)
    dr = np.broadcast_to(dr0, shp).astype(float).copy()
    taw = np.broadcast_to(taw, shp)
    raw = P_DEPL * taw
    eta = np.zeros(shp); etc_sum = np.zeros(shp); drain = np.zeros(shp)
    for d in range(H):
        add = rain[..., d] + (irr[:, d].reshape((A,) + (1,) * len(np.shape(dr0))) if d < 3 else 0.0)
        dr = dr - add
        ex = np.clip(-dr, 0, None); drain += ex; dr = np.clip(dr, 0, None)
        ks = np.where(dr <= raw, 1.0, np.clip((taw - dr) / ((1 - P_DEPL) * taw), 0, 1))
        e = ks * etc[..., d]
        eta += e; etc_sum += etc[..., d]
        dr = np.clip(dr + e, 0, taw)
    deficit = 1 - eta / etc_sum
    water = np.broadcast_to(irr.sum(1).reshape((A,) + (1,) * len(np.shape(dr0))), shp)
    return deficit, drain, water


def value(deficit, drain, water, stake, cw):
    return -(stake * deficit) - cw * water - C_DRAIN * drain


def ks_of(dr, taw):
    raw = P_DEPL * taw
    return np.where(dr <= raw, 1.0, np.clip((taw - dr) / ((1 - P_DEPL) * taw), 0, 1))


# ---------------------------------------------------------------- case generator
def make_case(rng, sc):
    s = SCEN[sc]
    soil_i = rng.integers(3); taw = SOILS[soil_i]
    stage = rng.choice(list(STAGES)); kc, sens = STAGES[stage]
    smallholder = rng.random() < 0.6
    scarce = rng.random() < 0.4
    cw = 2.5 if scarce else 1.0                      # $/mm/ha water cost
    dr0 = rng.uniform(0.05, 0.85) * taw
    et0 = np.clip(rng.normal(*s["et0"], size=H), 3, 11)
    etc = kc * et0
    # calibrated ensemble: truth exchangeable with members (biased under shift)
    pw = rng.beta(1.2, 6.0, size=H)
    ens_wet = rng.random((20, H)) < pw
    ens = ens_wet * rng.exponential(9.0, (20, H))
    pw_t = np.clip(pw * (1 - s["fc_bias"]) + 0.0, 0, 1)        # forecast over-predicts rain under shift
    rain = (rng.random(H) < pw_t) * rng.exponential(9.0, H)
    # evidence
    ev = {}
    if rng.random() < s["p_sensor"]:
        fault = rng.random() < s["p_fault"]
        bias = rng.choice([-1, 1]) * rng.uniform(25, 45) if fault else 0.0
        ev["sensor"] = dr0 + bias + rng.normal(0, 10.0)
    ood = rng.random() < s["p_ood"]
    mb = rng.choice([-1, 1]) * rng.uniform(20, 40) if ood else 0.0
    ev["model"] = dr0 + mb + rng.normal(0, 20.0 if ood else 12.0)
    ev["model_ood"] = ood
    if rng.random() < s["p_sat"]:
        ev["sat"] = float(np.clip(ks_of(dr0, taw) + rng.normal(0, 0.08), 0, 1.2))
    soil_map = soil_i if rng.random() > s["p_soilerr"] else int(np.clip(soil_i + rng.choice([-1, 1]), 0, 2))
    ev["soil_map"] = soil_map
    ev["farmer"] = dr0 + rng.normal(0, 14.0)          # only revealed if acquired
    ev["expert"] = dr0 + rng.normal(0, 5.0)
    farmer_default = 2 if (dr0 + rng.normal(0, 22)) > 0.5 * taw else 0
    conseq = np.clip(0.30 * (sens / 1.5) + 0.30 * scarce + 0.40 * smallholder, 0, 1)
    return dict(taw=taw, soil_i=soil_i, dr0=dr0, etc=etc, rain=rain, ens=ens,
                stake=STAKE * sens, cw=cw, small=smallholder, scarce=scarce,
                conseq=conseq, ev=ev, farmer_default=farmer_default, stage=stage)


def truth_values(c):
    d, dr, w = simulate(np.array(c["dr0"]), np.array(c["taw"]), c["rain"][None, :][0], c["etc"], IRR)
    v = value(d, dr, w, c["stake"], c["cw"])
    # conditional rule: A4 unless >=10 mm rain on days 0-1, then A0
    vc = v[0] if c["rain"][:2].sum() >= 10 else v[4]
    return v, vc, dict(water=w, drain=dr)


# ---------------------------------------------------------------- inference helpers
def samples_eval(rng, dr_mu, dr_sd, taw_probs, c, n=N_SAMP):
    taws = SOILS[rng.choice(3, size=n, p=taw_probs)]
    drs = np.clip(rng.normal(dr_mu, dr_sd, n), 0, None)
    drs = np.minimum(drs, taws)
    m = rng.integers(0, c["ens"].shape[0], n)
    rain = c["ens"][m]
    etc = np.broadcast_to(c["etc"], (n, H))
    d, dr, w = simulate(drs, taws, rain, etc, IRR)
    v = value(d, dr, w, c["stake"], c["cw"])            # (A, n)
    cond = np.where(rain[:, :2].sum(1) >= 10, v[0], v[4])
    return v, cond


def sat_estimate(ksobs, taw):
    """invert canopy stress index to depletion; uninformative when unstressed"""
    if ksobs >= 0.97:
        return None
    return taw - ksobs * (1 - P_DEPL) * taw


# ---------------------------------------------------------------- policies
def p_rule(c):
    ev = c["ev"]; taw_m = SOILS[ev["soil_map"]]
    est = ev.get("sensor", ev["model"])
    return dict(state="ADVISE", action=2 if est > 0.5 * taw_m else 0)


def p_pipeline(c):
    ev = c["ev"]; taw_m = SOILS[ev["soil_map"]]
    srcs = [ev["model"]] + ([ev["sensor"]] if "sensor" in ev else [])
    if "sat" in ev:
        s = sat_estimate(ev["sat"], taw_m)
        if s is not None: srcs.append(s)
    est = float(np.clip(np.mean(srcs), 0, taw_m))
    rain = c["ens"].mean(0)
    d, dr, w = simulate(np.array(est), np.array(taw_m), rain, c["etc"], IRR)
    v = value(d, dr, w, c["stake"], c["cw"])
    return dict(state="ADVISE", action=int(np.argmax(v)))


def p_confgate(c, rng, tau=0.75, tol=15.0):
    ev = c["ev"]; taw_m = SOILS[ev["soil_map"]]
    mus, sds = [ev["model"]], [12.0]
    if "sensor" in ev: mus.append(ev["sensor"]); sds.append(10.0)
    if "sat" in ev:
        s = sat_estimate(ev["sat"], taw_m)
        if s is not None: mus.append(s); sds.append(12.0)
    w = 1 / np.square(sds); mu = float(np.sum(w * mus) / w.sum()); sd = float(np.sqrt(1 / w.sum()))
    p = np.zeros(3); p[ev["soil_map"]] = 1
    v, _ = samples_eval(rng, mu, sd, p, c)
    ev_ = v.mean(1); a = int(np.argmax(ev_))
    conf = float(np.mean(v.max(0) - v[a] <= tol))
    if conf >= tau:
        return dict(state="ADVISE", action=a, conf=conf)
    return dict(state="EXPERT", action=None, conf=conf)


def p_da(c, rng, strict=1.0, return_trace=False):
    ev = c["ev"]; C = c["conseq"]
    # applicability: soil-map mixture and model domain card
    p = np.full(3, 0.0); p[ev["soil_map"]] = 0.8
    for j in (ev["soil_map"] - 1, ev["soil_map"] + 1):
        if 0 <= j <= 2: p[j] = 0.1
    p = p / p.sum(); taw_m = float(np.dot(p, SOILS))
    srcs = {"model": (ev["model"], 35.0 if ev["model_ood"] else 12.0)}
    if "sensor" in ev: srcs["sensor"] = (ev["sensor"], 10.0)
    if "sat" in ev:
        s = sat_estimate(ev["sat"], SOILS[ev["soil_map"]])
        if s is not None: srcs["sat"] = (s, 14.0)
    acquired, trace = False, []

    def fuse(srcs):
        # validity: leave-one-out outlier test (robust QC)
        keys = list(srcs); valid = dict(srcs); flagged = []
        if len(keys) >= 3:
            z = {}
            for k in keys:
                others = [srcs[j] for j in keys if j != k]
                w = np.array([1 / o[1] ** 2 for o in others]); m = np.sum(w * [o[0] for o in others]) / w.sum()
                s_ = np.sqrt(1 / w.sum() + srcs[k][1] ** 2)
                z[k] = abs(srcs[k][0] - m) / s_
            worst = max(z, key=z.get)
            if z[worst] > 2.5:                      # remove only the single most inconsistent source
                flagged.append(worst); valid.pop(worst)
        mus = np.array([v[0] for v in valid.values()]); sds = np.array([v[1] for v in valid.values()])
        w = 1 / sds ** 2; mu = float(np.sum(w * mus) / w.sum()); sd = float(np.sqrt(1 / w.sum()))
        chi = float(np.sum(((mus - mu) / sds) ** 2) / max(len(mus) - 1, 1))
        return mu, sd, chi, flagged, len(valid)

    for it in range(2):
        mu, sd, chi, flagged, nvalid = fuse(srcs)
        v, cond = samples_eval(rng, mu, sd, p, c)
        a = int(np.argmax(v.mean(1)))
        tol = 15.0 * (1 - 0.5 * C)
        r_need = min(0.97, (0.70 + 0.22 * C) * strict)
        rob = float(np.mean(v.max(0) - v[a] <= tol))
        rob_c = float(np.mean(v.max(0) - cond <= tol))
        conflict = chi > 2.0 or len(flagged) > 0
        trace.append(dict(it=it, sd=sd, rob=rob, rob_c=rob_c, chi=chi, flagged=flagged))
        sufficient = nvalid >= 2 and sd < 0.12 * taw_m + 4
        if (not sufficient or rob < r_need) and not acquired:
            srcs["farmer"] = (ev["farmer"], 14.0); acquired = True
            continue
        break
    out = dict(acquired=acquired, rob=rob, conflict=conflict, trace=trace)
    if rob >= r_need and sufficient:
        out.update(state="GUARDED" if C > 0.6 else "ADVISE", action=a)
    elif rob_c >= r_need and sufficient and rob_c > rob:
        out.update(state="CONDITIONAL", action="cond")
    elif conflict or ev["model_ood"] or C > 0.5:
        out.update(state="EXPERT", action=None)
    else:
        out.update(state="ABSTAIN", action=None)
    return out


def expert_action(c, rng):
    p = np.zeros(3); p[c["soil_i"]] = 1
    v, _ = samples_eval(rng, c["ev"]["expert"], 5.0, p, c, n=160)
    return int(np.argmax(v.mean(1)))


# ---------------------------------------------------------------- evaluation
def run(seed, sc, n_cases=2500, sweep=False):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_cases):
        c = make_case(rng, sc)
        vt, vc, phys = truth_values(c)
        best = max(vt.max(), vc)
        res = {"rule": p_rule(c), "pipeline": p_pipeline(c),
               "confgate": p_confgate(c, rng), "da": p_da(c, rng)}
        r = dict(small=c["small"], conseq=c["conseq"], scarce=c["scarce"])
        for k, o in res.items():
            st = o["state"]; cost = 0.0
            if o.get("acquired"): cost += C_ACQ
            if st in ("ADVISE", "GUARDED"):
                a = o["action"]; val = vt[a]; released = True
                w, d = phys["water"][a], phys["drain"][a]
            elif st == "CONDITIONAL":
                val = vc; released = True
                cond0 = c["rain"][:2].sum() >= 10
                w = phys["water"][0 if cond0 else 4]; d = phys["drain"][0 if cond0 else 4]
            elif st == "EXPERT":
                a = expert_action(c, rng); val = vt[a]; released = False; cost += C_EXPERT
                w, d = phys["water"][a], phys["drain"][a]
            else:  # ABSTAIN -> farmer's own default practice
                a = c["farmer_default"]; val = vt[a]; released = False
                w, d = phys["water"][a], phys["drain"][a]
            reg = best - val
            r[k] = dict(state=st, regret=float(reg), cost=cost, released=released,
                        harmful=bool(released and reg > HARM), water=float(w), drain=float(d))
        if sweep:
            r["conf_sweep"] = {}
            for tau in [0.0, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.98]:
                o = p_confgate(c, rng, tau=tau)
                if o["state"] == "ADVISE":
                    r["conf_sweep"][tau] = float(best - vt[o["action"]])
                else:
                    r["conf_sweep"][tau] = None
            r["da_sweep"] = {}
            for s_ in [0.6, 0.8, 0.9, 1.0, 1.05, 1.1, 1.15]:
                o = p_da(c, rng, strict=s_)
                if o["state"] in ("ADVISE", "GUARDED"):
                    r["da_sweep"][s_] = float(best - vt[o["action"]])
                elif o["state"] == "CONDITIONAL":
                    r["da_sweep"][s_] = float(best - vc)
                else:
                    r["da_sweep"][s_] = None
        rows.append(r)
    return rows


POL = ["rule", "pipeline", "confgate", "da"]


def summarise(rows):
    out = {}
    for k in POL:
        reg = np.array([r[k]["regret"] for r in rows]); cost = np.array([r[k]["cost"] for r in rows])
        rel = np.array([r[k]["released"] for r in rows]); harm = np.array([r[k]["harmful"] for r in rows])
        small = np.array([r["small"] for r in rows]); hi = np.array([r["conseq"] > 0.6 for r in rows])
        st = [r[k]["state"] for r in rows]
        out[k] = dict(
            regret=float(reg.mean()), total_cost=float((reg + cost).mean()),
            coverage=float(rel.mean()),
            harmful_rate=float(harm.mean()),
            harmful_given_release=float(harm[rel].mean()) if rel.any() else 0.0,
            harmful_small=float(harm[small].mean()), harmful_large=float(harm[~small].mean()),
            harmful_highC=float(harm[hi].mean()),
            water=float(np.mean([r[k]["water"] for r in rows])),
            drain=float(np.mean([r[k]["drain"] for r in rows])),
            states={s: st.count(s) / len(st) for s in sorted(set(st))},
            acquire_rate=float(np.mean([r[k]["cost"] in (C_ACQ, C_ACQ + C_EXPERT) for r in rows])),
        )
    return out


if __name__ == "__main__":
    import sys, pickle
    seeds = range(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
    allres = {}
    for sc in SCEN:
        reps = []
        for sd in seeds:
            rows = run(1000 + sd + (0 if sc == "nominal" else 500), sc, sweep=(sd < 2))
            reps.append(rows)
            print(sc, sd, "done", flush=True)
        allres[sc] = reps
    with open("results_raw.pkl", "wb") as f:
        pickle.dump(allres, f)
    summ = {sc: [summarise(r) for r in allres[sc]] for sc in allres}
    with open("results_summary.json", "w") as f:
        json.dump(summ, f, indent=1)
