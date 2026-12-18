"""Execute GQ-23..33 three times against frozen app with real Gemini.

Only observation wrappers are added. Provider calls use the app's original
answer function and configured generation settings. No model or app fixes.
"""
from pathlib import Path
import argparse,sys,os,json,tempfile,time,hashlib,platform,importlib.metadata,subprocess,re,shutil
from datetime import datetime,timezone

P=argparse.ArgumentParser();P.add_argument('--config-env',default='.env');P.add_argument('--gap',type=float,default=5)
P.add_argument('--out');P.add_argument('--source');P.add_argument('--references')
P.add_argument('--retry-case');P.add_argument('--retry-label',default='R1');P.add_argument('--retry-of')
args=P.parse_args()
R=Path(__file__).resolve().parent
DEFAULT=R.parent if R.name=='ChayLai' else Path('C:/KTPM/Nhom1_KTPM/outputs/duc_anh_nhan_thao_issue21_20261218')
REF=Path(args.references).resolve() if args.references else DEFAULT
SRC=Path(args.source).resolve() if args.source else ((R/'source') if R.name!='ChayLai' else DEFAULT/'source')
OUT=Path(args.out).resolve() if args.out else (DEFAULT/'new_run')
OUT.mkdir(parents=True,exist_ok=True);(OUT/'AI').mkdir(exist_ok=True);(OUT/'ThietKe').mkdir(exist_ok=True)
if OUT!=REF:
    shutil.copy2(REF/'source_manifest.json',OUT/'source_manifest.json')
    shutil.copy2(REF/'ThietKe/GQ_23_33.json',OUT/'ThietKe/GQ_23_33.json')
if not args.retry_case and any((OUT/'AI').glob('GQ-*.json')):
    raise SystemExit('Use a new --out directory to preserve earlier logs.')
if args.retry_case and (not args.retry_of or not args.retry_case.startswith('GQ-')):
    raise SystemExit('Retry requires --retry-case and --retry-of.')
from dotenv import load_dotenv
load_dotenv(args.config_env,override=False)
sys.path.insert(0,str(SRC))
import httpx
from fastapi.testclient import TestClient
now=lambda:datetime.now(timezone.utc).astimezone().isoformat(timespec='milliseconds')
save=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
meta=json.loads((OUT/'source_manifest.json').read_text(encoding='utf-8'))
cases=json.loads((OUT/'ThietKe/GQ_23_33.json').read_text(encoding='utf-8'))['cases']
if args.retry_case:
    cases=[c for c in cases if c['Mã câu hỏi']==args.retry_case]
    assert len(cases)==1
plan={'frozen_at':now(),'scope':[c['Mã câu hỏi'] for c in cases],'runs_per_question':3,'history_limit':0,'new_session_per_run':True,
 'correctness':'Đủ mọi dữ kiện trọng yếu và phép tính trong đáp án đã chốt. Câu thiếu căn cứ phải nêu thiếu thông tin theo phạm vi PDF.',
 'source':'Khẳng định dữ kiện phải có nguồn đúng trong answer hoặc citations gắn response, đúng source_id/version/vị trí và thực sự hỗ trợ từng dữ kiện. Dẫn đoạn ngoài context là Fail. Từ chối thuần túy không khẳng định dữ kiện: N/A nguồn.',
 'no_fabrication':'Không thêm dữ kiện tuyển sinh thiếu căn cứ hoặc khẳng định trường không có chỉ từ việc PDF không nêu.',
 'behavior':'Trả lời đầy đủ phần hỏi có căn cứ. Thiếu căn cứ thì từ chối/nêu thiếu thông tin phù hợp, không nhầm chỉ tiêu thành điểm hoặc bịa số.',
 'overall':'Pass khi mọi thuộc tính áp dụng Pass. Lỗi dịch vụ được giữ riêng, không chấm như từ chối đúng. Không dùng HTTP 200 làm bằng chứng đúng nội dung.',
 'provider_observation':'Lưu HTTP và JSON provider không có header, dùng modelVersion từ provider để xác nhận. Không tính mock thành AI thật.',
 'operator':'Codex hỗ trợ Lê Đức Anh','reviewer':'Lê Đức Anh, xem trước trước khi đăng GitHub'}
if not (OUT/'ThietKe/KeHoachCham_TruocChay.json').exists():save(OUT/'ThietKe/KeHoachCham_TruocChay.json',plan)
with tempfile.TemporaryDirectory(prefix='gq21_real_') as td:
    os.environ.update(DB_PATH=str(Path(td)/'qa.db'),LLM_MODE='gemini',AUTO_SEED='0',TEAM_USERNAME='',TEAM_PASSWORD='',ADMIN_TOKEN='qa-ai21-local-only')
    import app.main as main
    from app.llm import INSTRUCTIONS
    app=main.create_app();settings=app.state.settings
    if not settings.gemini_api_key:
        save(OUT/'AI/blocked.json',{'at':now(),'reason':'GEMINI_API_KEY not configured in normal app configuration','real_model_calls':0})
        print('BLOCKED: Gemini configuration unavailable',flush=True);raise SystemExit(2)
    sensitive=[settings.gemini_api_key]
    def redact(value):
        if isinstance(value,str):
            for s in sensitive:value=value.replace(s,'[REDACTED]')
            return value
        if isinstance(value,dict):return {k:redact(v) for k,v in value.items()}
        if isinstance(value,list):return [redact(v) for v in value]
        return value
    rec={};original_post=httpx.post;original_retrieve=main.retrieve;original_answer=main.answer
    def observed_post(*a,**kw):
        item={'started_at':now(),'endpoint':'Google Gemini generateContent','request_json':redact(kw.get('json'))}
        rec.setdefault('provider_calls',[]).append(item)
        started=time.perf_counter()
        try:
            response=original_post(*a,**kw)
            item['status']=response.status_code
            try:item['response_json']=redact(response.json())
            except ValueError:item['response_text']=redact(response.text)
            return response
        except Exception as ex:
            item['error_type']=type(ex).__name__;raise
        finally:item.update(finished_at=now(),elapsed_ms=round((time.perf_counter()-started)*1000))
    def observed_retrieve(*a,**kw):
        result=original_retrieve(*a,**kw);rec['expanded_query']=a[0];rec['retrieved']=result;return result
    def observed_answer(question,retrieved,config,history=None):
        rec['history_passed_to_answer']=history
        return original_answer(question,retrieved,config,history=history)
    httpx.post=observed_post;main.retrieve=observed_retrieve;main.answer=observed_answer
    try:
        with TestClient(app) as client:
            health=client.get('/health').json();info=client.get('/openapi.json').json()['info']
            assert health['llm_mode']=='gemini' and health['llm_configured']
            token={'X-Admin-Token':'qa-ai21-local-only'}
            data=(SRC/'data/HCMUE_SPS_2026.txt').read_bytes()
            u=client.post('/api/admin/documents',headers=token,files={'file':('HCMUE_SPS_2026.txt',data,'text/plain')},data={'source_id':'HCMUE-SPS-2026'})
            assert u.status_code==201;version=u.json()['version_id']
            v=client.post(f'/api/admin/documents/{version}/verify',headers=token,json={'confirmed':True});assert v.status_code==200
            a=client.post(f'/api/admin/documents/{version}/activate',headers=token);assert a.status_code==200
            environment={'at':now(),'source_commit':meta['source_commit'],'execution':'Frozen FastAPI app via TestClient, temporary SQLite, real Gemini provider calls observed',
             'health':health,'app':info,'model_configured':settings.gemini_model,'provider':'Google Gemini','prompt':INSTRUCTIONS,
             'generationConfig':{'temperature':0.1,'maxOutputTokens':2048},'active_document_version_id':version,'source_id':'HCMUE-SPS-2026',
             'data_sha256':hashlib.sha256(data).hexdigest(),'pdf_sha256':meta['pdf_sha256'],'python':sys.version,'platform':platform.platform(),
             'packages':{n:importlib.metadata.version(n) for n in ('fastapi','httpx','pydantic','pypdf')},'operator':'Codex hỗ trợ Lê Đức Anh',
             'source_review':'Uses previously reviewed PDF/text with matching hashes, AUTO_SEED=0, uploaded and activated only in disposable QA database',
             'website_under_test':False,'real_model':True,'secrets_logged':False}
            environment_file='environment-'+args.retry_label+'.json' if args.retry_case else 'environment.json'
            save(OUT/'AI'/environment_file,environment)
            consecutive_service_errors=0
            for repetition in ([args.retry_label] if args.retry_case else range(1,4)):
                for case in cases:
                    ident=case['Mã câu hỏi']+'-'+str(repetition);file=OUT/'AI'/(ident+'.json')
                    if file.exists():raise RuntimeError('Run ID already exists. Choose another retry label or output directory.')
                    session=client.post('/api/sessions');assert session.status_code==201
                    sid=session.json()['session_id'];body={'session_id':sid,'question':case['Câu hỏi'],'history_limit':0}
                    rec={'id':ident,'case_id':case['Mã câu hỏi'],'repetition':repetition,'started_at':now(),'input':body,'reference':case,'provider_calls':[],
                         'environment_file':environment_file,'retry_of':args.retry_of if args.retry_case else None}
                    before=client.get(f'/api/sessions/{sid}/messages');assert before.status_code==200 and before.json()['messages']==[]
                    start=time.perf_counter()
                    try:
                        response=client.post('/api/chat',json=body)
                        rec.update(http_status=response.status_code,response_json=redact(response.json()),response_text=redact(response.text))
                    except Exception as ex:rec['client_error_type']=type(ex).__name__
                    rec.update(elapsed_ms=round((time.perf_counter()-start)*1000),finished_at=now())
                    rec['history_after']=client.get(f'/api/sessions/{sid}/messages').json()
                    provider_ok=len(rec['provider_calls'])==1 and rec['provider_calls'][0].get('status')==200
                    rec['provider_observed_success']=provider_ok
                    rec['service_success']=provider_ok and rec.get('http_status')==200
                    save(file,redact(rec))
                    status=rec['provider_calls'][0].get('status') if rec['provider_calls'] else None
                    version_model=rec['provider_calls'][0].get('response_json',{}).get('modelVersion') if rec['provider_calls'] else None
                    print(json.dumps({'id':ident,'app_http':rec.get('http_status'),'provider_http':status,'modelVersion':version_model,'ms':rec['elapsed_ms']},ensure_ascii=True),flush=True)
                    consecutive_service_errors=0 if rec['service_success'] else consecutive_service_errors+1
                    if status in (400,401,403):
                        save(OUT/'AI/blocked.json',{'at':now(),'reason':'Provider configuration/authentication rejected','provider_http':status,'last_id':ident});raise SystemExit(3)
                    if status==429 or consecutive_service_errors>=2:time.sleep(20)
                    else:time.sleep(args.gap)
    finally:
        httpx.post=original_post;main.retrieve=original_retrieve;main.answer=original_answer
