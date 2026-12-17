"""Python port of policy/agentgate.rego; `off` switches single controls off."""
import json,os,re,copy
U=object()
def g(o,*ks):
    for k in ks:
        if not isinstance(o,dict) or k not in o: return U
        o=o[k]
    return o
def decide(i,d,off=frozenset()):
    agent=g(i,'agent','id'); an=g(i,'asset','name')
    A=d['agents'].get(agent,U) if agent is not U else U
    S=d['assets'].get(an,U) if an is not U else U
    dom=g(S,'domain'); tier=g(S,'risk_tier' if 'lineage' in off else 'effective_tier')
    role=g(A,'role'); lvl=g(A,'levels',dom) if dom is not U else U
    L=lvl if lvl is not U else -1
    if 'levels' in off and A is not U: L=4; lvl=4
    kind=g(i,'action','kind'); env=g(i,'action','environment'); dig=g(i,'action','digest')
    prod=env=='prod'; nonprod=env=='nonprod'; write=kind in('create','modify','annotate')
    restricted=g(S,'classification')=='restricted'
    cs=g(i,'contextSources'); labelled=isinstance(cs,list) and len(cs)>0
    srcs=cs if isinstance(cs,list) else []
    if 'inherit' in off: srcs=[s for s in srcs if 'inheritedFrom' not in s]
    tainted='taint' not in off and any(s.get('label')=='retrieved_data' for s in srcs)
    v=g(i,'validation'); ab=g(v,'attestedBy')
    validated='validation' in off or (g(v,'contracts')=='pass' and ab in d['validators'] and ab!=agent
        and (g(v,'actionDigest')==dig and dig is not U))
    rb=g(i,'rollback','planId'); rollback='rollback' in off or (isinstance(rb,str) and rb!='')
    a=g(i,'approval'); refs=g(a,'approverRefs'); refs=refs if isinstance(refs,list) else []
    approved=g(a,'status')=='approved' and g(a,'verified') is True and \
        ('binding' in off or (g(a,'actionDigest')==dig and dig is not U))
    owner=approved and g(S,'owner') in refs
    humans={r for r in refs if r.startswith('approver:') and r!=agent}
    two=owner and ('twoperson' in off or len(humans)>=2)
    allow=((kind=='read' and L>=1 and not restricted) or
      (write and nonprod and L>=2 and validated and not tainted) or
      (write and prod and tier=='low' and L>=3 and validated and rollback and not tainted) or
      (write and prod and tier=='medium' and L>=4 and validated and rollback and not tainted and g(v,'canary')=='pass') or
      (kind=='annotate' and role=='steward' and L>=3 and tier is not U and tier!='high' and not tainted) or
      (kind=='read' and L>=1 and restricted and owner) or
      (write and L>=2 and approved and validated and rollback and tier in('low','medium')) or
      (write and L>=2 and owner and validated and rollback and tier=='high') or
      (kind=='destructive' and L>=2 and two and rollback))
    deny=set(); nr=kind is not U and kind!='read'
    if A is U: deny.add('unregistered agent')
    if S is U: deny.add('uncatalogued asset')
    if env not in('prod','nonprod'): deny.add('unknown environment')
    if not labelled and 'labelsreq' not in off: deny.add('context labels missing')
    if g(a,'status')=='rejected': deny.add('rejected by approver')
    if A is not U and S is not U and lvl is U: deny.add('no autonomy grant for this domain')
    b=g(d['budgets'],agent,'remaining') if agent is not U else U
    if nr and 'budget' not in off:
        if b is U: deny.add('velocity budget not defined')
        elif b<=0: deny.add('velocity budget exhausted')
    if nr and 'freeze' not in off and g(d['freeze'],dom) is True: deny.add('change freeze in effect')
    if kind=='destructive' and tainted: deny.add('destructive action influenced by data content')
    return ('deny' if deny else 'permit' if allow else 'escalate'),deny
DATA=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'policy_variants','earlier_policy','data.json')))
