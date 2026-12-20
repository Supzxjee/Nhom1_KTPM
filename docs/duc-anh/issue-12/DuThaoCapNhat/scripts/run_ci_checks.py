"""Run the app test suite and save JUnit, coverage and environment reports."""
from pathlib import Path
import argparse,importlib.metadata,json,os,platform,subprocess,sys,xml.etree.ElementTree as ET
from datetime import datetime,timezone

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='reports/ci')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    output=Path(args.output).resolve();output.mkdir(parents=True,exist_ok=True)
    start=datetime.now(timezone.utc).isoformat()
    packages=sorted({d.metadata['Name']:d.version for d in importlib.metadata.distributions() if d.metadata.get('Name')}.items(),key=lambda x:x[0].lower())
    (output/'requirements-resolved.txt').write_text(''.join(f'{name}=={version}\n' for name,version in packages),encoding='utf-8')
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=root,capture_output=True,text=True)
    gitroot=subprocess.run(['git','rev-parse','--show-toplevel'],cwd=root,capture_output=True,text=True)
    exact_repo=gitroot.returncode==0 and Path(gitroot.stdout.strip()).resolve()==root
    environment={'started_at':start,'python':sys.version,'platform':platform.platform(),
                 'commit':commit.stdout.strip() if commit.returncode==0 and exact_repo else 'archive snapshot, see source_manifest.json',
                 'packages':dict(packages),'llm_mode':'mock','auto_seed':False,'real_api_keys_required':False}
    (output/'environment.json').write_text(json.dumps(environment,ensure_ascii=False,indent=2),encoding='utf-8')
    env=os.environ.copy()
    env.update(LLM_MODE='mock',AUTO_SEED='0',TEAM_USERNAME='',TEAM_PASSWORD='',GEMINI_API_KEY='',OPENAI_API_KEY='',LLM_API_KEY='')
    command=[sys.executable,'-m','pytest','tests','-q','--cov=app.validators','--cov-branch','--cov-report=term-missing',
             '--cov-report=json:'+str(output/'coverage.json'),'--cov-report=xml:'+str(output/'coverage.xml'),
             '--cov-report=html:'+str(output/'coverage_html'),'--junitxml='+str(output/'junit.xml')]
    run=subprocess.run(command,cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    (output/'test-output.log').write_text(run.stdout,encoding='utf-8')
    sys.stdout.write(run.stdout)
    total=failures=errors=skipped=None;branch_percent=None;report_errors=[]
    try:
        suites=ET.parse(output/'junit.xml').getroot().iter('testsuite')
        suites=list(suites)
        total=sum(int(s.get('tests',0)) for s in suites)
        failures=sum(int(s.get('failures',0)) for s in suites)
        errors=sum(int(s.get('errors',0)) for s in suites)
        skipped=sum(int(s.get('skipped',0)) for s in suites)
    except (OSError,ET.ParseError,ValueError) as ex:report_errors.append('JUnit '+type(ex).__name__)
    try:
        data=json.loads((output/'coverage.json').read_text(encoding='utf-8'))
        file=next(v for k,v in data['files'].items() if k.replace('\\','/').endswith('app/validators.py'))
        summary=file['summary'];branches=summary['num_branches'];covered=summary['covered_branches']
        if branches<=0:raise ValueError('No measured branches')
        branch_percent=100*covered/branches
    except (OSError,ValueError,KeyError,StopIteration) as ex:report_errors.append('Coverage '+type(ex).__name__)
    success=run.returncode==0 and total is not None and total>0 and branch_percent is not None and branch_percent>=80 and not report_errors
    result={'started_at':start,'finished_at':datetime.now(timezone.utc).isoformat(),'pytest_exit_code':run.returncode,
            'tests':total,'failures':failures,'errors':errors,'skipped':skipped,'branch_percent':branch_percent,
            'branch_target':80,'success':success,'report_errors':report_errors,'collection':'tests/ only, archived evidence not included'}
    (output/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    md=f"# Unit và API test\n\nTests: {total}. Failures: {failures}. Errors: {errors}. Skipped: {skipped}.\n\nNhánh validators: {branch_percent}%, mục tiêu ≥80%.\n\nKết quả: {'Pass' if success else 'Fail'}.\n"
    (output/'summary.md').write_text(md,encoding='utf-8')
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f:f.write(md)
    return 0 if success else (run.returncode or 1)

if __name__=='__main__':raise SystemExit(main())
