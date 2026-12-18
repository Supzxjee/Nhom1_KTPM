"""Exercise a fresh mock app over real loopback HTTP with a disposable DB."""
from pathlib import Path
import argparse,json,os,secrets,socket,subprocess,sys,tempfile,time
from datetime import datetime,timezone
import httpx

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default='reports/environment');args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}';token=secrets.token_urlsafe(24);requests=[];checks=[];error=None;proc=None
    def check(ok,label):
        checks.append({'check':label,'passed':bool(ok)})
        if not ok:raise AssertionError(label)
    def call(client,method,path,**kw):
        r=client.request(method,path,**kw)
        try:body=r.json()
        except ValueError:body={'bytes':len(r.content),'content_type':r.headers.get('content-type')}
        requests.append({'time':datetime.now(timezone.utc).isoformat(),'method':method,'path':path,'status':r.status_code,'response':body})
        return r
    with tempfile.TemporaryDirectory(prefix='hcmue_env_') as temp:
        env=os.environ.copy();env.update(DB_PATH=str(Path(temp)/'qa.db'),LLM_MODE='mock',AUTO_SEED='0',ADMIN_TOKEN=token,
            TEAM_USERNAME='',TEAM_PASSWORD='',GEMINI_API_KEY='',OPENAI_API_KEY='',LLM_API_KEY='')
        try:
            with (out/'server-output.log').open('w',encoding='utf-8') as log:
                proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(port),'--log-level','warning'],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT)
                with httpx.Client(base_url=base,timeout=15,trust_env=False) as client:
                    deadline=time.monotonic()+30
                    while True:
                        try:
                            ready=client.get('/health')
                            if ready.status_code==200:break
                        except httpx.HTTPError:pass
                        if proc.poll() is not None or time.monotonic()>deadline:raise RuntimeError('Local server did not become ready')
                        time.sleep(.15)
                    r=call(client,'GET','/health');check(r.status_code==200 and r.json().get('llm_mode')=='mock','Health 200 ở chế độ mock')
                    r=call(client,'GET','/');check(r.status_code==200 and 'HCMUE' in r.text,'Trang chủ tải được')
                    r=call(client,'GET','/docs');check(r.status_code==200,'Swagger tải được')
                    r=call(client,'GET','/openapi.json');check(r.status_code==200 and r.json()['info']['version']=='0.7.0','API version 0.7.0')
                    r=call(client,'POST','/api/sessions');check(r.status_code==201,'Tạo phiên 201');sid=r.json()['session_id']
                    r=call(client,'POST','/api/admin/documents',headers={'X-Admin-Token':token},files={'file':('qa_environment.txt','Ngành Sư phạm Toán học mã 7140209. Đây là nguồn tổng hợp chỉ để thử môi trường.'.encode('utf-8'),'text/plain')},data={'source_id':'QA-ENVIRONMENT'})
                    check(r.status_code==201,'Nạp nguồn QA 201');vid=r.json()['version_id']
                    r=call(client,'POST',f'/api/admin/documents/{vid}/verify',headers={'X-Admin-Token':token},json={'confirmed':True});check(r.status_code==200,'Xác nhận nguồn QA 200')
                    r=call(client,'POST',f'/api/admin/documents/{vid}/activate',headers={'X-Admin-Token':token});check(r.status_code==200,'Kích hoạt nguồn QA 200')
                    r=call(client,'POST','/api/chat',json={'session_id':sid,'question':'Sư phạm Toán học mã gì?','history_limit':0})
                    check(r.status_code==200 and r.json().get('mode')=='mock' and r.json().get('document_version_id')==vid,'Chat 200, mock, đúng phiên bản QA')
                    r=call(client,'GET',f'/api/sessions/{sid}/messages');check(r.status_code==200 and len(r.json()['messages'])==2,'Lưu hai tin hội thoại')
                    r=call(client,'POST',f'/api/sessions/{sid}/favorites',json={'major_code':'7140209'});check(r.status_code==200,'Lưu ngành thành công')
                    r=call(client,'DELETE',f'/api/sessions/{sid}/messages');check(r.status_code==204 and not r.content,'Xóa lịch sử 204 không body')
                    r=call(client,'GET',f'/api/sessions/{sid}/messages');check(r.status_code==200 and r.json()['messages']==[],'Lịch sử đã rỗng')
                    r=call(client,'GET',f'/api/sessions/{sid}/favorites');check(r.status_code==200 and len(r.json()['items'])==1,'Giữ ngành sau xóa lịch sử')
        except Exception as ex:error={'type':type(ex).__name__,'message':str(ex)}
        finally:
            if proc and proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=10)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
    result={'recorded_at':datetime.now(timezone.utc).isoformat(),'python':sys.version,'server':base,'checks':checks,'requests':requests,'error':error,
      'success':error is None and len(checks)==14 and all(c['passed'] for c in checks),'scope':'Loopback HTTP, disposable SQLite, synthetic source, LLM mock',
      'production_requests':0,'provider_calls':0,'operator':'Codex hỗ trợ Lê Đức Anh','human_survey_minutes':0,'secret_values_logged':False}
    (out/'smoke-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'success':result['success'],'checks':len(checks),'error':error},ensure_ascii=True))
    return 0 if result['success'] else 1
if __name__=='__main__':raise SystemExit(main())
