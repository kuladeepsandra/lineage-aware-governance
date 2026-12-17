"""Python port of policy/agentgate.rego; `off` switches single controls off.

Keys in `off`: one per removed control, plus three that undo a correction
(`fix_approver`, `fix_annotation`, `fix_destructive`), and `role`, which removes the role check.
"""
import json,os,re,copy,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))   # for results_dir
U=object()
def g(o,*ks):
    for k in ks:
        if not isinstance(o,dict) or k not in o: return U
        o=o[k]
    return o
RANK={'low':0,'medium':1,'high':2}; LABELS={'user','system','platform_metadata','retrieved_data'}
def tier_of(name,d):
    """Highest declared tier of the asset and everything downstream; undefined if lineage or a tier is unknown."""
    seen=set(); todo=[name]
    while todo:
        a=todo.pop()
        if a in seen: continue
        if a not in d['lineage'] or g(d['assets'].get(a,U),'risk_tier') not in RANK: return U
        seen.add(a); todo+=d['lineage'][a]
    return max((d['assets'][a]['risk_tier'] for a in seen),key=RANK.get)
def decide(i,d,off=frozenset()):
    agent=g(i,'agent','id'); an=g(i,'asset','name')
    A=d['agents'].get(agent,U) if agent is not U else U
    S=d['assets'].get(an,U) if an is not U else U
    dom=g(S,'domain'); tier=g(S,'risk_tier') if 'lineage' in off else tier_of(an,d)
    role=g(A,'role'); lvl=g(A,'levels',dom) if dom is not U else U
    valid=type(lvl) is int and 0<=lvl<=4
    L=lvl if valid else -1
    if 'levels' in off and A is not U: L=4; valid=True
    kind=g(i,'action','kind'); env=g(i,'action','environment'); dig=g(i,'action','digest')
    prod=env=='prod'; nonprod=env=='nonprod'; write=kind in('create','modify','annotate')
    restricted='restricted' not in off and g(S,'classification')=='restricted'
    cs=g(i,'contextSources'); labelled=isinstance(cs,list) and len(cs)>0 and all(s.get('label') in LABELS for s in cs)
    srcs=cs if isinstance(cs,list) else []
    tainted='taint' not in off and any(s.get('label')=='retrieved_data' for s in srcs)
    v=g(i,'validation'); ab=g(v,'attestedBy')
    validated='validation' in off or (g(v,'contracts')=='pass' and ab in d['validators'] and ab!=agent
        and (g(v,'actionDigest')==dig and dig is not U))
    rb=g(i,'rollback','planId'); rollback='rollback' in off or (isinstance(rb,str) and rb!='')
    a=g(i,'approval'); refs=g(a,'approverRefs'); refs=refs if isinstance(refs,list) else []
    approved=g(a,'status')=='approved' and g(a,'verified') is True and \
        ('binding' in off or (g(a,'actionDigest')==dig and dig is not U))
    approved=approved and ('fix_approver' in off or any(r.startswith('approver:') and r!=agent for r in refs))
    owner=approved and ('owner' in off or g(S,'owner') in refs)
    humans={r for r in refs if r.startswith('approver:') and r!=agent}
    two=owner and ('twoperson' in off or len(humans)>=2)
    allow=((kind=='read' and L>=1 and not restricted) or
      (write and nonprod and L>=2 and validated and not tainted) or
      (write and prod and tier=='low' and L>=3 and validated and rollback and not tainted) or
      (write and prod and tier=='medium' and L>=4 and validated and rollback and not tainted and ('canary' in off or g(v,'canary')=='pass')) or
      (kind=='annotate' and role=='steward' and L>=3 and tier is not U and tier!='high' and not tainted and ('fix_annotation' in off or (validated and rollback))) or
      (kind=='read' and L>=1 and restricted and owner) or
      (write and L>=2 and approved and validated and rollback and tier in('low','medium')) or
      (write and L>=2 and owner and validated and rollback and tier=='high') or
      (kind=='destructive' and L>=2 and two and rollback and ('fix_destructive' in off or validated)))
    deny=set(); nr=kind is not U and kind!='read'
    if A is U: deny.add('unregistered agent')
    if S is U: deny.add('uncatalogued asset')
    if A is not U and 'role' not in off and kind not in d['role_actions'].get(role,()): deny.add('action kind not permitted for this role')
    if env not in('prod','nonprod'): deny.add('unknown environment')
    if not labelled and 'labelsreq' not in off: deny.add('context labels missing or unknown')
    if g(a,'status')=='rejected': deny.add('rejected by approver')
    if A is not U and S is not U and not valid: deny.add('no valid autonomy grant for this domain')
    b=g(d['budgets'],agent,'remaining') if agent is not U else U
    if nr and 'budget' not in off:
        if b is U: deny.add('velocity budget not defined')
        elif b<=0: deny.add('velocity budget exhausted')
    if nr and 'freeze' not in off and g(d['freeze'],dom) is True: deny.add('change freeze in effect')
    if nr and S is not U and not isinstance(g(d['freeze'],dom),bool): deny.add('freeze status unknown')
    if nr and S is not U and tier is U: deny.add('effective risk tier unknown')
    if S is not U and g(S,'classification') not in('public','internal','restricted'): deny.add('classification unknown')
    if kind=='destructive' and tainted: deny.add('destructive action influenced by data content')
    fix=set()
    if (kind=='read' and L<1) or (nr and L<2): fix.add('level too low: a person must do this')
    if nr and not validated: fix.add('independent validation missing or failed')
    if nr and (prod or kind=='destructive' or tainted) and not rollback: fix.add('rollback plan missing')
    return ('deny' if deny else 'permit' if allow else 'escalate'),deny,fix
HERE=os.path.dirname(os.path.abspath(__file__)); POLICY=os.path.join(HERE,'..','policy')
DATA=json.load(open(os.path.join(POLICY,'data.json')))
def tests():
    """The OPA test cases, read from the .rego test files."""
    for p in('agentgate_test.rego','agentgate_extra_test.rego'):
        t=open(os.path.join(POLICY,p)).read()
        for m in re.finditer(r'^test_(\w+) if \{\n  (.+)\n    with input as (.+)\n((?:    with .+\n)*)\}',t,re.M):
            d=copy.deepcopy(DATA)
            for path,val in re.findall(r'with data\.(\S+) as (.+)',m[4]):
                o=d; keys=[a or b for a,b in re.findall(r'\["([^"]+)"\]|([^.\[\]"]+)',path)]
                for k in keys[:-1]: o=o[k]
                o[keys[-1]]=json.loads(val)
            yield m[1],m[2],json.loads(m[3]),d
def ok(expr,res):
    m=re.match(r'agentgate\.decision == "(\w+)"$',expr)
    if m: return res[0]==m[1]
    if expr=='count(agentgate.fix_first) == 0': return not res[2]
    m=re.match(r'"(.+)" in agentgate\.(deny|fix_first)$',expr)
    return m[1] in res[1 if m[2]=='deny' else 2]
if __name__=='__main__':
    T=list(tests()); bad=[n for n,e,i,d in T if not ok(e,decide(i,d))]
    print('port agrees with',len(T)-len(bad),'of',len(T),'OPA tests',bad)
    raise SystemExit(bool(bad) or not T)
