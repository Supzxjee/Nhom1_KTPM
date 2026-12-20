"""Đầu dò hành vi truy xuất trên tài liệu thật – chạy ở thư mục gốc của từng phiên bản.
In ra 5 đoạn truy xuất cho câu hỏi tự nhiên và cho biết đoạn chứa "7140209 Sư phạm Toán học 140" có nằm trong đó không."""
import inspect, json, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from app import retrieval as R
from app.database import initialize, db_connect
import tempfile
Q = 'Ngành Sư phạm Toán học năm 2026 có bao nhiêu chỉ tiêu và các tổ hợp xét tuyển nào?'
p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('data/HCMUE_SPS_2026.txt')   # cùng một tài liệu cho mọi phiên bản
text = R.text_from_upload(p.name, p.read_bytes())
nf = lambda s: unicodedata.normalize('NFC', s)
target = [f'Đoạn {i}' for i, c in enumerate(R.chunks(text), 1) if '7140209' in c and '140' in nf(c).split('7140209', 1)[-1][:80]]
kw = {}
if 'catalog' in inspect.signature(R.retrieve).parameters:
    db = Path(tempfile.mkdtemp()) / 'c.db'; initialize(db, Path(sys.argv[2]) if len(sys.argv) > 2 else Path('data/majors_2026_HCMUE_SPS_DU_THAO.csv'))
    with db_connect(db) as c:
        kw['catalog'] = [(r['major_name'], r['major_code_7']) for r in c.execute("SELECT major_name, major_code_7 FROM majors WHERE admission_year=2026 AND campus_code='SPS'")]
    q = R.expand_query_with_catalog(Q, kw['catalog'])
else:
    q = Q
got = [m['section'] for m in R.retrieve(q, text, **kw)]
print(json.dumps({'question': Q, 'retrieved': got, 'chunk_with_answer': target,
                  'answer_chunk_retrieved': any(t in got for t in target)}, ensure_ascii=False))
