from __future__ import annotations
import json, random, statistics, time
from collections import defaultdict
from pathlib import Path
import networkx as nx
from adaptive_randomized_graph_matching import adaptive_randomized_search, build_pattern, evaluate_match_quality, exact_pattern_search_with_stats, randomized_color_coding_search, sample_label
from adaptive_randomized_graph_matching.algorithms import _candidate_domains
P=build_pattern(4,[(0,1,'friend'),(1,2,'coworker'),(2,3,'friend'),(0,3,'family')]); LD={'friend':1/3,'coworker':1/3,'family':1/3}
OUT=Path('experiments/domain_adaptive_fresh_validation'); OUT.mkdir(parents=True,exist_ok=True)
BASE=939393; CASES=(('erdos_renyi',12),('barabasi_albert',8),('barabasi_albert',12)); SIZES=(400,800); REPEATS=2

def make(model,n,d,seed):
 g=nx.gnp_random_graph(n,d/(n-1),seed=seed) if model=='erdos_renyi' else nx.barabasi_albert_graph(n,max(1,round(d/2)),seed=seed);g=nx.Graph(g);g.add_nodes_from(range(n));rng=random.Random(seed)
 for u,v in g.edges():g[u][v]['label']=sample_label(LD,rng)
 nodes=list(g.nodes());rng.shuffle(nodes);pl=[]
 for i in range(3):
  emb=tuple(nodes[i*4:(i+1)*4]);pl.append(tuple(sorted(emb)))
  for u,v,l in P.edges:g.add_edge(emb[u],emb[v],label=l)
 return g,set(pl)
def timed(fn):t=time.perf_counter();r=fn();return r,time.perf_counter()-t
def main():
 rows=[]
 for model,d in CASES:
  for n in SIZES:
   for rep in range(REPEATS):
    seed=BASE+rep*100003+n*101+d*1000+sum(map(ord,model));g,pl=make(model,n,d,seed);dom=[len(v) for v in _candidate_domains(g,P).values()]
    pack,et=timed(lambda:exact_pattern_search_with_stats(g,P));ex,es=pack
    if not pl.issubset(set(ex)):raise AssertionError('exact missed planted')
    methods=[('exact',{'matches':ex,**es},et)]
    c,ct=timed(lambda:randomized_color_coding_search(g,P,20,seed));methods.append(('color_coding',c,ct))
    a,at=timed(lambda:adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=0));methods.append(('adaptive_confirmed',a,at))
    u,ut=timed(lambda:adaptive_randomized_search(g,P,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3,min_role_coverage=.5,coverage_activation_threshold=250));methods.append(('adaptive_domain250',u,ut))
    for name,r,dt in methods:
     q=evaluate_match_quality(ex,r['matches']);ms=set(r['matches']);rows.append({'graph_model':model,'degree':d,'n':n,'repeat':rep,'seed':seed,'method':name,'recall':q['recall'],'planted_recall':len(pl&ms)/3,'precision':q['precision'],'time_sec':dt,'candidates_examined':r['candidates_examined'],'domain_min':min(dom),'domain_max':max(dom)})
    (OUT/'raw.json').write_text(json.dumps(rows,indent=2));print(model,d,n,rep+1,dom,flush=True)
 groups=defaultdict(list)
 for r in rows:groups[(r['graph_model'],r['degree'],r['n'],r['method'])].append(r)
 agg=[]
 for key,g in sorted(groups.items()):
  z={'graph_model':key[0],'degree':key[1],'n':key[2],'method':key[3],'repeats':len(g)}
  for m in ('recall','planted_recall','precision','time_sec','candidates_examined'):
   vals=[float(x[m]) for x in g];z[m+'_mean']=statistics.fmean(vals);z[m+'_std']=statistics.stdev(vals) if len(vals)>1 else 0
  agg.append(z)
 (OUT/'aggregated.json').write_text(json.dumps(agg,indent=2))
if __name__=='__main__':main()
