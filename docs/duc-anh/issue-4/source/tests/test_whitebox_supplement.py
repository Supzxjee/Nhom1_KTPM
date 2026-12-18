import json
from pathlib import Path
import pytest
from app.validators import validate_query
CASES=json.loads((Path(__file__).parents[2]/'cases_before_run.json').read_text(encoding='utf-8'))['cases']
@pytest.mark.parametrize('case',CASES,ids=[r['id'] for r in CASES])
def test_srs_error_contract(case):
    errors=validate_query(**case['input'])
    assert isinstance(errors,list)
    assert sorted((e['field'],e['code']) for e in errors)==sorted(tuple(e) for e in case['expected_errors'])
    assert all(isinstance(e.get('message'),str) and e['message'].strip() for e in errors)
