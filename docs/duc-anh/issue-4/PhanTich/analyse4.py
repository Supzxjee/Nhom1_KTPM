from pathlib import Path
import ast,copy,json,sys,hashlib,platform,importlib.metadata,csv,subprocess,argparse,shutil
from fractions import Fraction
from datetime import datetime,timezone
parser=argparse.ArgumentParser()
parser.add_argument('--root',default=str(Path(__file__).resolve().parents[1]) if Path(__file__).parent.name=='PhanTich' else 'C:/KTPM/Nhom1_KTPM/outputs/duc_anh_nhan_thao_issue4_20261218')
OUT=Path(parser.parse_args().root).resolve()
DOT=shutil.which('dot') or 'C:/Program Files/Graphviz/bin/dot.exe'
SRC=OUT/'source';sys.path.insert(0,str(SRC))
from app.validators import validate_query
source=(SRC/'app/validators.py').read_text(encoding='utf-8')
tree=ast.parse(source);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef))
ifs=sorted((n for n in ast.walk(fn) if isinstance(n,ast.If)),key=lambda n:n.lineno)
ids={n.lineno:f'D{i+1}' for i,n in enumerate(ifs)}
atoms={'D1':2,'D4':2,'D8':3,'D9':2,'D10':2}
events=[]
def probe(kind,name,value):
    events.append({'kind':kind,'id':name,'value':bool(value)})
    return value
def wrap(kind,name,value):
    return ast.Call(func=ast.Name(id='__probe__',ctx=ast.Load()),args=[ast.Constant(kind),ast.Constant(name),value],keywords=[])
class Instrument(ast.NodeTransformer):
    def visit_If(self,node):
        self.generic_visit(node)
        did=ids[node.lineno];test=node.test
        if did in atoms:
            if did=='D10':
                cmp=test.operand
                test=ast.UnaryOp(op=ast.Not(),operand=ast.BoolOp(op=ast.And(),values=[
                    wrap('condition','D10.A',ast.Compare(left=copy.deepcopy(cmp.left),ops=[copy.deepcopy(cmp.ops[0])],comparators=[copy.deepcopy(cmp.comparators[0])])),
                    wrap('condition','D10.B',ast.Compare(left=copy.deepcopy(cmp.comparators[0]),ops=[copy.deepcopy(cmp.ops[1])],comparators=[copy.deepcopy(cmp.comparators[1])]))]))
            else:
                assert isinstance(test,ast.BoolOp)
                test.values=[wrap('condition',did+'.'+chr(65+i),v) for i,v in enumerate(test.values)]
        node.test=wrap('decision',did,test)
        return node
trace_ast=ast.fix_missing_locations(Instrument().visit(copy.deepcopy(tree)))
ns={'__probe__':probe};exec(compile(trace_ast,'<trace-only-validate-query>','exec'),ns)
traced=ns['validate_query']
# This source-level CFG treats every full if/elif expression as one decision.
N={
'N01':('entry','Bắt đầu'), 'N02':('action','errors = []'),
'N03':('D1','question is None AND major_code is None'), 'N04':('action','Thêm MISSING_INPUT'),
'N05':('D2','question is not None'), 'N06':('D3','question không phải str'),
'N07':('action','Thêm question INVALID_TYPE'),'N08':('action','n = len(question.strip())'),
'N09':('D4','n < 1 OR n > 500'),'N10':('action','Thêm INVALID_QUESTION'),
'N11':('D5','major_code is not None'),'N12':('D6','major_code không phải str'),
'N13':('action','Thêm major_code INVALID_TYPE'),'N14':('D7','Không khớp [0-9]{7}'),
'N15':('action','Thêm INVALID_MAJOR_CODE'),'N16':('D8','year bool OR không int OR khác 2026'),
'N17':('action','Thêm INVALID_YEAR'),'N18':('D9','limit bool OR không int'),
'N19':('action','Thêm history_limit INVALID_TYPE'),'N20':('D10','NOT (0 <= limit <= 10)'),
'N21':('action','Thêm INVALID_HISTORY_LIMIT'),'N22':('exit','return errors')}
E=[('N01','N02',''),('N02','N03',''),('N03','N04','T'),('N03','N05','F'),('N04','N05',''),
('N05','N06','T'),('N05','N11','F'),('N06','N07','T'),('N06','N08','F'),('N07','N11',''),
('N08','N09',''),('N09','N10','T'),('N09','N11','F'),('N10','N11',''),('N11','N12','T'),
('N11','N16','F'),('N12','N13','T'),('N12','N14','F'),('N13','N16',''),('N14','N15','T'),
('N14','N16','F'),('N15','N16',''),('N16','N17','T'),('N16','N18','F'),('N17','N18',''),
('N18','N19','T'),('N18','N20','F'),('N19','N22',''),('N20','N21','T'),('N20','N22','F'),('N21','N22','')]
assert len(N)==22 and len(E)==31 and len(ifs)==10
cases=json.loads((OUT/'cases_before_run.json').read_text(encoding='utf-8'))['cases']
traces=[]
for case in cases:
    actual=validate_query(**case['input']);events.clear();instrumented=traced(**case['input'])
    assert actual==instrumented,'Instrumentation mismatch '+case['id']
    assert sorted((x['field'],x['code']) for x in actual)==sorted(tuple(x) for x in case['expected_errors'])
    decisions={x['id']:x['value'] for x in events if x['kind']=='decision'}
    path=['N01'];edges=[]
    while path[-1]!='N22':
        node=path[-1];out=[e for e in E if e[0]==node]
        if N[node][0].startswith('D'):
            edge=next(e for e in out if e[2]==('T' if decisions[N[node][0]] else 'F'))
        else:assert len(out)==1;edge=out[0]
        edges.append(edge);path.append(edge[1])
    traces.append({**case,'actual':actual,'status':'Pass','trace_model':'instrumented diagnostic copy, outputs verified against untouched source',
                   'events':copy.deepcopy(events),'decisions':decisions,'path':path,'edges':edges})
(OUT/'traces_and_actual.json').write_text(json.dumps(traces,ensure_ascii=False,indent=2),encoding='utf-8')
# Select actual executable independent paths by exact rational row reduction.
pivots={};basis=[]
for row in traces:
    v=[Fraction(int(e in [tuple(x) for x in row['edges']])) for e in E]
    for pivot,b in sorted(pivots.items()):
        if v[pivot]:
            factor=v[pivot];v=[x-factor*y for x,y in zip(v,b)]
    nonzero=next((i for i,x in enumerate(v) if x),None)
    if nonzero is not None:
        factor=v[nonzero];pivots[nonzero]=[x/factor for x in v];basis.append(row)
assert len(basis)==11,len(basis)
graph={'model':'source-level, one decision per full if/elif expression; no exception edges',
       'nodes':N,'edges':E,'N':len(N),'E':len(E),'P':1,'V_edges':len(E)-len(N)+2,'decisions':len(ifs),'V_decisions':len(ifs)+1,
       'basis_rank':len(basis),'basis':[{'path_id':f'P{i+1:02}','case_id':r['id'],'input':r['input'],'expected_errors':r['expected_errors'],'path':r['path']} for i,r in enumerate(basis)],
       'source_decisions':[{'id':ids[n.lineno],'line':n.lineno,'expression':ast.unparse(n.test)} for n in ifs],
       'explicit_loops':sum(isinstance(n,(ast.For,ast.While,ast.AsyncFor)) for n in ast.walk(fn))}
(OUT/'CFG.json').write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf-8')

def logical_vector(case,d):
    p=case['input'];q=p.get('question');m=p.get('major_code');y=p.get('admission_year',2026);h=p.get('history_limit',5)
    if d=='D1':return [q is None,m is None]
    if d=='D4':return [len(q.strip())<1,len(q.strip())>500]
    if d=='D8':return [isinstance(y,bool),not isinstance(y,int),y!=2026]
    if d=='D9':return [isinstance(h,bool),not isinstance(h,int)]
    if d=='D10':return [0<=h,h<=10]
    raise ValueError(d)
mcdc=[]
for d,count in atoms.items():
    eligible=[r for r in traces if d in r['decisions']]
    for i in range(count):
        pair=None
        for a in eligible:
            av=logical_vector(a,d)
            for b in eligible:
                bv=logical_vector(b,d)
                if av[i]!=bv[i] and all(av[j]==bv[j] for j in range(count) if j!=i) and a['decisions'][d]!=b['decisions'][d]:
                    pair=[{'case_id':r['id'],'vector':logical_vector(r,d),'decision':r['decisions'][d],
                           'evaluated_conditions':{x['id']:x['value'] for x in r['events'] if x['kind']=='condition' and x['id'].startswith(d+'.')}} for r in (a,b)];break
            if pair:break
        infeasible=d=='D8' and i==0
        assert pair is not None or infeasible,(d,i)
        mcdc.append({'decision':d,'condition':chr(65+i),'method':'unique-cause, full logical truth values held fixed for other conditions',
                     'status':'Infeasible' if infeasible else 'Pass','pair':pair,
                     'explanation':'Nếu year là bool thì year != 2026 luôn True. Muốn riêng A đổi kết quả OR phải giữ B=False và C=False, điều này không thể với boolean.' if infeasible else 'Chỉ điều kiện mục tiêu đổi giá trị logic, các điều kiện còn lại giữ nguyên, kết quả quyết định đổi.'})
(OUT/'MCDC.json').write_text(json.dumps({'criteria':'unique-cause, logical vectors and actual short-circuit observations shown separately','conditions':mcdc},ensure_ascii=False,indent=2),encoding='utf-8')

dot=['digraph CFG {','graph [rankdir=TB,bgcolor="white",nodesep=0.25,ranksep=0.35,pad=0.2];','node [fontname="Arial",fontsize=11,style="rounded,filled",fillcolor="#F3F6FA",color="#68829B",margin="0.13,0.08"];','edge [fontname="Arial",fontsize=10,color="#526B82"];']
for node,(kind,label) in N.items():
    shape='diamond' if kind.startswith('D') else ('oval' if kind in ('entry','exit') else 'box')
    text=node+' '+(kind+'\\n' if kind.startswith('D') else '\\n')+label
    dot.append(f'{node} [shape={shape},label="{text}",fillcolor="'+('#E6EEF7' if kind.startswith('D') else '#F8FAFC')+'"];')
for a,b,label in E:dot.append(f'{a} -> {b} [label="{label}"];')
dot.append('}')
(OUT/'CFG.dot').write_text('\n'.join(dot),encoding='utf-8')
for ext in ('svg','png'):subprocess.run([DOT,'-T'+ext,str(OUT/'CFG.dot'),'-o',str(OUT/('CFG.'+ext))],check=True)
# Expanded CFG for actual short-circuit evaluations, kept separate from V=11.
AN=copy.deepcopy(N);AE=[e for e in E if e[0] not in ('N03','N09','N16','N18','N20')]
AN.update({'N03':('D1.A','question is None'),'N03B':('D1.B','major_code is None'),
 'N09':('D4.A','n < 1'),'N09B':('D4.B','n > 500'),
 'N16':('D8.A','isinstance(year, bool)'),'N16B':('D8.B','not isinstance(year, int)'), 'N16C':('D8.C','year != 2026'),
 'N18':('D9.A','isinstance(limit, bool)'),'N18B':('D9.B','not isinstance(limit, int)'),
 'N20':('D10.A','0 <= limit'),'N20B':('D10.B','limit <= 10')})
AE += [('N03','N03B','T'),('N03','N05','F'),('N03B','N04','T'),('N03B','N05','F'),
 ('N09','N10','T'),('N09','N09B','F'),('N09B','N10','T'),('N09B','N11','F'),
 ('N16','N17','T'),('N16','N16B','F'),('N16B','N17','T'),('N16B','N16C','F'),('N16C','N17','T'),('N16C','N18','F'),
 ('N18','N19','T'),('N18','N18B','F'),('N18B','N19','T'),('N18B','N20','F'),
 ('N20','N20B','T'),('N20','N21','F'),('N20B','N22','T'),('N20B','N21','F')]
assert len(AN)==28 and len(AE)==43
abasis=[];apivots={};atraces=[]
for r in traces:
    observed={x['id']:x['value'] for x in r['events']}
    path=['N01'];es=[]
    while path[-1]!='N22':
        node=path[-1];out=[e for e in AE if e[0]==node]
        if AN[node][0].startswith('D'):edge=next(e for e in out if e[2]==('T' if observed[AN[node][0]] else 'F'))
        else:assert len(out)==1;edge=out[0]
        es.append(edge);path.append(edge[1])
    atraces.append({'case_id':r['id'],'path':path,'edges':es})
    v=[Fraction(int(e in es)) for e in AE]
    for pivot,b in sorted(apivots.items()):
        if v[pivot]:
            factor=v[pivot];v=[x-factor*y for x,y in zip(v,b)]
    nz=next((i for i,x in enumerate(v) if x),None)
    if nz is not None:
        factor=v[nz];apivots[nz]=[x/factor for x in v];abasis.append(atraces[-1])
assert len(abasis)==16,len(abasis)
ag={'model':'short-circuit expanded, each atomic condition is one decision','nodes':AN,'edges':AE,'N':28,'E':43,'P':1,
 'decisions':16,'V_edges':43-28+2,'V_decisions':16+1,'executable_path_rank':len(abasis),'basis':abasis,'traces':atraces,
 'feasibility_constraint':'D1.A=False iff D2=True, since question is None and question is not None are complements. Abstract CFG permits inconsistent combinations. This one independent linear constraint reduces path-incidence rank from 17 to at most 16. The 16 observed independent paths attain that bound.'}
(OUT/'CFG_short_circuit.json').write_text(json.dumps(ag,ensure_ascii=False,indent=2),encoding='utf-8')
adot=dot[:4]
for node,(kind,label) in AN.items():
    shape='diamond' if kind.startswith('D') else ('oval' if kind in ('entry','exit') else 'box')
    adot.append(f'{node} [shape={shape},label="{node} '+(kind+'\\n' if kind.startswith('D') else '\\n')+label+'",fillcolor="'+('#E6EEF7' if kind.startswith('D') else '#F8FAFC')+'"];')
for a,b,label in AE:adot.append(f'{a} -> {b} [label="{label}"];')
adot.append('}');(OUT/'CFG_short_circuit.dot').write_text('\n'.join(adot),encoding='utf-8')
subprocess.run([DOT,'-Tsvg',str(OUT/'CFG_short_circuit.dot'),'-o',str(OUT/'CFG_short_circuit.svg')],check=True)
environment={'recorded_at':datetime.now(timezone.utc).astimezone().isoformat(),'python':sys.version,'platform':platform.platform(),
 'packages':{name:importlib.metadata.version(name) for name in ('pytest','pytest-cov','coverage')},
 'execution':'Local unit tests against frozen validators.py. No app server, database or model calls.','operator':'Codex hỗ trợ Lê Đức Anh','github_modified':False}
(OUT/'environment.json').write_text(json.dumps(environment,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'UnitTest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['Mã','Nội dung','Yêu cầu','Input JSON','Expected field/code','Actual JSON','Kết quả','Đường CFG'])
    for r in traces:writer.writerow([r['id'],r['title'],r['requirements'],json.dumps(r['input'],ensure_ascii=False),json.dumps(r['expected_errors'],ensure_ascii=False),json.dumps(r['actual'],ensure_ascii=False),r['status'],' → '.join(r['path'])])
print(json.dumps({'N':len(N),'E':len(E),'V':graph['V_edges'],'basis_rank':len(basis),'supplement':len(cases),'mcdc_pass':sum(x['status']=='Pass' for x in mcdc),'mcdc_infeasible':sum(x['status']=='Infeasible' for x in mcdc)}))
