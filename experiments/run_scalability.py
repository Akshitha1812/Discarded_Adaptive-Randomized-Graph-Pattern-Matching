from __future__ import annotations

import argparse
import json
import random
import statistics
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path
import networkx as nx

from adaptive_randomized_graph_matching import (
    adaptive_randomized_search, build_pattern, evaluate_match_quality,
    exact_pattern_search_with_stats, randomized_color_coding_search, sample_label,
)

PATTERN=build_pattern(4,[(0,1,"friend"),(1,2,"coworker"),(2,3,"friend"),(0,3,"family")])
LABEL={"friend":1/3,"coworker":1/3,"family":1/3}


def label_graph(graph,seed):
    rng=random.Random(seed)
    for u,v in graph.edges():
        graph[u][v]["label"] = sample_label(LABEL, rng)
    return graph


def measure(fn):
    tracemalloc.start();start=time.perf_counter();result=fn();elapsed=time.perf_counter()-start
    _,peak=tracemalloc.get_traced_memory();tracemalloc.stop();return result,elapsed,peak/(1024*1024)


def mean(v):return statistics.fmean(v) if v else 0.0

def stdev(v):return statistics.stdev(v) if len(v)>1 else 0.0


def aggregate(rows):
    grouped=defaultdict(list);keys=("graph_model","target_average_degree","graph_size","method")
    for r in rows:grouped[tuple(r[k] for k in keys)].append(r)
    out=[]
    metrics=("recall","planted_recall","precision","time_sec","peak_memory_mb","candidates_examined","recursive_states")
    for key,group in sorted(grouped.items(),key=lambda x:str(x[0])):
        item=dict(zip(keys,key));item["repeats"]=len(group)
        for metric in metrics:
            vals=[float(r[metric]) for r in group];item[f"{metric}_mean"]=mean(vals);item[f"{metric}_std"]=stdev(vals)
        out.append(item)
    return out


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--seed",type=int,default=88000)
    parser.add_argument("--alpha",type=float,default=.75);parser.add_argument("--role-sample-exponent",type=float,default=.65)
    parser.add_argument("--role-sample-multiplier",type=float,default=2.5);parser.add_argument("--trials",type=int,default=20)
    parser.add_argument("--output-dir",default="experiments/scalability");args=parser.parse_args();out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for model in ("erdos_renyi","barabasi_albert"):
      for avg_degree in (4,8,12):
       for n in (200,400,800):
        for repeat in range(3):
          seed=args.seed+repeat*100_003+n*101+avg_degree*1000+sum(ord(c) for c in model)
          if model=="erdos_renyi":
            p=avg_degree/(n-1);graph=nx.gnp_random_graph(n,p,seed=seed)
          else:
            m=max(1,round(avg_degree/2));graph=nx.barabasi_albert_graph(n,m,seed=seed)
          graph=nx.Graph(graph);graph.add_nodes_from(range(n));label_graph(graph,seed)
          # Plant exactly three guaranteed motifs by overwriting a disjoint 4-cycle embedding.
          available=list(range(n));rng=random.Random(seed);rng.shuffle(available);planted=[]
          for i in range(3):
            emb=tuple(available[i*4:(i+1)*4])
            for u,v,label in PATTERN.edges:graph.add_edge(emb[u],emb[v],label=label)
            planted.append(tuple(sorted(emb)))
          (exact_matches,exact_stats),exact_time,exact_mem=measure(lambda:exact_pattern_search_with_stats(graph,PATTERN))
          planted_set={tuple(sorted(m)) for m in planted}
          if not planted_set.issubset({tuple(sorted(m)) for m in exact_matches}):raise AssertionError("Exact missed planted match")
          random_result,random_time,random_mem=measure(lambda:randomized_color_coding_search(graph,PATTERN,args.trials,seed))
          adaptive_result,adaptive_time,adaptive_mem=measure(lambda:adaptive_randomized_search(graph,PATTERN,trials=args.trials,random_seed=seed,alpha=args.alpha,role_sample_exponent=args.role_sample_exponent,role_sample_multiplier=args.role_sample_multiplier))
          methods=[("exact",exact_matches,exact_stats,exact_time,exact_mem),("randomized_color_coding",random_result["matches"],random_result,random_time,random_mem),("adaptive_randomized",adaptive_result["matches"],adaptive_result,adaptive_time,adaptive_mem)]
          for method,matches,stats,elapsed,mem in methods:
            mt=evaluate_match_quality(exact_matches,matches);reported={tuple(sorted(m)) for m in matches}
            rows.append({"graph_model":model,"target_average_degree":avg_degree,"graph_size":n,"repeat":repeat,"seed":seed,"method":method,"recall":mt["recall"],"precision":mt["precision"],"planted_recall":len(planted_set&reported)/len(planted_set),"time_sec":elapsed,"peak_memory_mb":mem,"candidates_examined":stats.get("candidates_examined",0),"recursive_states":stats.get("recursive_states",0)})
          print(f"scaling model={model} avg_degree={avg_degree} n={n} repeat={repeat+1}/3")
    (out/"scalability_raw.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    (out/"scalability_aggregated.json").write_text(json.dumps(aggregate(rows),indent=2),encoding="utf-8")

if __name__=="__main__":main()
