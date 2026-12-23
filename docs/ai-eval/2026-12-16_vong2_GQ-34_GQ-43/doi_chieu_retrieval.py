import sys, json, csv, tempfile
from pathlib import Path
repo=Path(sys.argv[1]); sys.path.insert(0,str(repo))
from app.retrieval import text_from_upload, retrieve, expand_query_with_catalog
from app.database import initialize, db_connect
p=repo/'data'/'HCMUE_SPS_2026.txt'
text=text_from_upload(p.name,p.read_bytes())
db=Path(tempfile.mkdtemp())/'t.db'; initialize(db, repo/'data'/'majors_2026_HCMUE_SPS_DU_THAO.csv')
with db_connect(db) as c:
    cat=[(r['major_name'],r['major_code_7']) for r in c.execute("SELECT major_name, major_code_7 FROM majors WHERE admission_year=2026 AND campus_code='SPS'")]
qs={r['Mã câu hỏi']:r['Câu hỏi'].strip() for r in csv.DictReader(open(sys.argv[2],encoding='utf-8-sig'))}
out={}
for i in range(34,44):
    k=f'GQ-{i}'; m=retrieve(expand_query_with_catalog(qs[k],cat),text,catalog=cat)
    out[k]={'sections':[x['section'] for x in m],'excerpts':{x['section']:x['excerpt'] for x in m}}
    print(k,[x['section'] for x in m])
for k,sec,num in [('GQ-39','Đoạn 29','220'),('GQ-40','Đoạn 13','140'),('GQ-42','Đoạn 29','220')]:
    ex=out[k]['excerpts'].get(sec,'')
    j=ex.find(num); print(k,sec,'has',num,num in ex,'|',ex[max(0,j-160):j+20].replace('\n',' '))
json.dump(out,open(sys.argv[3],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
