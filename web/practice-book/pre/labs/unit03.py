"""PDF 문맥을 실제 OpenAI 임베딩으로 검색하고 API 응답으로 읽는다."""
from pathlib import Path
import json
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda
from langchain_text_splitters import RecursiveCharacterTextSplitter
DATA = Path(__file__).resolve().parents[1] / 'data'

def load_pages():
    return [Document(page_content=p.extract_text(), metadata={'source':'page-boundary-ko.pdf','pages':[i+1]})
            for i,p in enumerate(PdfReader(DATA/'page-boundary-ko.pdf').pages)]

def page_chunks():
    return RecursiveCharacterTextSplitter(chunk_size=180,chunk_overlap=30).split_documents(load_pages())

def boundary_document():
    # 두 쪽짜리 공지 전체를 한 논리 단위로 연결한다. 대용량 PDF에서는 공지별 경계를 먼저 찾아야 한다.
    pages=load_pages()
    return Document(page_content='\n'.join(p.page_content for p in pages),
                    metadata={'source':'page-boundary-ko.pdf','pages':[1,2]})

def search_boundary(query, joined=True):
    from labs.live import embed
    from math import sqrt
    docs=[boundary_document()] if joined else page_chunks()
    vectors=embed([query]+[d.page_content for d in docs])
    q=vectors[0]
    def cosine(v):
        return sum(a*b for a,b in zip(q,v))/(sqrt(sum(a*a for a in q))*sqrt(sum(b*b for b in v)))
    ranked=sorted(zip(docs,vectors[1:]),key=lambda pair:cosine(pair[1]),reverse=True)
    doc,vector=ranked[0]
    return [Document(page_content=doc.page_content,metadata={**doc.metadata,'similarity':round(cosine(vector),4)})]

def format_context(docs):
    return '\n'.join(f"[{d.metadata['source']} p.{','.join(map(str,d.metadata['pages']))}]\n{d.page_content}" for d in docs)

def explain_context(context, query='학교 연계 팀의 120분 이용 조건은?'):
    from labs.live import generate
    answer=generate('unit03', '아래 근거만 사용해 질문에 답하세요. '
                    '조건이나 시간이 빠졌으면 부족한 근거를 명시하고 단정하지 마세요. 출처를 인용하세요.\n질문: '+query+'\n'+context)
    return context+'\n\n모델 답변: '+answer

def search_context(query):
    return {'query':query,'context':format_context(search_boundary(query))}

def answer_context(inputs):
    return explain_context(inputs['context'],inputs['query'])

boundary_chain = RunnableLambda(search_context) | RunnableLambda(answer_context)

def rules():
    return json.loads((DATA/'room-rules.json').read_text(encoding='utf-8'))

def retrieve_rules(case, current=True):
    candidates=[r for r in rules() if r['space']==case['space']]
    if current:
        return [r for r in candidates if r['start']<=case['date']<=r['end']]
    # 비교용 결함: 적용 날짜를 무시한 첫 예약 규정과 당일 점검만 선택.
    base=next(r for r in candidates if 'limit' in r)
    return [base]+[r for r in candidates if 'closed_start' in r and r['start']==case['date']]

from pydantic import BaseModel
from typing import Optional
import csv

class RuleAnswer(BaseModel):
    allowed: Optional[bool]
    sources: list[str]
    reason: str

class CaseAnswer(RuleAnswer):
    id: str

class BatchAnswers(BaseModel):
    answers: list[CaseAnswer]

def question(case):
    with (DATA/'질문.csv').open(encoding='utf-8') as file:
        return next(row['question'] for row in csv.DictReader(file) if row['id']==case['id'])

def answer_batch(cases, evidences, unit='unit06'):
    from labs.live import generate
    # 정답/required_ids/split은 생성 모델에 전달하지 않는다.
    inputs=[{'id':c['id'],'question':question(c),
             'request':{k:v for k,v in c.items() if k not in {'expected','required_ids','split'}},
             'evidence':e} for c,e in zip(cases,evidences)]
    prompt=('제공된 규정만으로 각 질문을 판단하세요. 예약 허용은 allowed true/false, '
            '질문의 답이 근거에 없으면 null 및 sources []로 보류하세요. '
            '실제로 적용한 규정 ID만 sources에 넣고 판단 이유를 적으세요. '
            '점검 종료 시각에 시작하는 예약은 겹치지 않습니다. 한국어로 응답하세요.\n'
            +json.dumps(inputs,ensure_ascii=False))
    result=generate(unit,prompt,BatchAnswers).answers
    if len(result)!=len(cases) or {a.id for a in result}!={c['id'] for c in cases}:
        raise ValueError('응답 ID 누락 또는 중복')
    ordered=[next(a for a in result if a.id==c['id']) for c in cases]
    for a,e in zip(ordered,evidences):
        if not set(a.sources)<={r['id'] for r in e}:
            raise ValueError('제공하지 않은 출처를 생성했습니다.')
    return [a.model_dump(exclude={'id'}) for a in ordered]

def answer_case(case, evidence):
    return answer_batch([case],[evidence],unit='unit03')[0]
