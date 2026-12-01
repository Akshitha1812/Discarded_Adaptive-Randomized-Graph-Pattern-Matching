from __future__ import annotations
import json, random, statistics, time
from collections import defaultdict
from pathlib import Path
import networkx as nx
from adaptive_randomized_graph_matching import adaptive_randomized_search, build_pattern, evaluate_match_quality, exact_pattern_search_with_stats, sample_label
from adaptive_randomized_graph_matching.algorithms import _candidate_domains
PATTERN=build_pattern(4,[(0,1,'friend'),(1,2,'coworker'),(2,3,'friend'),(0,3,'family')])
LABEL={'friend':1/3,'coworker':1/3,'family':1/3}
OUT=Path('experiments/domain_adaptive_threshold_sweep'); OUT.mkdir(parents=True,exist_ok=True)
BASE_SEED=818181; SIZES=(200,400,800); DEGREES=(8,12); MODELS=('erdos_renyi','barabasi_albert'); REPEATS=2; THRESHOLDS=(250,300,350)
def graph_for(model,n,d,seed):
    g=nx.gnp_random_graph(n,d/(n-1),seed=seed) if model=='erdos_renyi' else nx.barabasi_albert_graph(n,max(1,round(d/2)),seed=seed)
    g=nx.Graph(g); g.add_nodes_from(range(n)); rng=random.Random(seed)
    for u,v in g.edges(): g[u][v]['label']=sample_label(LABEL,rng)
    nodes=list(g.nodes()); rng.shuffle(nodes); planted=[]
    for i in range(3):
        emb=tuple(nodes[i*4:(i+1)*4]); planted.append(tuple(sorted(emb)))
        for u,v,label in PATTERN.edges:g.add_edge(emb[u],emb[v],label=label)
    return g,set(planted)
def timed(fn):
    t=time.perf_counter(); r=fn(); return r,time.perf_counter()-t
def add(rows, model,d,n,repeat,seed,method,matches,stats,elapsed,exact,planted,threshold,domains):
    q=evaluate_match_quality(exact,matches); ms=set(matches)
    rows.append({'graph_model':model,'target_average_degree':d,'graph_size':n,'repeat':repeat,'seed':seed,'method':method,'coverage_floor':0.5 if ('coverage' in method or 'threshold' in method) else 0.0,'coverage_activation_threshold':threshold,'recall':q['recall'],'planted_recall':len(planted&ms)/len(planted),'precision':q['precision'],'time_sec':elapsed,'candidates_examined':stats['candidates_examined'],'recursive_states':stats['recursive_states'],'true_matches':len(exact),'matches_found':len(matches),'domain_min':min(domains),'domain_mean':statistics.fmean(domains),'domain_max':max(domains)})
def aggregate(rows):
    keys=('graph_model','target_average_degree','graph_size','method','coverage_activation_threshold'); groups=defaultdict(list)
    for r in rows: groups[tuple(r[k] for k in keys)].append(r)
    out=[]
    for key,g in sorted(groups.items(),key=lambda x:str(x[0])):
        z=dict(zip(keys,key)); z['repeats']=len(g)
        for m in ('recall','planted_recall','precision','time_sec','candidates_examined','recursive_states','domain_min','domain_mean','domain_max'):
            vals=[float(x[m]) for x in g]; z[m+'_mean']=statistics.fmean(vals); z[m+'_std']=statistics.stdev(vals) if len(vals)>1 else 0.0
        out.append(z)
    return out
def main():
    raw_path=OUT/'raw.json'; rows=json.loads(raw_path.read_text()) if raw_path.exists() else []
    completed={(r['graph_model'],r['target_average_degree'],r['graph_size'],r['repeat'],r['method']) for r in rows}
    variants=[('adaptive_confirmed',0.0,None),('adaptive_coverage50_always',0.5,None)] + [(f'adaptive_threshold_{t}',0.5,t) for t in THRESHOLDS]
    total=len(MODELS)*len(DEGREES)*len(SIZES)*REPEATS; done=0
    for model in MODELS:
      for d in DEGREES:
       for n in SIZES:
        for repeat in range(REPEATS):
          seed=BASE_SEED+repeat*100003+n*101+d*1000+sum(map(ord,model))
          graph,planted=graph_for(model,n,d,seed); dom=_candidate_domains(graph,PATTERN); domains=[len(v) for v in dom.values()]
          expack,et=timed(lambda:exact_pattern_search_with_stats(graph,PATTERN)); exact,es=expack
          if not planted.issubset(set(exact)): raise AssertionError('exact missed planted')
          if (model,d,n,repeat,'exact') not in completed: add(rows,model,d,n,repeat,seed,'exact',exact,es,et,exact,planted,None,domains)
          for name,cov,threshold in variants:
            if (model,d,n,repeat,name) in completed: continue
            ar,at=timed(lambda cov=cov,threshold=threshold: adaptive_randomized_search(graph,PATTERN,trials=20,random_seed=seed,alpha=.75,role_sample_exponent=.65,role_sample_multiplier=3.0,min_role_coverage=cov,coverage_activation_threshold=threshold))
            add(rows,model,d,n,repeat,seed,name,ar['matches'],ar,at,exact,planted,threshold,domains); raw_path.write_text(json.dumps(rows,indent=2))
          done+=1; print(f'[{done}/{total}] {model} d={d} n={n} repeat={repeat+1} domains={domains}',flush=True); raw_path.write_text(json.dumps(rows,indent=2))
    (OUT/'aggregated.json').write_text(json.dumps(aggregate(rows),indent=2))
if __name__=='__main__': main()
