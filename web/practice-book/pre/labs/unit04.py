"""실제 API 라우팅과 세 검토의 비동기 실행. 실제 일시 오류만 한 번 재시도한다."""
import asyncio,json
from typing import Literal
from pydantic import BaseModel
from openai import APIConnectionError, APITimeoutError, RateLimitError, InternalServerError
from langchain_core.runnables import RunnableLambda
from labs.live import generate,generate_async,require_key

class Route(BaseModel):
    route: Literal['clarify','review']
    question: str

def classify(request):
    return generate('unit04','축제 요청을 분류하세요. audience가 없거나 kind가 공연/체험이 아니면 '
                    'clarify와 필요한 질문, 나머지는 review와 빈 question을 반환하세요.\n'
                    +json.dumps(request,ensure_ascii=False),Route).model_dump()
route_chain=RunnableLambda(classify)

async def run_reviews(request, route=None):
    require_key()
    route=route or route_chain.invoke(request)
    if route['route']=='clarify':
        return {'route':'clarify','question':route['question'],'attempts':{},'results':{},'status':'추가 질문'}
    attempts={'안전':0,'접근성':0,'문구':0};results={};errors={}
    retryable=(APIConnectionError,APITimeoutError,RateLimitError,InternalServerError)
    async def one(name):
        attempts[name]+=1
        return await generate_async('unit04',f'축제 {name} 담당자로 아래 요청의 구체적 보완점 2개를 한국어 150자 이내로 작성하세요. 완료했다는 말 대신 실행할 조치를 적으세요.\n'+json.dumps(request,ensure_ascii=False))
    pending=list(attempts)
    for turn in range(2):
        values=await asyncio.gather(*(one(name) for name in pending),return_exceptions=True)
        retry=[]
        for name,value in zip(pending,values):
            if isinstance(value,Exception):
                errors[name]=type(value).__name__
                if isinstance(value,retryable) and turn==0:retry.append(name)
            else:
                results[name]=value;errors.pop(name,None)
        pending=retry
        if not pending:break
        await asyncio.sleep(1)
    return {'route':'review','attempts':attempts,'results':results,'failed':list(errors),
            'errors':errors,'status':'보류' if errors else '검토 완료'}
