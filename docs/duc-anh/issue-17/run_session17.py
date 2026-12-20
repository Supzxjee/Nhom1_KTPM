"""13 integration cases for issue #17. No provider calls or production writes.

Run: python run_session17.py --source PATH_TO_SNAPSHOT --out NEW_RESULT_DIRECTORY
"""
import argparse, base64, hashlib, importlib, json, os, platform, sys, tempfile, time, traceback
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
from contextlib import contextmanager

P=argparse.ArgumentParser()
P.add_argument('--source',required=True)
P.add_argument('--out',required=True)
args=P.parse_args()
SRC=Path(args.source).resolve(); OUT=Path(args.out).resolve()
OUT.mkdir(parents=True,exist_ok=True); (OUT/'evidence').mkdir(exist_ok=True)
sys.path.insert(0,str(SRC))
os.environ.update(LLM_MODE='mock',AUTO_SEED='0',TEAM_USERNAME='qa-session-group',
                  TEAM_PASSWORD='synthetic-session-password',ADMIN_TOKEN='synthetic-admin-token')
for k in ('OPENAI_API_KEY','GEMINI_API_KEY','LLM_API_KEY','LLM_API_URL','LLM_MODEL'):
    os.environ[k]=''
from fastapi.testclient import TestClient
main=importlib.import_module('app.main')
original_answer=main.answer
AUTH=('qa-session-group','synthetic-session-password')
DOC='Ngành Sư phạm Toán học mã 7140209, nguồn QA tổng hợp.\n\nNgành Giáo dục Tiểu học mã 7140202, nguồn QA tổng hợp.'

def now(): return datetime.now(timezone.utc).astimezone().isoformat()

# Freeze design and Expected BEFORE executing requests.
DESIGN=[
('Tạo phiên mới rỗng','FR-04.01','Không có phiên chuẩn bị trước.','POST /api/sessions, sau đó GET messages và favorites của mã vừa nhận.',
 '201, session_id là UUID hợp lệ. Hai GET trả 200, messages=[] và items=[].'),
('Tạo nhiều phiên không trùng mã','FR-04.01','DB riêng cho ca.','Tạo liên tiếp 20 phiên, kiểm tra UUID, mã duy nhất và dữ liệu rỗng của từng phiên.',
 '20 lần trả 201, 20 UUID phân biệt, mọi lịch sử và danh sách quan tâm đều rỗng.'),
('Lưu đúng cặp hội thoại, thứ tự và nguồn','FR-04.02; FR-01.08','Có tài liệu QA active và mô hình mock.','Tạo phiên, gửi hai câu hỏi phân biệt, đọc lịch sử hai lần.',
 'Mỗi chat trả 200. Lịch sử gồm đúng 4 tin theo user→assistant→user→assistant, đúng nội dung, nguồn và document_version_id đã trả. Đọc lại giữ nguyên.'),
('Tách lịch sử và ngành quan tâm giữa hai phiên','FR-04.02; FR-03.01; FR-03.04','Hai phiên A và B độc lập.','Chat A1, B1, A2, lưu 7140209 tại A và 7140202 tại B, đọc từng phiên.',
 'A chỉ có 4 tin của A và ngành 7140209. B chỉ có 2 tin của B và ngành 7140202. Không trộn dữ liệu.'),
('history_limit=0 không gửi tin cũ và không xóa lịch sử','VAL-04; FR-04.04; FR-01.08','Phiên có 4 tin đã được tạo qua chat.','Chụp 4 tin cũ, gửi câu mới với history_limit=0, quan sát đối số history tại ranh giới gọi mô hình, đọc lịch sử.',
 'history truyền cho hàm answer là []. Chat 200, 4 tin cũ giữ nguyên và thêm đúng 2 tin mới, tổng 6.'),
('history_limit=1 và 3 tính theo tin nhắn','FR-04.04; VAL-04','Mỗi lượt con dùng phiên riêng có 6 tin cũ.','Lần lượt gửi history_limit=1 và 3, so history gửi cho answer với 1 hoặc 3 tin cuối trước lượt mới.',
 'Mỗi chat 200. history đúng 1 hoặc 3 tin gần nhất theo thứ tự cũ→mới, có thể bắt đầu bằng assistant. Không lấy 1 hoặc 3 cặp.'),
('Mặc định 5, giới hạn 10 và ít tin hơn giới hạn','FR-04.04; VAL-04','Mỗi lượt con dùng phiên riêng.','Chuẩn bị 8 tin rồi bỏ history_limit, chuẩn bị 12 tin rồi đặt 10, chuẩn bị 2 tin rồi đặt 10.',
 'Ba chat 200. history lần lượt đúng 5, 10 và 2 tin cuối theo thứ tự cũ→mới. Không thêm tin giả khi số tin cũ ít hơn giới hạn.'),
('Xóa lịch sử giữ phiên, ngành và phiên khác','FR-04.03; FR-04.01; FR-03.04','A và B đều có hội thoại và một ngành quan tâm.','Chụp dữ liệu hai phiên, DELETE lịch sử A, kiểm tra A/B, xóa lại A rồi chat tiếp vào A.',
 'DELETE 204 không body. A rỗng nhưng giữ ngành, B giữ nguyên lịch sử/ngành. Xóa lại 204. Chat tiếp A 200 với cùng mã, lịch sử mới chỉ có 2 tin mới.'),
('Phiên không tồn tại','FR-04.02; FR-04.03; FR-01.08','UUID hợp lệ nhưng chưa tạo, có một phiên đối chứng đã chat.','GET và DELETE messages của UUID không tồn tại, POST chat dùng UUID đó, đối chiếu phiên thật trước/sau.',
 'Cả 3 trả 404 SESSION_NOT_FOUND, field=session_id, không gọi answer, không đổi dữ liệu phiên đối chứng.'),
('Thiếu thông tin đăng nhập','NFR-02','Bật tài khoản nhóm QA, có phiên đối chứng.','Không gửi Authorization khi GET /, /docs, /openapi.json, /api/majors, GET/DELETE messages, POST sessions và POST chat.',
 'Tất cả trả 401 TEAM_LOGIN_REQUIRED, có WWW-Authenticate Basic và Cache-Control no-store. Không đổi DB và không gọi answer.'),
('Đăng nhập sai hoặc header không hợp lệ','NFR-02','Bật tài khoản nhóm QA.','POST sessions bằng sai mật khẩu, sai tên, Basic base64 lỗi, Basic thiếu dấu hai chấm và Bearer giả.',
 'Mọi biến thể trả 401 TEAM_LOGIN_REQUIRED, có yêu cầu Basic, không tạo phiên và không gọi answer.'),
('Đăng nhập đúng bằng tài khoản nhóm','NFR-02; FR-04.01; FR-04.02','Bật tài khoản chung QA.','Dùng Basic đúng, mở /, /docs, /openapi.json và danh mục, tạo phiên, chat rồi đọc lịch sử.',
 'Trang/docs/schema/danh mục 200, tạo phiên 201, chat và lịch sử 200 với đúng cặp tin. Kiểm tra tài khoản chung, không suy ra phân quyền cá nhân.'),
('Health công khai và không lộ bí mật','NFR-02; NFR-01; NFR-03','Bật tài khoản nhóm QA và token quản trị giả.','GET /health không đăng nhập và bằng header sai. Đối chiếu JSON với cấu hình thử.',
 'Cả hai trả 200, ok=true, llm_mode=mock, llm_configured=true. Không chứa giá trị mật khẩu/token hoặc trường khóa bí mật. Không đổi DB và không gọi answer.')
]
design=[]
for i,(title,req,pre,steps,expected) in enumerate(DESIGN,1):
    design.append({'id':f'TC-SESSION-{i:03}','title':title,'requirements':req,'priority':'High' if i in (4,8,9,10,11,12) else 'Medium',
                   'preconditions':pre+' Tài khoản nhóm thử đã bật, DB tạm riêng cho ca, nguồn QA tổng hợp active.',
                   'steps':steps,'expected':expected,'execution_type':'API tự động cục bộ, TestClient ASGI, mô hình mock',
                   'operator':'Codex hỗ trợ Lê Đức Anh nhận làm thay phần Thảo','reviewer':'Lê Đức Anh','manual_status':'Not Run'})
(OUT/'design_before_run.json').write_text(json.dumps({'frozen_at':now(),'cases':design},ensure_ascii=False,indent=2),encoding='utf-8')

class Env:
    def __init__(self,client,db):
        self.c=client; self.db=db; self.events=[]; self.calls=[]; self.checks=[]; self.ver=None
    def check(self,condition,label,actual=None):
        self.checks.append({'assertion':label,'passed':bool(condition),'actual':actual})
        if not condition: raise AssertionError(label+' '+repr(actual))
    def req(self,method,url,*,auth='valid',**kw):
        a=AUTH if auth=='valid' else (None if auth=='missing' else auth)
        start=time.perf_counter()
        r=self.c.request(method,url,auth=a,**kw)
        try: body=r.json()
        except ValueError: body={'body_bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest(),'content_type':r.headers.get('content-type')}
        self.events.append({'time':now(),'method':method,'url':url,'auth_mode':'missing' if a is None else ('valid' if a==AUTH else 'invalid'),
            'json':kw.get('json'),'file_fixture':'qa_source.txt' if 'files' in kw else None,
            'status':r.status_code,'elapsed_ms':round((time.perf_counter()-start)*1000,3),
            'response':body,'response_headers':{k:v for k,v in r.headers.items() if k.lower() in ('www-authenticate','cache-control','content-type')},
            'response_body_bytes':len(r.content)})
        return r
    def session(self):
        r=self.req('POST','/api/sessions'); self.check(r.status_code==201,'Tạo phiên HTTP 201',r.status_code)
        return r.json()['session_id']
    def msgs(self,s):
        r=self.req('GET',f'/api/sessions/{s}/messages'); self.check(r.status_code==200,'Đọc lịch sử HTTP 200',r.status_code)
        return r.json()['messages']
    def favs(self,s):
        r=self.req('GET',f'/api/sessions/{s}/favorites'); self.check(r.status_code==200,'Đọc ngành HTTP 200',r.status_code)
        return r.json()['items']
    def fav(self,s,code):
        r=self.req('POST',f'/api/sessions/{s}/favorites',json={'major_code':code});self.check(r.status_code==200,'Lưu ngành 200',r.status_code)
    def chat(self,s,q,limit=0):
        data={'session_id':s,'question':q}
        if limit is not None: data['history_limit']=limit
        r=self.req('POST','/api/chat',json=data);self.check(r.status_code==200,'Chat HTTP 200',r.status_code)
        return r.json()
    def seed(self,s,n,prefix='A'):
        for i in range(n): self.chat(s,f'Sư phạm Toán học lượt {prefix}{i+1}')
    def dbstate(self):
        import sqlite3
        c=sqlite3.connect(self.db)
        try:
            return {t:c.execute(f'SELECT * FROM {t} ORDER BY rowid').fetchall() for t in ('sessions','messages','favorites')}
        finally:
            c.close()
    def unauthorized(self,r):
        self.check(r.status_code==401,'HTTP 401',r.status_code)
        self.check(r.json()['error']['code']=='TEAM_LOGIN_REQUIRED','TEAM_LOGIN_REQUIRED',r.json())
        self.check(r.headers.get('www-authenticate','').startswith('Basic '),'Có WWW-Authenticate Basic')
        self.check(r.headers.get('cache-control')=='no-store','Không cache phản hồi đăng nhập')

@contextmanager
def environment():
    with tempfile.TemporaryDirectory(prefix='session17_') as temp:
        db=Path(temp)/'qa.db'; os.environ['DB_PATH']=str(db)
        with TestClient(main.create_app()) as c:
            e=Env(c,db)
            def spy(question,retrieved,settings,history=None):
                e.calls.append({'time':now(),'question':question,'history':json.loads(json.dumps(history)),'mode':settings.llm_mode})
                return original_answer(question,retrieved,settings,history=history)
            main.answer=spy
            r=e.req('POST','/api/admin/documents',headers={'X-Admin-Token':'synthetic-admin-token'},
                    files={'file':('qa_source.txt',DOC.encode('utf-8'),'text/plain')},data={'source_id':'QA-SESSION-17'})
            e.check(r.status_code==201,'Chuẩn bị nguồn QA 201',r.status_code);e.ver=r.json()['version_id']
            for suffix,body in [('verify',{'confirmed':True}),('activate',None)]:
                r=e.req('POST',f'/api/admin/documents/{e.ver}/{suffix}',headers={'X-Admin-Token':'synthetic-admin-token'},**({'json':body} if body else {}))
                e.check(r.status_code==200,'Chuẩn bị '+suffix+' 200',r.status_code)
            try: yield e
            finally: main.answer=original_answer

def f1(e):
    from uuid import UUID
    s=e.session();e.check(str(UUID(s))==s,'UUID hợp lệ',s)
    e.check(e.msgs(s)==[],'Lịch sử ban đầu rỗng');e.check(e.favs(s)==[],'Ngành ban đầu rỗng')
def f2(e):
    from uuid import UUID
    ids=[e.session() for _ in range(20)]
    e.check(len(set(ids))==20,'20 mã khác nhau',ids)
    e.check(all(str(UUID(s))==s for s in ids),'20 UUID hợp lệ')
    for s in ids: e.check(e.msgs(s)==[] and e.favs(s)==[],'Phiên mới không có dữ liệu',s)
def f3(e):
    s=e.session();q1='Sư phạm Toán học lượt A1';q2='Sư phạm Toán học lượt A2'
    r1=e.chat(s,q1);r2=e.chat(s,q2);m=e.msgs(s)
    e.check([(x['role'],x['content']) for x in m]==[('user',q1),('assistant',r1['answer']),('user',q2),('assistant',r2['answer'])],'Đúng bốn tin và thứ tự')
    e.check(len({x['message_id'] for x in m})==4,'message_id không trùng')
    e.check(all(x['document_version_id']==e.ver for x in m),'Giữ phiên bản trên từng tin')
    e.check(m[0]['citations']==[] and m[2]['citations']==[],'Tin user không tự gán nguồn')
    e.check(bool(r1['citations']) and bool(r2['citations']),'Fixture có nguồn thực để đối chiếu')
    e.check(m[1]['citations']==r1['citations'] and m[3]['citations']==r2['citations'],'Giữ nguyên citations trả về')
    e.check(e.msgs(s)==m,'Đọc lặp không làm thay đổi lịch sử')
def f4(e):
    a=e.session();b=e.session()
    ra1=e.chat(a,'Sư phạm Toán học lượt A1');rb=e.chat(b,'Sư phạm Toán học lượt B1');ra2=e.chat(a,'Sư phạm Toán học lượt A2')
    e.fav(a,'7140209');e.fav(b,'7140202')
    ma=e.msgs(a);mb=e.msgs(b)
    e.check([x['content'] for x in ma]==['Sư phạm Toán học lượt A1',ra1['answer'],'Sư phạm Toán học lượt A2',ra2['answer']],'A chỉ có tin A')
    e.check([x['content'] for x in mb]==['Sư phạm Toán học lượt B1',rb['answer']],'B chỉ có tin B')
    e.check([x['major_code'] for x in e.favs(a)]==['7140209'],'Ngành của A')
    e.check([x['major_code'] for x in e.favs(b)]==['7140202'],'Ngành của B')
def f5(e):
    s=e.session();e.seed(s,2);before=e.msgs(s)
    r=e.chat(s,'Sư phạm Toán học lượt mới',0)
    e.check(e.calls[-1]['history']==[],'Không gửi tin cũ',e.calls[-1]['history'])
    after=e.msgs(s);e.check(len(after)==6 and after[:4]==before,'Giữ 4 tin cũ, thêm đúng 2 tin',len(after))
    e.check(after[-1]['content']==r['answer'],'Lưu câu trả lời mới')
def f6(e):
    for limit in (1,3):
        s=e.session();e.seed(s,3,prefix=f'L{limit}-');before=e.msgs(s)
        e.chat(s,'Sư phạm Toán học giới hạn tin',limit)
        expected=[{k:x[k] for k in ('role','content')} for x in before[-limit:]]
        e.check(e.calls[-1]['history']==expected,f'Đúng {limit} tin cuối theo thứ tự',e.calls[-1]['history'])
        e.check(len(e.msgs(s))==8,'Không mất lịch sử do giới hạn')
def f7(e):
    for n,limit,count in ((4,None,5),(6,10,10),(1,10,2)):
        s=e.session();e.seed(s,n,prefix=f'N{n}-');before=e.msgs(s)
        e.chat(s,'Sư phạm Toán học kiểm tra mặc định',limit)
        expected=[{k:x[k] for k in ('role','content')} for x in before[-count:]]
        e.check(e.calls[-1]['history']==expected,f'Giới hạn {limit}, đúng {count} tin',len(e.calls[-1]['history']))
        e.check(len(e.msgs(s))==n*2+2,'Giới hạn không xóa lịch sử')
def f8(e):
    a=e.session();b=e.session();e.seed(a,2);e.seed(b,1,prefix='B')
    e.fav(a,'7140209');e.fav(b,'7140202');fa=e.favs(a);fb=e.favs(b);mb=e.msgs(b)
    r=e.req('DELETE',f'/api/sessions/{a}/messages');e.check(r.status_code==204 and not r.content,'Xóa 204 không body')
    e.check(e.msgs(a)==[],'A đã xóa hết tin');e.check(e.favs(a)==fa,'Giữ ngành A')
    e.check(e.msgs(b)==mb and e.favs(b)==fb,'B không thay đổi')
    r=e.req('DELETE',f'/api/sessions/{a}/messages');e.check(r.status_code==204 and not r.content,'Xóa lại lịch sử rỗng 204')
    e.chat(a,'Sư phạm Toán học sau xóa',10)
    e.check(e.calls[-1]['history']==[],'Không gửi tin đã xóa')
    e.check(len(e.msgs(a))==2 and e.favs(a)==fa,'Phiên A tiếp tục dùng và giữ ngành')
def f9(e):
    real=e.session();e.seed(real,1);before=e.dbstate();s=str(uuid4());calls=len(e.calls)
    for method,url,kw in [('GET',f'/api/sessions/{s}/messages',{}),('DELETE',f'/api/sessions/{s}/messages',{}),('POST','/api/chat',{'json':{'session_id':s,'question':'Sư phạm Toán học','history_limit':0}})]:
        r=e.req(method,url,**kw);e.check(r.status_code==404,'Phiên không có trả 404',r.status_code)
        e.check(r.json()['error']['code']=='SESSION_NOT_FOUND' and r.json()['error']['field']=='session_id','Lỗi chỉ đúng trường phiên',r.json())
    e.check(e.dbstate()==before,'DB phiên đối chứng giữ nguyên');e.check(len(e.calls)==calls,'Không gọi answer cho phiên sai')
def f10(e):
    s=e.session();e.seed(s,1);before=e.dbstate();calls=len(e.calls)
    paths=[('GET',p,{}) for p in ('/','/docs','/openapi.json','/api/majors',f'/api/sessions/{s}/messages')]
    paths += [('DELETE',f'/api/sessions/{s}/messages',{}),('POST','/api/sessions',{}),('POST','/api/chat',{'json':{'session_id':s,'question':'Sư phạm Toán học'}})]
    for method,url,kw in paths:e.unauthorized(e.req(method,url,auth='missing',**kw))
    e.check(e.dbstate()==before,'Thiếu đăng nhập không đổi DB');e.check(len(e.calls)==calls,'Không gọi answer')
def f11(e):
    before=e.dbstate()
    for auth in ((AUTH[0],'wrong'),('wrong',AUTH[1])): e.unauthorized(e.req('POST','/api/sessions',auth=auth))
    for header in ('Basic !!!','Basic '+base64.b64encode(b'no-colon').decode(),'Bearer synthetic-invalid'):
        e.unauthorized(e.req('POST','/api/sessions',auth='missing',headers={'Authorization':header}))
    e.check(e.dbstate()==before,'Sai đăng nhập không tạo phiên');e.check(e.calls==[],'Không gọi answer')
def f12(e):
    for path in ('/','/docs','/openapi.json','/api/majors'):
        r=e.req('GET',path);e.check(r.status_code==200,'Đúng đăng nhập truy cập '+path,r.status_code)
    s=e.session();q='Sư phạm Toán học đăng nhập đúng';r=e.chat(s,q);m=e.msgs(s)
    e.check([(x['role'],x['content']) for x in m]==[('user',q),('assistant',r['answer'])],'Đúng đăng nhập dùng phiên và chat')
def f13(e):
    before=e.dbstate()
    for headers in ({},{'Authorization':'Basic !!!'}):
        r=e.req('GET','/health',auth='missing',headers=headers);e.check(r.status_code==200,'Health công khai HTTP 200',r.status_code)
        j=r.json();e.check(j.get('ok') is True and j.get('llm_mode')=='mock' and j.get('llm_configured') is True,'Health phản ánh chế độ mock',j)
        e.check(all(secret not in r.text for secret in (AUTH[1],'synthetic-admin-token')),'Không lộ giá trị bí mật giả')
        e.check(not any(k in j for k in ('password','admin_token','gemini_api_key','openai_api_key','llm_api_key')),'Không trả trường bí mật')
    e.check(e.dbstate()==before and e.calls==[],'Health không đổi dữ liệu và không gọi answer')

results=[]
started=now()
for case,fn in zip(design,(f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12,f13)):
    start=now();e=None;error=None
    try:
        with environment() as e: fn(e)
    except Exception as ex: error={'type':type(ex).__name__,'message':str(ex),'traceback':traceback.format_exc()}
    result={**case,'started_at':start,'ended_at':now(),'status':'Fail' if error else 'Pass',
            'checks':e.checks if e else [],'requests':e.events if e else [],'model_boundary_calls':e.calls if e else [],'error':error}
    result['actual']=('Đạt '+str(sum(c['passed'] for c in result['checks']))+' kiểm tra. '+str(len(result['requests']))+' request, '+str(len(result['model_boundary_calls']))+' lần gọi hàm answer ở chế độ mock.') if not error else error['message']
    path=OUT/'evidence'/(case['id']+'.json');path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    results.append({k:v for k,v in result.items() if k not in ('checks','requests','model_boundary_calls','error')})
    results[-1]['evidence']='evidence/'+path.name
    results[-1]['check_count']=len(result['checks'])
    print(case['id'],result['status'],len(result['checks']),flush=True)
env={'started_at':started,'ended_at':now(),'python':sys.version,'platform':platform.platform(),
     'packages':{},'execution':'TestClient ASGI cục bộ, DB tạm riêng từng ca, mô hình mock, có spy tại ranh giới answer',
     'production_requests':0,'provider_requests':0,'manual_cases_executed':0,'operator':'Codex hỗ trợ Lê Đức Anh','real_credentials_used':False,
     'source_files':{str(p.relative_to(SRC)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
import importlib.metadata
for name in ('fastapi','httpx','pydantic','starlette','python-dotenv','pypdf'): env['packages'][name]=importlib.metadata.version(name)
(OUT/'environment.json').write_text(json.dumps(env,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
raise SystemExit(1 if any(r['status']=='Fail' for r in results) else 0)
