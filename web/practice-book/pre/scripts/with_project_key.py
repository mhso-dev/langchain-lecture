"""제작 검증 전용: 공식 체크아웃의 키 한 값만 자식 프로세스로 전달한다."""
from pathlib import Path
import os, sys, subprocess
from dotenv import dotenv_values

def main():
    values=dotenv_values('/Users/mhso/working/lecture/langchain-lecture/.env',interpolate=False)
    key=values.get('OPENAI_API_KEY')
    if not key:
        raise SystemExit('공식 체크아웃에 OPENAI_API_KEY가 없습니다.')
    env=os.environ.copy()
    env['OPENAI_API_KEY']=key
    env['LANGSMITH_TRACING']='false'
    env['LANGCHAIN_TRACING_V2']='false'
    raise SystemExit(subprocess.call(sys.argv[1:],env=env))
if __name__=='__main__': main()
