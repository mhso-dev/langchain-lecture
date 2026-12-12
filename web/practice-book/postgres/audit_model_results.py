"""Audit real saved model runs without issuing or fabricating another API call."""
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path
from model_review import canonical, compare_claims
ROOT=Path(__file__).resolve().parent

def audit():
    runs=[];mismatches=[]
    for track in ['answers','starter']:
        for n in range(1,19):
            record=json.loads((ROOT/'outputs'/track/f'm{n:02}-model.json').read_text())
            result_path=ROOT/'outputs'/f'm{n:02}.json' if track=='answers' else ROOT/'outputs'/track/f'm{n:02}.json'
            result=json.loads(result_path.read_text())
            assert record['response_id'].startswith('resp_')
            assert record['usage']['input_tokens']>0 and record['usage']['output_tokens']>0
            assert record['result_sha256']==hashlib.sha256(canonical(result).encode()).hexdigest()
            assert record['comparison']==compare_claims(result,record)
            assert record['comparison'] and record['model_sql_executed'] is False
            bad=[c for c in record['comparison'] if not c['value_matches']]
            if bad:mismatches.append({'track':track,'mission':n,'kind':'model_evidence_mismatch','claims':bad})
            runs.append({k:record[k] for k in ['mission','track','model','response_id','usage','result_sha256']})
    assert len({r['response_id'] for r in runs})==36
    return {'real_api_calls':36,'runs':runs,'all_cited_values_match':not mismatches,
            'citation_mismatches':mismatches,'model_sql_executed':False,
            'semantic_review':'Human review required; citation matches do not establish correct interpretation'}

if __name__=='__main__':
    result=audit()
    (ROOT/'evidence/model-audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'real_api_calls':36,'mismatching_missions':len(result['citation_mismatches'])}))
