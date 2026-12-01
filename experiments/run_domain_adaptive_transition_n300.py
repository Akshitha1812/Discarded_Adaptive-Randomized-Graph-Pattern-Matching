import json,random,statistics,time
from collections import defaultdict
from pathlib import Path
import networkx as nx
from adaptive_randomized_graph_matching import *
from adaptive_randomized_graph_matching.algorithms import _candidate_domains
P=build_pattern(4,[(0,1,'friend'),(1,2,'coworker'),(2,3,'friend'),(0,3,'family')]);LD={'friend':1/3,'coworker':1/3,'family':1/3}
OUT=Path('experiments/domain_adaptive_transition_n300');OUT.mkdir(parents=True,exist_ok=True);BASE=949494;rows=[]
for model in ('erdos_renyi','barabasi_albert'):
 for d in (8,12):
  for rep in range(2):
   n=300;seed=BASE+rep*100003+d*1000+sum(map(ord,model));rng=random.Random(seed);g=nx.gnp_random_graph(n,d/(n-1),seed=seed) if model=='erdos_renyi' else nx.barabasi_albert_graph(n,max(1,round(d/2)),seed=seed);g=nx.Graph(g);g.add_nodes_from(range(n))
   for u,v in g.edges():g[u][v]['label']=sample_label(LD,rng)
   nodes=list(g.nodes());rng.shuffle(nodes);pl=[]
   for i in range(3):
    emb=tuple(nodes[i*4:(i+1)*4]);pl.append(tuple(sorted(emb)))
    for u,v,l in P.edges:g.add_edge(emb[u],emb[v],label=l)
   pl=set(pl);domains=[len(v) for v in _candidate_domains(g,P).values()]
   def run(fn):t=time.perf_counter();r=fn();return r,time.perf_counter()-t
   pack,et=run(lambda:exact_pattern_search_with_stats(g,P));ex,es=pack
   for name,fn in [('exact',lambda:{'matches':ex,**es}),('color_coding',lambda:randomized_color_coding_search(g,P,20,seed)),('adaptive_confirmed',lambda:adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=0)),('adaptive_domain250',lambda:adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=.5,coverage_activation_threshold=250))]:
    if name=='exact':r={'matches':ex,**es};dt=et
    else:r,dt=run(fn)
    q=evaluate_match_quality(ex,r['matches']);rows.append({'graph_model':model,'degree':d,'n':n,'repeat':rep,'seed':seed,'method':name,'recall':q['recall'],'planted_recall':len(pl&set(r['matches']))/3,'precision':q['precision'],'time_sec':dt,'candidates_examined':r['candidates_examined'],'domains':domains})
   print(model,d,rep+1,domains,flush=True)
(OUT/'raw.json').write_text(json.dumps(rows,indent=2))
G=defaultdict(list)
for r in rows:G[(r['graph_model'],r['degree'],r['method'])].append(r)
out=[]
for key,g in sorted(G.items()):
 z={'graph_model':key[0],'degree':key[1],'n':300,'method':key[2],'repeats':len(g)}
 for m in ('recall','planted_recall','precision','time_sec','candidates_examined'):
  v=[float(x[m]) for x in g];z[m+'_mean']=statistics.fmean(v);z[m+'_std']=statistics.stdev(v) if len(v)>1 else 0
 out.append(z)
(OUT/'aggregated.json').write_text(json.dumps(out,indent=2))
