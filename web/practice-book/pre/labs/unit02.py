"""Unit 02: Pydantic 구조 검사와 사람의 의미 검수는 별개다."""
from pathlib import Path
import json
from pydantic import BaseModel, Field
DATA = Path(__file__).resolve().parents[1] / 'data'
class Notice(BaseModel):
    title: str = Field(min_length=1)
    body: str = Field(min_length=1, max_length=120)

def notices():
    return json.loads((DATA/'film-notices.json').read_text(encoding='utf-8'))

def inspect_notice(record):
    parsed = Notice(title=record['title'], body=record['draft'])
    missing = [fact for fact in record['facts'] if fact not in parsed.body]
    return {'schema_ok': True, 'characters': len(parsed.body), 'missing': missing,
            'keyword_ok': not missing, 'meaning': '사람 검수 대기'}

def build_prompt(source):
    return ('역할: 영화제 안내 편집자\n목표: 120자 이하 공지\n'
            '제약: 날짜, 시각, 장소, 무료 조건 보존. 원문 밖 사실 추가 금지.\n'
            '출력: title, body 필드의 JSON\n원문:\n' + source)


def generate_notice(source):
    from labs.live import generate
    return generate('unit02', build_prompt(source), Notice)
