"""Unit 01: Python 정제 결과를 제공 API 함수에 전달하는 분실물 접수대."""
from pathlib import Path
import csv
from copy import deepcopy
DATA = Path(__file__).resolve().parents[1] / 'data'

def load_items(path=DATA/'lost-items.csv'):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def clean_items(rows):
    accepted, rejected, seen = [], [], set()
    for row in rows:
        item = row.copy()
        reason = ''
        if item['item_id'] in seen:
            reason = '중복 ID'
        elif not item['name'].strip():
            reason = '이름 누락'
        else:
            try:
                item['count'] = int(item['count'])
                if item['count'] <= 0:
                    reason = '수량은 양수'
            except ValueError:
                reason = '수량 형식'
        if reason:
            rejected.append({'item_id': item['item_id'], 'reason': reason})
        else:
            accepted.append(item)
            seen.add(item['item_id'])
    return accepted, rejected

def new_desk(template):
    return deepcopy(template)


def make_handover(accepted, rejected):
    """제공 함수: SDK를 배우기 전에는 입력과 반환 문자열에 집중한다."""
    import json
    from labs.live import generate
    return generate('unit01', '분실물 접수대 인수인계 메모를 한국어 3문장으로 작성하세요. '
                    '정상 목록의 보관 상태 수량만 합산하고 거절 사유를 요약하세요. 개인정보를 추가하지 마세요.\n'
                    + json.dumps({'정상':accepted,'거절':rejected},ensure_ascii=False))
