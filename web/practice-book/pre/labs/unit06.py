"""실제 생성 응답과 실제 LLM Judge를 정답/근거 검사와 함께 평가한다."""
from pathlib import Path
import json
from pydantic import BaseModel
from labs.unit03 import retrieve_rules,answer_batch,question
from labs.live import generate
DATA=Path(__file__).resolve().parents[1]/'data'

def diagnose(trace):
    if not trace['parse_ok']: return '출력 형식 실패'
    if not set(trace['required'])<=set(trace['retrieved']): return '검색 누락'
    if trace['answer']!=trace['expected']: return '생성 오독'
    return '통과'

class Judgment(BaseModel):
    id: str
    grounded: bool
    reason: str
class Judgments(BaseModel):
    judgments: list[Judgment]

def evaluate(current=True, split='dev'):
    cases=[c for c in json.loads((DATA/'golden.json').read_text(encoding='utf-8')) if c['split']==split]
    evidences=[retrieve_rules(c,current=current) for c in cases]
    answers=answer_batch(cases,evidences)
    payload=[{'id':c['id'],'question':question(c),'evidence':e,'answer':a} for c,e,a in zip(cases,evidences,answers)]
    judged=generate('unit06','근거 충실성을 평가하는 독립 Judge입니다. 답변의 이유와 출처가 제공 근거에서 도출되는지 평가하세요. '
                    '근거 없는 질문에 null/sources []로 보류하면 grounded true입니다. 근거에 없는 추측이나 잘못된 인용은 false입니다. '
                    '각 ID의 grounded와 한국어 이유를 반환하세요.\n'+json.dumps(payload,ensure_ascii=False),Judgments).judgments
    if len(judged)!=len(cases) or {j.id for j in judged}!={c['id'] for c in cases}:
        raise ValueError('Judge 응답 ID 누락 또는 중복')
    rows=[]
    for case,answer in zip(cases,answers):
        judge=next(j for j in judged if j.id==case['id'])
        rows.append({'id':case['id'],'expected':case['expected'],'actual':answer['allowed'],
                     'sources':answer['sources'],'reason':answer['reason'],
                     'answer_ok':answer['allowed']==case['expected'],
                     'evidence_ok':set(case['required_ids'])<=set(answer['sources']),
                     'abstain_ok':case['expected'] is not None or answer['allowed'] is None,
                     'judge_ok':judge.grounded,'judge_reason':judge.reason})
    return rows

def gate(rows):
    return 'SHIP' if rows and all(r['answer_ok'] and r['evidence_ok'] and r['abstain_ok'] and r['judge_ok'] for r in rows) else 'HOLD'
