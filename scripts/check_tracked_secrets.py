"""Check tracked UTF-8 files for high-confidence key formats and local state.

Only paths and rule names are reported. Matched values are never printed.
This is a bounded repository check, not a proof that every possible secret is absent.
"""
from pathlib import Path
import argparse,json,re,subprocess,sys
RULES={
 'google_api_key':re.compile(r'AIza[0-9A-Za-z_-]{35}'),
 'github_token':re.compile(r'(?:gh[pousr]_[0-9A-Za-z]{36,}|github_pat_[0-9A-Za-z_]{40,})'),
 'openai_key':re.compile(r'sk-(?:proj-)?[A-Za-z0-9_\-]{32,}'),
 'private_key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')}
ASSIGN=re.compile(r'''(?im)^[ \t]*["']?(GEMINI_API_KEY|OPENAI_API_KEY|LLM_API_KEY|ADMIN_TOKEN|TEAM_PASSWORD)["']?[ \t]*[:=][ \t]*([^\r\n]*)$''')
PLACEHOLDER=re.compile(r'(?i)(fake|test|synthetic|example|placeholder|DOI_|GIU_|YOUR_|<|os\.getenv|os\.environ|get_settings|secrets\.)')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',default='.')
    parser.add_argument('--manifest',help='JSON array of tracked relative paths, for an archive snapshot')
    parser.add_argument('--output',default='reports/ci/secret-scan.json')
    args=parser.parse_args();root=Path(args.root).resolve()
    if args.manifest:
        paths=json.loads(Path(args.manifest).read_text(encoding='utf-8'))
    else:
        gitroot=subprocess.run(['git','rev-parse','--show-toplevel'],cwd=root,capture_output=True,text=True)
        if gitroot.returncode or Path(gitroot.stdout.strip()).resolve()!=root:
            print('Root is not the Git repository root. For an archive, supply --manifest.');return 2
        run=subprocess.run(['git','ls-files','-z'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if run.returncode:
            print('Cannot list tracked files. For an archive, supply --manifest.');return 2
        paths=[p for p in run.stdout.decode('utf-8').split('\0') if p]
    findings=[];text_count=skipped=placeholders=0
    for name in paths:
        path=(root/name).resolve()
        if not path.is_relative_to(root):findings.append({'path':name,'line':0,'rule':'outside_root'});continue
        if not path.is_file():findings.append({'path':name,'line':0,'rule':'missing_tracked_file'});continue
        if (path.name=='.env' or path.name.startswith('.env.') and path.name!='.env.example' or path.suffix.lower() in ('.db','.sqlite','.sqlite3')):
            findings.append({'path':name,'line':0,'rule':'local_state_tracked'})
        try:text=path.read_text(encoding='utf-8')
        except UnicodeDecodeError:skipped+=1;continue
        text_count+=1
        for rule,pattern in RULES.items():
            for match in pattern.finditer(text):findings.append({'path':name,'line':text.count('\n',0,match.start())+1,'rule':rule})
        for match in ASSIGN.finditer(text):
            value=match.group(2).strip().rstrip(',').strip().strip('"\'')
            if not value or value in ('None','null','false','true'):continue
            if PLACEHOLDER.search(value):placeholders+=1;continue
            # Ignore nonliteral Python expressions. Keep suspicious dotenv/quoted values.
            raw=match.group(2).strip()
            literal=raw.startswith(('"',"'")) or path.name.startswith('.env')
            if literal:findings.append({'path':name,'line':text.count('\n',0,match.start())+1,'rule':'credential_literal_requires_review'})
    result={'tracked_files':len(paths),'utf8_files_scanned':text_count,'binary_files_skipped':skipped,'placeholders_or_test_values':placeholders,
            'finding_count':len(findings),'findings':findings,'passed':not findings,'matched_values_disclosed':False,
            'scope':'tracked path checks, high-confidence key formats and literal configuration assignments'}
    output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'files':len(paths),'finding_count':len(findings),'passed':not findings}))
    return 1 if findings else 0
if __name__=='__main__':raise SystemExit(main())
