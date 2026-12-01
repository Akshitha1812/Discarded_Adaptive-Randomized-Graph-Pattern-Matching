from __future__ import annotations

import json
import statistics
from pathlib import Path
import matplotlib.pyplot as plt

ROOT = Path("experiments")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def pareto(rows):
    # A configuration is represented by factor/parameter value using mean recall and mean candidates/runtime.
    points=[]
    grouped={}
    for r in rows:
        key=(r["factor"],r["parameter_value"]); grouped.setdefault(key,[]).append(r)
    for key,group in grouped.items():
        recall=statistics.fmean(r["recall"] for r in group)
        runtime=statistics.fmean(r["time_sec"] for r in group)
        candidates=statistics.fmean(r["candidates_examined"] for r in group)
        points.append({"factor":key[0],"parameter_value":key[1],"recall":recall,"runtime":runtime,"candidates":candidates})
    for p in points:
        p["pareto_candidates"] = not any(q is not p and q["recall"]>=p["recall"]-1e-12 and q["candidates"]<=p["candidates"]+1e-9 for q in points)
        p["pareto_runtime"] = not any(q is not p and q["recall"]>=p["recall"]-1e-12 and q["runtime"]<=p["runtime"]+1e-12 for q in points)
    return points


def plot_sweep(raw, out):
    out.mkdir(parents=True,exist_ok=True)
    factors=["alpha","role_sample_exponent","role_sample_multiplier","trials"]
    metrics=[("recall","recall","Recall"),("time_sec","runtime","Runtime (s)"),("candidates_examined","candidates","Candidates examined")]
    for factor in factors:
        grouped={}
        for r in raw:
            if r["factor"]==factor: grouped.setdefault(r["parameter_value"],[]).append(r)
        vals=sorted(grouped)
        for metric,key,label in metrics:
            means=[statistics.fmean(r[metric] for r in grouped[v]) for v in vals]
            fig,ax=plt.subplots(figsize=(7,4.5));ax.plot(vals,means,marker="o")
            ax.set_xlabel(factor.replace("_"," "));ax.set_ylabel(label);ax.grid(True,alpha=.25)
            fig.tight_layout();fig.savefig(out/f"{factor}_vs_{key}.png",dpi=160);plt.close(fig)
    points=pareto(raw)
    fig,ax=plt.subplots(figsize=(8,5))
    for p in points:
        ax.scatter(p["candidates"],p["recall"],label=f'{p["factor"]}={p["parameter_value"]}')
        ax.annotate(f'{p["factor"][:2]}={p["parameter_value"]}',(p["candidates"],p["recall"]),fontsize=7)
    ax.set_xlabel("Candidates examined");ax.set_ylabel("Recall");ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(out/"cost_quality_candidates_recall.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5))
    for p in points:
        ax.scatter(p["runtime"],p["recall"])
        ax.annotate(f'{p["factor"][:2]}={p["parameter_value"]}',(p["runtime"],p["recall"]),fontsize=7)
    ax.set_xlabel("Runtime (s)");ax.set_ylabel("Recall");ax.grid(True,alpha=.25);fig.tight_layout();fig.savefig(out/"cost_quality_runtime_recall.png",dpi=160);plt.close(fig)
    (out/"pareto_analysis.json").write_text(json.dumps(points,indent=2),encoding="utf-8")


def n200_table(n200):
    grouped={}
    for r in n200:
        key=(r["graph_model"],r["edge_probability"],r["label_profile"])
        grouped.setdefault(key,{}).setdefault(r["method"],[]).append(r)
    rows=[]
    for key,methods in sorted(grouped.items(),key=lambda x:str(x[0])):
        row={"graph_model":key[0],"density":key[1],"label_profile":key[2]}
        for method,vals in methods.items():
            for metric in ("recall","planted_recall","time_sec","candidates_examined"):
                vals2=[r[metric] for r in vals];row[f"{method}_{metric}_mean"]=statistics.fmean(vals2);row[f"{method}_{metric}_std"]=statistics.stdev(vals2) if len(vals2)>1 else 0.0
        a=methods.get("adaptive_randomized_original",[]); c=methods.get("randomized_color_coding",[])
        if a and c:
            ar=statistics.fmean(r["recall"] for r in a);cr=statistics.fmean(r["recall"] for r in c)
            at=statistics.fmean(r["time_sec"] for r in a);ct=statistics.fmean(r["time_sec"] for r in c)
            ac=statistics.fmean(r["candidates_examined"] for r in a);cc=statistics.fmean(r["candidates_examined"] for r in c)
            row.update(adaptive_recall_lt_cc=ar<cr,adaptive_runtime_gt_cc=at>ct,adaptive_candidates_gt_cc=ac>cc)
        rows.append(row)
    return rows


def main():
    sweep=load(ROOT/"parameter_sweep/sweep_raw.json")
    plot_sweep(sweep,ROOT/"parameter_sweep")
    n200=load(ROOT/"parameter_sweep/n200_diagnosis_raw.json")
    table=n200_table(n200)
    (ROOT/"n200_diagnosis").mkdir(parents=True,exist_ok=True)
    (ROOT/"n200_diagnosis/n200_detailed.json").write_text(json.dumps(table,indent=2),encoding="utf-8")

if __name__=="__main__":main()
