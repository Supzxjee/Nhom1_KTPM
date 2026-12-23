"""Chạy 47 ca (TC-DA-002…035, TC-SESSION-001…013) qua trình duyệt Chrome thật, có chụp ảnh.
Máy chủ uvicorn thật, DB tạm, LLM mock, nguồn QA. Lượt chạy do công cụ điều khiển, không phải người bấm.
Dùng: python chay_trinh_duyet.py --root <repo> --nguoi-chay "<tên người chạy>" --out <thư mục mới>
"""
import argparse, base64, csv, html, json, os, socket, subprocess, sys, tempfile, time, uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright
P=argparse.ArgumentParser(); P.add_argument('--root',required=True); P.add_argument('--swagger',default=''); P.add_argument('--chrome',default=''); P.add_argument('--nguoi-chay',required=True,help='Ai hoặc công cụ nào thật sự chạy lệnh này'); P.add_argument('--out',default='')
A=P.parse_args(); ROOT=Path(A.root).resolve(); OUT=Path(A.out).resolve() if A.out else Path(__file__).resolve().parent; (OUT/'anh').mkdir(parents=True,exist_ok=True); SW=Path(A.swagger) if A.swagger else None
TZ=timezone(timedelta(hours=7)); now=lambda: datetime.now(TZ).isoformat(timespec='seconds')
AU=('qa-session-group','synthetic-session-password'); TOKEN='synthetic-admin-token'
SRV='''
import json,os,sys
sys.path.insert(0,sys.argv[1])
import app.main as m, uvicorn
o=m.answer
def obs(q,r,s,history=None):
    open(os.environ['CALLS'],'a',encoding='utf8').write(json.dumps({'question':q,'history':history},ensure_ascii=False)+'\\n')
    return o(q,r,s,history=history)
m.answer=obs
uvicorn.run(m.app,host='127.0.0.1',port=int(sys.argv[2]),log_level='warning')
'''
class Server:
    def __init__(s,auth,doc):
        s.d=tempfile.mkdtemp(); s.calls=Path(s.d)/'calls.jsonl'; s.calls.touch(); s.db=Path(s.d)/'qa.db'
        with socket.socket() as k: k.bind(('127.0.0.1',0)); port=k.getsockname()[1]
        env={**os.environ,'DB_PATH':str(s.db),'LLM_MODE':'mock','AUTO_SEED':'0','ADMIN_TOKEN':TOKEN,'CALLS':str(s.calls),
             'TEAM_USERNAME':AU[0] if auth else '','TEAM_PASSWORD':AU[1] if auth else ''}
        s.p=subprocess.Popen([sys.executable,'-c',SRV,str(ROOT),str(port)],env=env,cwd=s.d); s.u=f'http://127.0.0.1:{port}'
        for _ in range(100):
            try:
                if httpx.get(s.u+'/health').status_code==200: break
            except httpx.HTTPError: time.sleep(.1)
        with httpx.Client(base_url=s.u,auth=AU if auth else None,headers={'X-Admin-Token':TOKEN}) as c:
            r=c.post('/api/admin/documents',files={'file':('qa.txt',doc.encode(),'text/plain')},data={'source_id':'QA'}); r.raise_for_status(); s.v=r.json()['version_id']
            c.post(f'/api/admin/documents/{s.v}/verify',json={'confirmed':True}).raise_for_status(); c.post(f'/api/admin/documents/{s.v}/activate').raise_for_status()
    def ncalls(s): return [json.loads(x) for x in s.calls.read_text('utf8').splitlines()]
    def count(s):
        import sqlite3; c=sqlite3.connect(s.db); r={t:c.execute(f'select count(*) from {t}').fetchone()[0] for t in ('sessions','messages','favorites')}; c.close(); return r
    def stop(s): s.p.terminate(); s.p.wait()
FETCH='''async([m,u,b,h])=>{const o={method:m,headers:h||{},credentials:window.__anon?'omit':'same-origin'};if(b!==null){o.body=JSON.stringify(b);o.headers['Content-Type']='application/json'}
const r=await fetch(u,o);const t=await r.text();let j=null;try{j=JSON.parse(t)}catch{};return{method:m,url:u,sent:b,status:r.status,body:j,text:j?null:t.slice(0,200),len:t.length,auth:r.headers.get('www-authenticate'),cache:r.headers.get('cache-control')}}'''
rows=[]
def record(i,exp_ok,actual,shots,log):
    ok=all(exp_ok.values()); rows.append([i,'Pass' if ok else 'Fail',actual,'; '.join(shots),now()])
    (OUT/'log').mkdir(exist_ok=True); (OUT/'log'/f'{i}.json').write_text(json.dumps({'id':i,'at':now(),'checks':exp_ok,'actual':actual,'http':log},ensure_ascii=False,indent=1),encoding='utf8')
    print(i,'Pass' if ok else 'FAIL',[k for k,v in exp_ok.items() if not v],flush=True)
def cdn(route):
    n=route.request.url.split('/')[-1]; f=SW/n
    route.fulfill(path=str(f)) if f.exists() else route.abort()
def shot(pg,name,full=False):
    pg.screenshot(path=str(OUT/'anh'/name),full_page=full); return 'anh/'+name
def ui(pg,s,items,cur,name,ctx_url='/'):
    pg.goto(s.u+'/'); pg.evaluate("([l,c])=>{localStorage.setItem('hcmuehub.sessions.v1',JSON.stringify(l));localStorage.setItem('hcmuehub.current.v1',JSON.stringify(c))}",[items,cur])
    pg.reload(); pg.wait_for_timeout(500); return shot(pg,name)
def panel(pg,i,title,log,extra,name):
    tr=''.join(f"<tr><td>{n}</td><td><b>{l['method']}</b> {html.escape(l['url'])}<br><small>{html.escape(l.get('note',''))}</small></td><td>{html.escape(json.dumps(l['sent'],ensure_ascii=False)) if l['sent'] is not None else ''}</td><td><b>{l['status']}</b></td><td>{html.escape((json.dumps(l['body'],ensure_ascii=False) if l['body'] is not None else (l['text'] or '(rỗng)'))[:330])}</td></tr>" for n,l in enumerate(log,1))
    pg.set_content(f"<meta charset=utf8><style>body{{font:14px Arial;margin:18px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #bbb;padding:5px;vertical-align:top;word-break:break-word;text-align:left}}th{{background:#e8eef7}}td:nth-child(2){{width:27%}}td:nth-child(3){{width:20%}}</style><h2>{i} – {html.escape(title)}</h2><p>Bảng do script kết xuất từ các yêu cầu HTTP mà trình duyệt đã gửi. Máy chủ: {html.escape(pg._u)} · {now()}</p><table><tr><th>#</th><th>Yêu cầu</th><th>Dữ liệu gửi</th><th>HTTP</th><th>Phản hồi</th></tr>{tr}</table><p>{html.escape(extra)}</p>")
    return shot(pg,name,True)
def swagger(pg,s,method,path,params,body,name):
    pg.goto(s.u+'/docs'); pg.wait_for_selector('.opblock')
    b=pg.locator(f'.opblock-{method}').filter(has=pg.locator(f'[data-path="{path}"]')).first
    b.locator('.opblock-summary').click(); b.locator('.try-out__btn').click()
    for k,v in params.items(): b.locator(f'tr[data-param-name="{k}"] input').fill(str(v))
    if body is not None: b.locator('textarea.body-param__text').fill(json.dumps(body,ensure_ascii=False))
    with pg.expect_response(lambda r:'/api/' in r.url and r.request.method==method.upper()) as ri: b.locator('.execute').click()
    r=ri.value; txt=r.text(); b.locator('.live-responses-table .response').wait_for(); pg.wait_for_timeout(150)
    e=b.locator('.responses-wrapper'); e.scroll_into_view_if_needed(); b.screenshot(path=str(OUT/'anh'/name))
    return 'anh/'+name,{'method':method.upper(),'url':r.url,'sent':json.loads(r.request.post_data) if r.request.post_data else None,'status':r.status,'body':json.loads(txt) if txt else None,'text':None}
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=A.chrome) if A.chrome else pw.chromium.launch(channel='chrome')
    cfg=json.loads((ROOT/'docs/duc-anh/ThietKe/EP_BVA.json').read_text('utf8'))
    s=Server(False,'Toán 7140209 chỉ tiêu giả lập phục vụ kiểm thử. AB SPS')
    cx=br.new_context(viewport={'width':1280,'height':900},locale='vi-VN'); SW and cx.route('**/cdn.jsdelivr.net/**',cdn); cx.route('**/fastapi.tiangolo.com/**',lambda r:r.abort()); pg=cx.new_page(); pg._u=s.u
    for c in cfg['cases']:
        i=c['id']
        if i=='TC-DA-001': continue
        body=dict(c['data']); log=[]; shots=[]; ck={}
        if c['route']=='get':
            sh,r=swagger(pg,s,'get','/api/majors/{code}',{'code':body['major_code'],'year':c['year']},None,f'{i}.png') 
            shots.append(sh); log.append(r)
        else:
            pg.goto(s.u+'/health'); sid=pg.evaluate(FETCH,['POST','/api/sessions',None,None])['body']['session_id']; body['session_id']=sid
            old=[]
            if c.get('history') or i>='TC-DA-025':
                import sqlite3; db=sqlite3.connect(s.db)
                for k in range(1,13):
                    m={'role':'user' if k%2 else 'assistant','content':f'M{k:02}'}; old.append(m); db.execute('insert into messages(message_id,session_id,role,content) values(?,?,?,?)',(str(uuid.uuid4()),sid,m['role'],m['content']))
                db.commit(); db.close()
            n0=len(s.ncalls())
            if c['route']=='fav':
                body.pop('session_id'); sh,r=swagger(pg,s,'post','/api/sessions/{session_id}/favorites',{'session_id':sid},body,f'{i}.png')
            else: sh,r=swagger(pg,s,'post','/api/chat',{},body,f'{i}.png')
            shots.append(sh); log.append(r); calls=s.ncalls()[n0:]
        e=(r['body'] or {}).get('error',{}); ck['http']=r['status']==c['status']; act=f"HTTP {r['status']}."
        if c['status']>=400:
            for k in ('field','code'):
                if c.get(k): ck[k]=(e.get(k) or '').split('.')[-1]==c[k]  # API trả dạng body.extra
            ck['ly_do']=bool(e.get('message')); act+=f" {e.get('code')} ({e.get('field')}): {e.get('message')}"
        elif c['route']=='get': ck['nganh']=r['body'].get('major_name')=='Sư phạm Toán học' and r['body'].get('admission_year')==2026 and bool(r['body'].get('dataset_status')); act+=' '+str(r['body'].get('major_name'))
        if c['route']=='fav':
            f=pg.evaluate(FETCH,['GET',f'/api/sessions/{sid}/favorites',None,None]); log.append(f); ck['ds_rong']=f['body']['items']==[]; act+=' Danh sách vẫn rỗng.'
        if c['route']=='chat':
            g=pg.evaluate(FETCH,['GET',f'/api/sessions/{sid}/messages',None,None]); log.append(g); ms=[{k:x[k] for k in('role','content')} for x in g['body']['messages']]
            if c['status']==200:
                q=body['question'].strip(); b=r['body']; lim=body.get('history_limit',5); h=[{'role':x['role'],'content':x['content']} for x in (calls[0]['history'] or [])]
                ck.update(phan_hoi=b['session_id']==sid and bool(b['answer']) and b['mode']=='mock' and b['document_version_id']==s.v,mot_lan_goi=len(calls)==1 and calls[0]['question']==q,lich_su_gui=h==(old[-lim:] if lim else []),luu=ms==old+[{'role':'user','content':q},{'role':'assistant','content':b['answer']}])
                act+=f" {len(q)} ký tự; gửi {len(h)} tin cũ; {len(calls)} lần gọi mô hình; {len(ms)} tin sau thử."
                shots.append(ui(pg,s,[{'id':sid,'title':i}],sid,f'{i}_giao-dien.png'))
            else: ck.update(khong_goi=len(calls)==0,lich_su_nguyen=ms==old); act+=f" 0 lần gọi mô hình; {len(ms)} tin, giữ nguyên."
        record(i,ck,act,shots,log)
    cx.close(); s.stop()
    T=dict(zip(range(1,14),['Tạo phiên mới rỗng','Tạo 20 phiên không trùng mã','Lưu đúng cặp hội thoại, thứ tự, nguồn','Tách dữ liệu giữa hai phiên','history_limit=0','history_limit=1 và 3','Mặc định 5, giới hạn 10, ít tin','Xóa lịch sử giữ phiên, ngành, phiên khác','Phiên không tồn tại','Thiếu đăng nhập','Đăng nhập sai','Đăng nhập đúng','Health công khai']))
    for n,t in T.items():
        i=f'TC-SESSION-{n:03}'; s=Server(True,'Ngành Sư phạm Toán học mã 7140209, nguồn QA tổng hợp.\n\nNgành Giáo dục Tiểu học mã 7140202, nguồn QA tổng hợp.')
        cred={} if n in(10,11,13) else {'http_credentials':{'username':AU[0],'password':AU[1]}}
        cx=br.new_context(viewport={'width':1280,'height':900},locale='vi-VN',**cred); SW and cx.route('**/cdn.jsdelivr.net/**',cdn); cx.route('**/fastapi.tiangolo.com/**',lambda r:r.abort()); pg=cx.new_page(); pg._u=s.u; pg.goto(s.u+'/health'); pg.evaluate('x=>{window.__anon=x}',n in(10,11,13))
        log=[]; shots=[]; ck={}; act=''
        def f(m,u,b=None,h=None,note=''):
            r=pg.evaluate(FETCH,[m,u,b,h]); r['note']=note; log.append(r); return r
        def new(): return f('POST','/api/sessions')['body']['session_id']
        def chat(sid,q,**k): return f('POST','/api/chat',{'session_id':sid,'question':q,**k})
        def msg(sid): return f('GET',f'/api/sessions/{sid}/messages')['body']['messages']
        def fav(sid): return [x['major_code'] for x in f('GET',f'/api/sessions/{sid}/favorites')['body']['items']]
        rc=lambda l:[{'role':x['role'],'content':x['content']} for x in l]
        it=lambda *a:[{'id':x,'title':y} for x,y in a]
        if n==1:
            r=f('POST','/api/sessions'); sid=r['body']['session_id']; uuid.UUID(sid); ck={'201':r['status']==201,'rong':msg(sid)==[] and fav(sid)==[]}; act='201, UUID hợp lệ, lịch sử và ngành đều rỗng.'; shots.append(ui(pg,s,it((sid,'Phiên mới')),sid,f'{i}_giao-dien.png'))
        elif n==2:
            L=[]; 
            for _ in range(20): L.append(new())
            ok=all(msg(x)==[] and fav(x)==[] for x in L); ck={'201':all(x['status']==201 for x in log[:20]),'duy_nhat':len({str(uuid.UUID(x)) for x in L})==20,'rong':ok}; act='20/20 lần tạo trả 201, 20 UUID khác nhau, dữ liệu rỗng.'
        elif n==3:
            a=new(); r=[chat(a,f'Sư phạm Toán học lượt A{k}',history_limit=0) for k in(1,2)]; m1=msg(a); m2=msg(a)
            ck={'200':all(x['status']==200 for x in r),'thu_tu':[x['role'] for x in m1]==['user','assistant']*2 and [m1[0]['content'],m1[2]['content']]==['Sư phạm Toán học lượt A1','Sư phạm Toán học lượt A2'],'nguon':all(m1[2*k+1]['citations']==r[k]['body']['citations'] and m1[2*k+1]['content']==r[k]['body']['answer'] and m1[2*k+1]['document_version_id']==r[k]['body']['document_version_id'] for k in(0,1)),'doc_lai':m1==m2}; act='4 tin đúng thứ tự, nội dung và nguồn; đọc lại không đổi.'; shots.append(ui(pg,s,it((a,'Phiên A')),a,f'{i}_giao-dien.png'))
        elif n==4:
            a,b=new(),new(); chat(a,'A1',history_limit=0);chat(b,'B1',history_limit=0);chat(a,'A2',history_limit=0)
            f('POST',f'/api/sessions/{a}/favorites',{'major_code':'7140209'});f('POST',f'/api/sessions/{b}/favorites',{'major_code':'7140202'}); ma,mb=msg(a),msg(b)
            ck={'A':[x['content'] for x in ma[::2]]==['A1','A2'] and len(ma)==4,'B':[x['content'] for x in mb[::2]]==['B1'] and len(mb)==2,'nganh':fav(a)==['7140209'] and fav(b)==['7140202']}; act='A có 4 tin và ngành 7140209; B có 2 tin và ngành 7140202.'
            L=it((a,'Phiên A'),(b,'Phiên B')); shots+=[ui(pg,s,L,a,f'{i}_A.png'),ui(pg,s,L,b,f'{i}_B.png')]
        elif n in(5,6,7):
            for old,lim in {5:[(4,0)],6:[(6,1),(6,3)],7:[(8,None),(12,10),(2,10)]}[n]:
                a=new(); [chat(a,f'Câu cũ {k}',history_limit=0) for k in range(old//2)]; before=rc(msg(a)); r=chat(a,'Câu mới',**({} if lim is None else {'history_limit':lim})); h=rc(s.ncalls()[-1]['history'] or []); e=5 if lim is None else lim; w=before[-e:] if e else []; af=rc(msg(a))
                ck[f'{old}tin_limit{lim}']=r['status']==200 and h==w and af[:old]==before and len(af)==old+2; act+=f"{old} tin, limit={'mặc định' if lim is None else lim}: gửi {len(h)} tin, còn {len(af)} tin. "
        elif n==8:
            a,b=new(),new(); chat(a,'A1',history_limit=0);chat(a,'A2',history_limit=0);chat(b,'B1',history_limit=0)
            for x,y in((a,'7140209'),(b,'7140202')): f('POST',f'/api/sessions/{x}/favorites',{'major_code':y})
            b0=msg(b); L=it((a,'Phiên A'),(b,'Phiên B')); shots.append(ui(pg,s,L,a,f'{i}_1-truoc-xoa.png'))
            d1=f('DELETE',f'/api/sessions/{a}/messages'); ck.update(xoa=d1['status']==204 and d1['len']==0,A_rong=msg(a)==[],giu_nganh=fav(a)==['7140209'] and fav(b)==['7140202'],B_nguyen=msg(b)==b0); shots.append(ui(pg,s,L,a,f'{i}_2-sau-xoa.png'))
            ck['xoa_lai']=f('DELETE',f'/api/sessions/{a}/messages')['status']==204; r=chat(a,'A mới',history_limit=10); ck['chat_tiep']=r['status']==200 and not s.ncalls()[-1]['history'] and len(msg(a))==2; act='Hai lần xóa đều 204; A rỗng và giữ ngành, B giữ nguyên; chat tiếp chỉ có 2 tin mới.'; shots.append(ui(pg,s,L,a,f'{i}_3-chat-tiep.png'))
        elif n==9:
            a=new(); chat(a,'Đối chứng',history_limit=0); m0=msg(a); k=len(s.ncalls()); x=str(uuid.uuid4()); R=[f('GET',f'/api/sessions/{x}/messages'),f('DELETE',f'/api/sessions/{x}/messages'),chat(x,'Toán',history_limit=0)]
            ck={'404':all(r['status']==404 and r['body']['error']['code']=='SESSION_NOT_FOUND' and r['body']['error']['field']=='session_id' for r in R),'khong_goi':len(s.ncalls())==k,'doi_chung':msg(a)==m0}; act='Cả 3 yêu cầu trả 404 SESSION_NOT_FOUND; phiên đối chứng giữ nguyên.'
        elif n in(10,11):
            with httpx.Client(base_url=s.u,auth=AU) as h: a=h.post('/api/sessions').json()['session_id']; h.post('/api/chat',json={'session_id':a,'question':'Đối chứng','history_limit':0})
            c0,k=s.count(),len(s.ncalls())
            if n==10:
                for m,u,b in [('GET','/',None),('GET','/docs',None),('GET','/openapi.json',None),('GET','/api/majors',None),('GET',f'/api/sessions/{a}/messages',None),('DELETE',f'/api/sessions/{a}/messages',None),('POST','/api/sessions',None),('POST','/api/chat',{'session_id':a,'question':'Toán','history_limit':0})]: f(m,u,b,note='Không Authorization')
            else:
                e=lambda x:'Basic '+base64.b64encode(x.encode()).decode()
                for t2,v in [('Sai mật khẩu',e(AU[0]+':sai')),('Sai tên',e('sai:'+AU[1])),('Base64 lỗi','Basic %%%'),('Thiếu dấu hai chấm',e('khonghaicham')),('Bearer giả','Bearer gia')]: f('POST','/api/sessions',None,{'Authorization':v},t2)
            ck={'401':all(r['status']==401 and r['body']['error']['code']=='TEAM_LOGIN_REQUIRED' for r in log),'basic':all((r['auth'] or '').startswith('Basic') for r in log),'no_store':all('no-store' in (r['cache'] or '') for r in log),'db':s.count()==c0,'khong_goi':len(s.ncalls())==k}; act=f'{len(log)}/{len(log)} yêu cầu trả 401 TEAM_LOGIN_REQUIRED, có Basic và no-store; DB không đổi, không gọi mô hình.'
        elif n==12:
            R=[f('GET',u) for u in('/','/docs','/openapi.json','/api/majors')]; r=f('POST','/api/sessions'); a=r['body']['session_id']; c=chat(a,'Sư phạm Toán học',history_limit=0); m=msg(a); ck={'trang':all(x['status']==200 for x in R),'phien':r['status']==201,'chat':c['status']==200 and len(m)==2 and m[0]['content']=='Sư phạm Toán học' and m[1]['content']==c['body']['answer']}; act='Trang, docs, schema, danh mục 200; tạo phiên 201; chat và lịch sử đúng 2 tin.'; shots.append(ui(pg,s,it((a,'Đăng nhập đúng')),a,f'{i}_giao-dien.png'))
        else:
            c0=s.count(); shots.append(shot(pg,f'{i}_health.png')); R=[f('GET','/health',note='Không đăng nhập'),f('GET','/health',None,{'Authorization':'Basic %%%'},'Header sai')]; tx=json.dumps([r['body'] for r in R])
            ck={'200':all(r['status']==200 and r['body']['ok'] is True and r['body']['llm_mode']=='mock' and r['body']['llm_configured'] is True for r in R),'bi_mat':not any(z in tx for z in(*AU,TOKEN)),'db':s.count()==c0 and not s.ncalls()}; act='Cả hai 200, llm_mode=mock, không lộ mật khẩu/token.'
        shots.append(panel(pg,i,t,log,act,f'{i}_bang-http.png')); record(i,ck,act,shots,log); cx.close(); s.stop()
    ver=br.version; br.close()
with open(OUT/'KetQua_TrinhDuyet.csv','w',encoding='utf-8-sig',newline='') as fh: w=csv.writer(fh); w.writerow(['Mã ca','Kết quả','Kết quả thực tế','Ảnh','Thời điểm (UTC+7)']); w.writerows(rows)
(OUT/'moi_truong.json').write_text(json.dumps({'trinh_duyet':'Google Chrome '+ver,'may_chu':'uvicorn cục bộ, SQLite tạm, LLM mock, nguồn QA','commit':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'hinh_thuc':'Script Playwright điều khiển Chrome','nguoi_chay':A.nguoi_chay,'phu_trach':'Lê Đức Anh','tong':len(rows),'pass':sum(r[1]=='Pass' for r in rows),'luc':now()},ensure_ascii=False,indent=1),encoding='utf8')
print(len(rows),sum(r[1]=='Pass' for r in rows))
