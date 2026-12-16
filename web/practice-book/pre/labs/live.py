"""공유 OpenAI 호출 함수. 환경의 키만 사용하고 실패 시 대체 응답을 만들지 않는다."""
from pathlib import Path
import os, json
from datetime import datetime, timezone
from openai import OpenAI, AsyncOpenAI

ROOT = Path(__file__).resolve().parents[1]
MODEL = os.environ.get('OPENAI_MODEL', 'gpt-6-luna')
# gpt-6-luna의 기본 추론 강도는 medium이다. 빠른 기본 호출은 none으로 고정한다.
REASONING = {'effort': os.environ.get('OPENAI_REASONING_EFFORT', 'none')}

def require_key():
    if not os.environ.get('OPENAI_API_KEY', '').strip():
        raise RuntimeError('OPENAI_API_KEY가 필요합니다. 키를 환경변수에 설정한 터미널에서 Jupyter/Streamlit을 시작하세요. 모의 응답은 제공하지 않습니다.')

def record(unit, response, kind='responses'):
    usage = response.usage.model_dump() if response.usage else {}
    entry = {'unit':unit, 'kind':kind, 'model':getattr(response,'model',MODEL),
             'response_id':getattr(response,'id',None), 'usage':usage,
             'at':datetime.now(timezone.utc).isoformat()}
    # 응답 본문/프롬프트/환경 변수는 감사 기록에 남기지 않는다.
    with (ROOT/'evidence/api-calls.jsonl').open('a',encoding='utf-8') as file:
        file.write(json.dumps(entry,ensure_ascii=False)+'\n')

def generate(unit, prompt, schema=None):
    require_key()
    client = OpenAI(timeout=60, max_retries=0)
    if schema is not None:
        response = client.responses.parse(model=MODEL,input=prompt,text_format=schema,reasoning=REASONING,max_output_tokens=1800)
        record(unit,response)
        if response.output_parsed is None:
            raise RuntimeError('구조화 응답 없음: 거절 또는 미완료 상태를 확인하세요.')
        return response.output_parsed
    response = client.responses.create(model=MODEL,input=prompt,reasoning=REASONING,max_output_tokens=650)
    record(unit,response)
    if not response.output_text or response.status != 'completed':
        raise RuntimeError('텍스트 응답 미완료: 결과를 사용하지 않습니다.')
    return response.output_text

async def generate_async(unit, prompt):
    require_key()
    async with AsyncOpenAI(timeout=60,max_retries=0) as client:
        response=await client.responses.create(model=MODEL,input=prompt,reasoning=REASONING,max_output_tokens=500)
    record(unit,response)
    if not response.output_text or response.status != 'completed':
        raise RuntimeError('텍스트 응답 미완료')
    return response.output_text

def embed(texts):
    require_key()
    response=OpenAI(timeout=60,max_retries=0).embeddings.create(model='text-embedding-3-small',input=texts)
    record('unit03',response,'embeddings')
    return [entry.embedding for entry in response.data]
