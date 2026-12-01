from __future__ import annotations

import argparse
import json
import statistics
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search, build_pattern, evaluate_match_quality,
    exact_pattern_search_with_stats, generate_graph_with_pattern,
    randomized_color_coding_search,
)

LABEL_PROFILES = {
    "friend_heavy": {"friend": 0.50, "coworker": 0.30, "family": 0.20},
    "balanced": {"friend": 1/3, "coworker": 1/3, "family": 1/3},
}
PATTERN = build_pattern(4, [(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])


def measure(fn):
    tracemalloc.start(); start=time.perf_counter(); result=fn(); elapsed=time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return result,elapsed,peak/(1024*1024)


def mean(v): return statistics.fmean(v) if v else 0.0


def stdev(v): return statistics.stdev(v) if len(v)>1 else 0.0


def aggregate(rows):
    grouped=defaultdict(list); keys=("graph_model","label_profile","graph_size","edge_probability","method")
    for r in rows: grouped[tuple(r[k] for k in keys)].append(r)
    out=[]
    metrics=("recall","planted_recall","precision","time_sec","peak_memory_mb","candidates_examined","recursive_states")
    for key,group in sorted(grouped.items(),key=lambda x:str(x[0])):
        item=dict(zip(keys,key));item["repeats"]=len(group)
        for metric in metrics:
            vals=[float(r[metric]) for r in group]; item[f"{metric}_mean"]=mean(vals);item[f"{metric}_std"]=stdev(vals)
        out.append(item)
    return out


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,default=20261130)
    parser.add_argument("--repeats",type=int,default=5)
    parser.add_argument("--alpha",type=float,default=0.75)
    parser.add_argument("--role-sample-exponent",type=float,default=0.65)
    parser.add_argument("--role-sample-multiplier",type=float,default=2.5)
    parser.add_argument("--trials",type=int,default=20)
    parser.add_argument("--output-dir",default="experiments/heldout_validation")
    args=parser.parse_args();out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for graph_model in ("erdos_renyi","barabasi_albert"):
      for label_profile,label_distribution in LABEL_PROFILES.items():
       for n in (50,100,200):
        for p in (0.02,0.04,0.06):
         for repeat in range(args.repeats):
          seed=args.seed+repeat*100_003+n*101+int(p*10_000)+sum(ord(c) for c in graph_model+label_profile)
          graph,planted=generate_graph_with_pattern(n,PATTERN,p,label_distribution,seed,3,graph_model)
          (exact_matches,exact_stats),exact_time,exact_mem=measure(lambda:exact_pattern_search_with_stats(graph,PATTERN))
          planted_set={tuple(sorted(m)) for m in planted}
          if not planted_set.issubset({tuple(sorted(m)) for m in exact_matches}):raise AssertionError("Exact missed planted match")
          random_result,random_time,random_mem=measure(lambda:randomized_color_coding_search(graph,PATTERN,20,seed))
          original_result,original_time,original_mem=measure(lambda:adaptive_randomized_search(graph,PATTERN,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=2.5))
          selected_result,selected_time,selected_mem=measure(lambda:adaptive_randomized_search(graph,PATTERN,trials=args.trials,random_seed=seed,alpha=args.alpha,role_sample_exponent=args.role_sample_exponent,role_sample_multiplier=args.role_sample_multiplier))
          method_results=[("exact",{"matches":exact_matches,"candidates_examined":exact_stats["candidates_examined"],"recursive_states":exact_stats["recursive_states"]},exact_time,exact_mem),("randomized_color_coding",random_result,random_time,random_mem),("adaptive_randomized_original",original_result,original_time,original_mem),("adaptive_randomized_selected",selected_result,selected_time,selected_mem)]
          for method,result,elapsed,mem in method_results:
           mt=evaluate_match_quality(exact_matches,result["matches"]);reported={tuple(sorted(m)) for m in result["matches"]}
           rows.append({"graph_model":graph_model,"label_profile":label_profile,"graph_size":n,"edge_probability":p,"repeat":repeat,"seed":seed,"method":method,"recall":mt["recall"],"precision":mt["precision"],"planted_recall":len(planted_set&reported)/len(planted_set),"time_sec":elapsed,"peak_memory_mb":mem,"candidates_examined":result.get("candidates_examined",0),"recursive_states":result.get("recursive_states",0),"trials":1 if method=="exact" else (20 if "original" in method or method=="randomized_color_coding" else args.trials),"alpha":args.alpha if method=="adaptive_randomized_selected" else (.75 if method=="adaptive_randomized_original" else None),"role_sample_exponent":args.role_sample_exponent if method=="adaptive_randomized_selected" else (.65 if method=="adaptive_randomized_original" else None),"role_sample_multiplier":args.role_sample_multiplier if method=="adaptive_randomized_selected" else (2.5 if method=="adaptive_randomized_original" else None)})
          print(f"heldout n={n} p={p} model={graph_model} profile={label_profile} repeat={repeat+1}/{args.repeats}")
    (out/"heldout_raw.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    (out/"heldout_aggregated.json").write_text(json.dumps(aggregate(rows),indent=2),encoding="utf-8")

if __name__=="__main__":main()
