"""단원별 빌드 설정. build_unit.py가 읽습니다.

evidence: {이름: 명령} — "{python}"은 지금 파이썬, "{unit}"은 단원 폴더 경로로 바뀝니다. 출력은 evidence/<이름>.txt로 남습니다.
"""

WORKBOOK_NOTE = (
    "> **학생용 실습 노트북** — 이 노트북은 출력이 비어 있습니다. 같은 폴더의 뼈대 파일을 단계 순서대로 채운 뒤 "
    "위에서부터 실행하세요. 아직 구현하지 않은 단계의 셀은 `NotImplementedError`로 멈춥니다(정상). "
    "실행된 결과는 `../solution/reference.ipynb`와 해설 페이지에 있습니다.\n>\n"
    "> **실제 OpenAI 모델을 부릅니다.** 저장소 루트의 `.env`에 `OPENAI_API_KEY`가 있어야 하고, 없으면 첫 코드 셀에서 멈춥니다. "
    "실행할 때마다 API 사용량이 들고, 모델이 쓴 문장은 해설의 출력과 조금씩 다릅니다."
)

META: dict[str, dict] = {
    "unit-07": {
        "label": "Unit 07·10",
        "title": "장비 대여 데스크 에이전트",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S3"],
        },
    },
    "unit-09": {
        "label": "Unit 13",
        "title": "편성 변경 승인 API",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "restart_resume": ["{python}", "{unit}/solution/demo_restart_resume.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S5"],
        },
    },
    "unit-10": {
        "label": "Unit 14",
        "title": "배포·복구 훈련",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S3"],
        },
    },
    "unit-10b": {
        "label": "Unit 09",
        "title": "자막 검수 Deep Agent",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S6"],
        },
    },
    "unit-11": {
        "label": "Unit 12·14",
        "title": "사고에서 회귀 게이트까지",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S1"],
        },
    },
    "unit-12": {
        "label": "Unit 15",
        "title": "요구사항에서 인수인계 보드까지",
        "workbook_note": WORKBOOK_NOTE,
        "evidence": {
            "check_solution": ["{python}", "{unit}/solution/check_acceptance.py"],
            "check_starter": ["{python}", "{unit}/starter/check_acceptance.py"],
            "check_no_key": ["{nokey}", "{python}", "{unit}/solution/check_acceptance.py", "--stage", "S9"],
        },
    },
}
