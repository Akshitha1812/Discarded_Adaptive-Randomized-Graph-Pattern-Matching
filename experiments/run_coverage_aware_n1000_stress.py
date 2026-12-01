import json,random,time
from pathlib import Path
import networkx as nx
from adaptive_randomized_graph_matching import *
P=build_pattern(4,[(0,1,'friend'),(1,2,'coworker'),(2,3,'friend'),(0,3,'family')]);LD={'friend':1/3,'coworker':1/3,'family':1/3}
out=Path('experiments/coverage_aware_validation/n1000_stress.json'); rows=json.loads(out.read_text()) if out.exists() else []; done={(r['graph_model'],r['target_average_degree']) for r in rows}
for model,d,seed in [('erdos_renyi',8,929001),('barabasi_albert',8,929002),('erdos_renyi',12,929003),('barabasi_albert',12,929004)]:
 if (model,d) in done: continue
 n=1000;g=nx.gnp_random_graph(n,d/(n-1),seed=seed) if model=='erdos_renyi' else nx.barabasi_albert_graph(n,max(1,round(d/2)),seed=seed);g=nx.Graph(g);rng=random.Random(seed)
 for u,v in g.edges():g[u][v]['label']=sample_label(LD,rng)
 nodes=list(g.nodes());rng.shuffle(nodes);pl=[]
 for i in range(3):
  emb=tuple(nodes[i*4:(i+1)*4]);pl.append(tuple(sorted(emb)))
  for u,v,l in P.edges:g.add_edge(emb[u],emb[v],label=l)
 t=time.perf_counter();ex,es=exact_pattern_search_with_stats(g,P);et=time.perf_counter()-t
 t=time.perf_counter();a=adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=.5);at=time.perf_counter()-t;q=evaluate_match_quality(ex,a['matches']);pr=len(set(pl)&set(a['matches']))/3
 row={'graph_model':model,'target_average_degree':d,'graph_size':n,'seed':seed,'exact_time_sec':et,'coverage50_time_sec':at,'coverage50_recall':q['recall'],'coverage50_planted_recall':pr,'exact_candidates':es['candidates_examined'],'coverage50_candidates':a['candidates_examined']};rows.append(row);out.write_text(json.dumps(rows,indent=2));print(model,d,row,flush=True)
