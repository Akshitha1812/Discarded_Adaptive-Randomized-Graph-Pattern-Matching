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

LABEL_PROFILES={"friend_heavy":{"friend":.50,"coworker":.30,"family":.20},"balanced":{"friend":1/3,"coworker":1/3,"family":1/3}}
PATTERN=build_pattern(4,[(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])


def measure(fn):
    tracemalloc.start();start=time.perf_counter();result=fn();elapsed=time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop();return result,elapsed,peak/(1024*1024)


def mean(v):return statistics.fmean(v) if v else 0.0

def stdev(v):return statistics.stdev(v) if len(v)>1 else 0.0


def aggregate(rows):
    grouped=defaultdict(list);keys=("graph_model","label_profile","graph_size","edge_probability","method")
    for r in rows:grouped[tuple(r[k] for k in keys)].append(r)
    out=[];metrics=("recall","planted_recall","precision","time_sec","peak_memory_mb","candidates_examined","recursive_states")
    for key,g in sorted(grouped.items(),key=lambda x:str(x[0])):
        item=dict(zip(keys,key));item["repeats"]=len(g)
        for metric in metrics:
            vals=[float(r[metric]) for r in g];item[f"{metric}_mean"]=mean(vals);item[f"{metric}_std"]=stdev(vals)
        out.append(item)
    return out


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--seed",type=int,default=40402402);parser.add_argument("--repeats",type=int,default=5);parser.add_argument("--output-dir",default="experiments/final_confirmation_full");args=parser.parse_args()
    out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True);rows=[]
    for model in ("erdos_renyi","barabasi_albert"):
      for profile,dist in LABEL_PROFILES.items():
       for n in (50,100,200):
        for p in (.02,.04,.06):
         for repeat in range(args.repeats):
          seed=args.seed+repeat*100_003+n*101+int(p*10_000)+sum(ord(c) for c in model+profile)
          graph,planted=generate_graph_with_pattern(n,PATTERN,p,dist,seed,3,model)
          (exact_matches,exact_stats),exact_time,exact_mem=measure(lambda:exact_pattern_search_with_stats(graph,PATTERN));planted_set={tuple(sorted(m)) for m in planted}
          if not planted_set.issubset({tuple(sorted(m)) for m in exact_matches}):raise AssertionError(f"Exact missed planted pattern seed={seed}")
          color,color_time,color_mem=measure(lambda:randomized_color_coding_search(graph,PATTERN,trials=20,random_seed=seed))
          original,orig_time,orig_mem=measure(lambda:adaptive_randomized_search(graph,PATTERN,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=2.5))
          confirmed,conf_time,conf_mem=measure(lambda:adaptive_randomized_search(graph,PATTERN,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3.0))
          methods=[("exact",exact_matches,exact_stats,exact_time,exact_mem),("randomized_color_coding",color["matches"],color,color_time,color_mem),("adaptive_original",original["matches"],original,orig_time,orig_mem),("adaptive_confirmed",confirmed["matches"],confirmed,conf_time,conf_mem)]
          for method,matches,stats,elapsed,mem in methods:
            quality=evaluate_match_quality(exact_matches,matches);reported={tuple(sorted(m)) for m in matches}
            rows.append({"graph_model":model,"label_profile":profile,"graph_size":n,"edge_probability":p,"repeat":repeat,"seed":seed,"method":method,"recall":quality["recall"],"planted_recall":len(planted_set&reported)/len(planted_set),"precision":quality["precision"],"time_sec":elapsed,"peak_memory_mb":mem,"candidates_examined":stats.get("candidates_examined",0),"recursive_states":stats.get("recursive_states",0),"trials":1 if method=="exact" else 20,"alpha":.75 if method.startswith("adaptive") else None,"role_sample_exponent":.65 if method.startswith("adaptive") else None,"role_sample_multiplier":2.5 if method=="adaptive_original" else (3.0 if method=="adaptive_confirmed" else None)})
         print(f"full model={model} profile={profile} n={n} p={p}")
    (out/"final_confirmation_full_raw.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    (out/"final_confirmation_full_aggregated.json").write_text(json.dumps(aggregate(rows),indent=2),encoding="utf-8")

if __name__=="__main__":main()
