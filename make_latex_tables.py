"""Turns your result CSVs into LaTeX tables (booktabs) so you can \\input them in Overleaf. No numbers are typed by hand.
Run in the folder that holds the CSVs:   python make_latex_tables.py     ->  tables/*.tex"""
import os
import pandas as pd

os.makedirs("tables", exist_ok=True)
ORDER = ["train", "unseen", "extreme"]; CTL = ["PID", "PID+SPNN", "LQG", "LQG+SPNN"]
esc = lambda s: str(s).replace("\\", "").replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")

def write(name, header, rows, colfmt, caption, label):
    lines = ["\\begin{table}[htbp]", "\\centering", "\\small", f"\\begin{{tabular}}{{{colfmt}}}", "\\toprule",
             " & ".join(esc(h) for h in header) + " \\\\", "\\midrule"]
    last = None
    for r in rows:
        if last is not None and r[0] != last: lines.append("\\midrule")
        last = r[0]; lines.append(" & ".join(esc(c) for c in r) + " \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", f"\\caption{{{caption}}}", f"\\label{{{label}}}", "\\end{table}"]
    open(f"tables/{name}.tex", "w", encoding="utf-8").write("\n".join(lines) + "\n"); print("wrote", f"tables/{name}.tex")

# ---- Table 1: mean RMSE and failure rate per scenario and controller ----
S = pd.read_csv("stress_summary.csv"); F = pd.read_csv("failure_rates.csv")
M = S.merge(F, on=["scenario", "controller"], suffixes=("", "_f"))
rows = []
for sc in ORDER:
    for c in CTL:
        r = M[(M.scenario == sc) & (M.controller == c)]
        if len(r): r = r.iloc[0]; rows.append([sc, c, f"{r['RMSE (m) mean']:.3f}", f"{r['RMSE (m) p95']:.3f}", f"{r['failure rate (%)_f' if 'failure rate (%)_f' in r else 'failure rate (%)']:.2f}", f"{r['95% CI low']:.2f}--{r['95% CI high']:.2f}"])
write("tab_rmse_failures", ["Scenario", "Controller", "Mean RMSE (m)", "95th pct RMSE (m)", "Failures (%)", "95\\% CI (\\%)"], rows, "llrrrr",
      "Tracking error and failure rate (3000 runs per scenario type). A run fails if its RMSE exceeds 1~m or its gust recovery exceeds 3~s.", "tab:rmse_failures")

# ---- Table 2: effect sizes (RMSE) ----
E = pd.read_csv("effect_sizes.csv"); E = E[E.metric == "RMSE (m)"]; rows = []
for sc in ORDER:
    for _, r in E[E.scenario == sc].iterrows():
        rows.append([sc, f"{r['subject']} vs {r['vs']}", f"{100*r['median diff']:.2f}", f"{100*r['median 95% CI low']:.2f} to {100*r['median 95% CI high']:.2f}",
                     f"{r['subject better in (%)']:.1f}", f"{r['mean change (%)']:.1f}"])
write("tab_effect_sizes", ["Scenario", "Comparison", "Median RMSE change (cm)", "95\\% CI (cm)", "Better in (\\% of runs)", "Mean change (\\%)"], rows, "llrrrr",
      "Paired effect sizes for tracking RMSE (negative = the first controller is better).", "tab:effect_sizes")

# ---- Tables 3/4: ablation ----
for base in ["PID", "LQG"]:
    f = f"ablation_basis_{base}.csv"
    if not os.path.exists(f): print("skipped (missing):", f); continue
    A = pd.read_csv(f); rows = []
    for v in A.variant.unique():
        a = A[A.variant == v].set_index("scenario")
        rows.append([v, f"{a.loc['train','RMSE (m)']:.3f}", f"{a.loc['unseen','RMSE (m)']:.3f}", f"{a.loc['extreme','RMSE (m)']:.3f}",
                     f"{a.loc['extreme','failures (%)']:.1f}", f"{a.loc['extreme','control rate']:.2f}"])
    write(f"tab_ablation_{base}", ["Variant", "RMSE train (m)", "RMSE unseen (m)", "RMSE extreme (m)", "Failures extreme (\\%)", "Control rate (extreme)"], rows, "lrrrrr",
          f"Ablation of the compensator basis on a {base} base controller (200 fresh runs per scenario; each variant uses its own best adaptation rate).", f"tab:ablation_{base.lower()}")
