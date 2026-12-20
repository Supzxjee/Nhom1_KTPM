import os,sys,json,datetime,tempfile,pathlib,hashlib,uuid
from pathlib import Path
from fastapi.testclient import TestClient
sys.path.insert(0,os.getcwd())
out=Path(__file__).resolve().parents[1]
run_dir=out/'ChayLai'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
run_dir.mkdir()
print('Log:',run_dir)
cfg=(out/'ThietKe/EP_BVA.json').read_bytes()
td=tempfile.TemporaryDirectory()
os.environ.update(DB_PATH=td.name+'/qa.db',LLM_MODE='mock',AUTO_SEED='0',TEAM_USERNAME='',TEAM_PASSWORD='')
import app.main as m
from app.database import db_connect
orig=m.answer
def observe(question,retrieved,settings,history=None):
 calls.append(dict(question=question,history=history,segments=[a['section'] for a in retrieved]))
 return orig(question,retrieved,settings,history)
m.answer=observe
def now():return datetime.datetime.now().astimezone().isoformat(timespec='milliseconds')
with TestClient(m.app) as c:
 path=m.app.state.settings.db_path
 with db_connect(path) as db:
  db.execute("INSERT INTO document_versions(version_id,dataset_id,source_id,filename,status,text_content) VALUES ('QA-01','SPS_2026','QA','qa.txt','active','Toán 7140209 chỉ tiêu giả lập phục vụ kiểm thử. AB SPS')")
 for case in json.loads(cfg)['cases']:
  i=case['id']
  if len(sys.argv)>1 and sys.argv[1]!=i:continue
  calls=[]
  rec=dict(id=i,at=now(),version=m.app.version,environment='TestClient, SQLite tạm, mock, QA-01',plan_sha256=hashlib.sha256(cfg).hexdigest())
  route=case['route']
  body=case['data'].copy()
  checks={}
  if route=='get':
   url='/api/majors/'+body['major_code']+'?year='+str(case['year'])
   r=c.get(url)
  else:
   sid=c.post('/api/sessions').json()['session_id']
   url='/api/sessions/'+sid+'/favorites' if route=='fav' else '/api/chat'
   old=[]
   if case['group']=='H':
    with db_connect(path) as db:
     for k in range(1,13):
      role='user' if k%2 else 'assistant'
      old.append(dict(role=role,content='M%02d'%k))
      db.execute("INSERT INTO messages(message_id,session_id,role,content,document_version_id,created_at) VALUES (?,?,?,?,?,?)",(str(uuid.uuid4()),sid,role,old[-1]['content'],'QA-01','2026-01-01 00:00:00'))
   if route=='chat':body['session_id']=sid
   rec.update(request=body,before=old)
   r=c.post(url,json=body)
  a=r.json()
  rec.update(url=str(r.request.url),method=r.request.method,status=r.status_code,response=a,calls=calls)
  checks['HTTP']=r.status_code==case['status']
  detail=str(r.status_code)
  if case['status']!=200:
   er=a.get('error',{})
   detail+=' '+er.get('code','?')+' ('+str(er.get('field'))+'). '+er.get('message','')
   checks['field']=str(er.get('field')).split('.')[-1]==case['field']
   checks['message']=bool(er.get('message') and er.get('code'))
   checks['no_call']=not calls
   if i=='TC-DA-013':checks['extra']=er.get('code')=='INVALID_REQUEST'
   if case['status']==404:checks['code']=er.get('code')=='MAJOR_NOT_FOUND'
   if i=='TC-DA-021':checks['suffix']='7' in er.get('message','')
  elif route=='get':
   checks['major']=all(a.get(k)==v for k,v in dict(official_program_code='7140209',major_code_7='7140209',major_name='Sư phạm Toán học',campus_code='SPS',admission_year=2026).items()) and bool(a.get('dataset_status'))
   detail+=' '+str([a.get(k) for k in ('official_program_code','major_name','campus_code','admission_year','dataset_status')])
  if route=='fav':
   fav=c.get(url)
   rec['after']=fav.json()
   checks['unchanged']=fav.status_code==200 and rec['after']['items']==[]
   detail+=' Còn '+str(len(rec['after']['items']))+' mục.'
  if route=='chat':
   after=c.get('/api/sessions/'+sid+'/messages').json()['messages']
   rec['after']=after
   msgs=[{k:x[k] for k in ['role','content']} for x in after]
   target=old.copy()
   if case['status']==200:
    checks['body']=a.get('session_id')==sid and bool(a.get('answer')) and isinstance(a.get('citations'),list) and a.get('mode')=='mock' and a.get('document_version_id')=='QA-01'
    target.extend([dict(role='user',content=body['question'].strip()),dict(role='assistant',content=a.get('answer'))])
    checks['metadata']=len(after)>=2 and after[-1]['citations']==a.get('citations') and all(z['document_version_id']=='QA-01' for z in after[-2:])
    checks['question']=len(calls)==1 and calls[0]['question']==body['question'].strip()
    limit=case['limit'] or 0
    hist=calls[0]['history'] if calls else []
    checks['history']=hist==(old[-limit:] if limit else [])
    detail+=f". {len(body['question'].strip())} ký tự. "+str(len(hist))+' tin cũ gửi đi'+(' ('+hist[0]['content']+'…'+hist[-1]['content']+')' if hist else '')+'.'
   checks['stored']=msgs==target
   detail+=f' {len(calls)} lần gọi hàm trả lời. {len(after)} tin sau thử.'
  rec.update(checks=checks,actual=detail,result='Pass' if all(checks.values()) else 'Fail',end=now())
  print(i,rec['result'],[k for k,v in checks.items() if not v])
  (run_dir/(i+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')

