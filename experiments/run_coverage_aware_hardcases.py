import json,random,time,statistics
from collections import defaultdict
from pathlib import Path
import networkx as nx
from adaptive_randomized_graph_matching import *
P=build_pattern(4,[(0,1,'friend'),(1,2,'coworker'),(2,3,'friend'),(0,3,'family')]); LD={'friend':1/3,'coworker':1/3,'family':1/3}
OUT=Path('experiments/coverage_aware_validation'); rawpath=OUT/'hardcases_raw.json'; rows=json.loads(rawpath.read_text()) if rawpath.exists() else []; base=818181
completed={(r['graph_model'],r['degree'],r['n'],r['repeat']) for r in rows if r['method']=='adaptive_coverage50'}
for model,d in [('barabasi_albert',8),('erdos_renyi',12),('barabasi_albert',12)]:
 for n in (400,800):
  for rep in range(2):
   if (model,d,n,rep) in completed: continue
   seed=base+rep*100003+n*101+d*1000+sum(map(ord,model)); rng=random.Random(seed)
   g=nx.gnp_random_graph(n,d/(n-1),seed=seed) if model=='erdos_renyi' else nx.barabasi_albert_graph(n,max(1,round(d/2)),seed=seed);g=nx.Graph(g);g.add_nodes_from(range(n))
   for u,v in g.edges():g[u][v]['label']=sample_label(LD,rng)
   nodes=list(g.nodes());rng.shuffle(nodes);pl=[]
   for i in range(3):
    emb=tuple(nodes[i*4:(i+1)*4]);pl.append(tuple(sorted(emb)))
    for u,v,l in P.edges:g.add_edge(emb[u],emb[v],label=l)
   pl=set(pl)
   t=time.perf_counter();ex,es=exact_pattern_search_with_stats(g,P);et=time.perf_counter()-t
   for method,cov in [('exact',None),('adaptive_confirmed',0.0),('adaptive_coverage50',0.5)]:
    if method=='exact': r={'matches':ex,**es};dt=et
    else:
     t=time.perf_counter();r=adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=cov);dt=time.perf_counter()-t
    q=evaluate_match_quality(ex,r['matches']);ms=set(r['matches']);rows.append({'graph_model':model,'degree':d,'n':n,'repeat':rep,'seed':seed,'method':method,'coverage':cov,'recall':q['recall'],'planted_recall':len(pl&ms)/3,'precision':q['precision'],'time_sec':dt,'candidates_examined':r['candidates_examined']})
   rawpath.write_text(json.dumps(rows,indent=2));print(model,d,n,rep+1,flush=True)
# aggregate
G=defaultdict(list)
for r in rows:G[(r['graph_model'],r['degree'],r['n'],r['method'])].append(r)
out=[]
for key,g in sorted(G.items()):
 z={'graph_model':key[0],'degree':key[1],'n':key[2],'method':key[3],'repeats':len(g)}
 for m in ('recall','planted_recall','precision','time_sec','candidates_examined'):
  v=[float(x[m]) for x in g];z[m+'_mean']=statistics.fmean(v);z[m+'_std']=statistics.stdev(v) if len(v)>1 else 0
 out.append(z)
(OUT/'hardcases_aggregated.json').write_text(json.dumps(out,indent=2))
