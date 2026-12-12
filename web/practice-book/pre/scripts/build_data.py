"""교재 데이터 재생성. 저장소 원본이 있으면 해시를 검증하며 복사한다."""
from pathlib import Path
import csv, json, hashlib, shutil, os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
def dump(name, value):
    (DATA/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def csvfile(name, rows):
    with (DATA/name).open('w', newline='', encoding='utf-8') as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
source=ROOT.parents[2]/'docs/practice-samples/media-room'
provenance=[]
for name in ['배포용-운영안내.md','질문.csv']:
    target=DATA/name
    if (source/name).exists(): shutil.copyfile(source/name,target)
    if not target.exists(): raise FileNotFoundError(f'원본 또는 동봉 사본 필요: {name}')
    provenance.append({'source':f'docs/practice-samples/media-room/{name}', 'copy':f'data/{name}', 'sha256':hashlib.sha256(target.read_bytes()).hexdigest(), 'transformation':'byte-for-byte copy'})
dump('provenance.json',provenance)
csvfile('lost-items.csv',[
 {'item_id':'L01','name':'파란 우산','place':'자료실','count':'1','status':'보관'},
 {'item_id':'L02','name':'회색 목도리','place':'상영관','count':'2','status':'보관'},
 {'item_id':'L02','name':'회색 목도리','place':'상영관','count':'2','status':'보관'},
 {'item_id':'L03','name':'','place':'로비','count':'1','status':'보관'},
 {'item_id':'L04','name':'이어폰','place':'로비','count':'많음','status':'보관'},
 {'item_id':'L05','name':'수첩','place':'카페','count':'1','status':'반환'},
 {'item_id':'L06','name':'텀블러','place':'강의실','count':'0','status':'보관'}])
dump('film-notices.json',[
 {'id':'F01','title':'달빛영화제 상영관 변경','facts':['4월 10일','18시','별관 2층','무료'],'draft':'4월 10일 18시, 별관 2층에서 무료 상영합니다.','label':'확인'},
 {'id':'F02','title':'요금 반전','facts':['4월 10일','18시','별관 2층','무료'],'draft':'4월 10일 18시, 별관 2층 상영은 무료가 아닙니다.','label':'반려'},
 {'id':'F03','title':'시간 누락','facts':['4월 10일','18시','별관 2층','무료'],'draft':'4월 10일 별관 2층에서 무료 상영합니다.','label':'반려'}])
(DATA/'film-source.md').write_text('# 달빛영화제 상영 공지\n\n합성 기관·행사입니다. 2027년 4월 10일 18시에 단편영화 모음을 별관 2층에서 상영합니다. 관람료는 무료이며 별도 사전 예약은 받지 않습니다.\n',encoding='utf-8')
dump('festival-requests.json',[
 {'id':'T01','kind':'공연','audience':80,'text':'야외 작은 음악회 안내'},
 {'id':'T02','kind':'체험','audience':20,'text':'종이등 만들기 안내'},
 {'id':'T03','kind':'기타','audience':None,'text':'무엇을 할지 아직 정하지 않았어요'}])
dump('podcast-episodes.json',[
 {'thread_id':'podcast-A','title':'동네의 소리','minutes':12},
 {'thread_id':'podcast-B','title':'밤의 도서관','minutes':8}])
# 원본의 사실을 유지한 구조화 파생 데이터. M-01은 예약 제한과 함께 적용된다.
dump('room-rules.json',[
 {'id':'R-01','space':'별관 녹음실','start':'2027-01-01','end':'2027-03-31','limit':120,'training':True,'text':'별관 녹음실은 하루 최대 120분. 교육 이수자 참여 필요.'},
 {'id':'R-02','space':'별관 녹음실','start':'2027-04-01','end':'9999-12-31','limit':90,'training':True,'text':'별관 녹음실은 하루 최대 90분. 교육 이수자 참여 필요. 편집실 제외.'},
 {'id':'E-01','space':'본관 편집실','start':'2027-01-01','end':'9999-12-31','limit':180,'training':False,'text':'본관 편집실은 하루 최대 180분. 교육 미이수 팀도 예약 가능.'},
 {'id':'M-01','space':'별관 녹음실','start':'2027-04-08','end':'2027-04-08','closed_start':780,'closed_end':900,'text':'4월 8일 13시부터 15시까지 점검. 조금이라도 겹치면 불가. 15시 시작 가능.'}])
golden=[
 ('Q1','2027-03-31','별관 녹음실',600,120,True,True,['R-01'],'dev'),
 ('Q2','2027-04-01','별관 녹음실',600,120,True,False,['R-02'],'dev'),
 ('Q3','2027-04-08','본관 편집실',840,60,False,True,['E-01'],'holdout'),
 ('Q4','2027-04-08','별관 녹음실',870,60,True,False,['R-02','M-01'],'dev'),
 ('Q5','2027-04-08','별관 녹음실',900,90,True,True,['R-02','M-01'],'holdout'),
 ('Q6','2027-04-08','별관 녹음실',900,60,True,None,[],'holdout')]
dump('golden.json',[dict(zip(['id','date','space','start_minute','minutes','trained','expected','required_ids','split'],r)) for r in golden])
dump('failure-traces.json',[
 {'id':'trace-A','case':'Q2','required':['R-02'],'retrieved':['R-01'],'answer':True,'expected':False,'parse_ok':True,'description':'검색 단계에서 현행판 누락'},
 {'id':'trace-B','case':'Q2','required':['R-02'],'retrieved':['R-02'],'answer':True,'expected':False,'parse_ok':True,'description':'90분 근거는 받았으나 120분 허용으로 오독'},
 {'id':'trace-C','case':'Q2','required':['R-02'],'retrieved':['R-02'],'answer':None,'expected':False,'parse_ok':False,'description':'응답이 스키마를 통과하지 못함'}])
# 한글 글꼴 내장, 실제 2쪽 PDF. 새 합성 예외임을 원본과 분리한다.
font=Path(os.environ.get('KOREAN_FONT','/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
if not font.exists(): raise FileNotFoundError('KOREAN_FONT에 한글 TTF 글꼴 경로를 지정하세요. 동봉 PDF는 재생성 없이 사용 가능합니다.')
pdfmetrics.registerFont(TTFont('PracticeKorean',str(font)))
pages=[
 ['쪽 경계 실험 전용 공지 P-01 · 1/2','이 문서는 원본 운영안내와 별개의 합성 규정입니다.','별관 녹음실의 기본 이용 한도는 하루 90분입니다.','보통 예약은 위 한도를 따릅니다.','다만 학교 연계 팟캐스트 팀은 담당자 확인을 받으면'],
 ['쪽 경계 실험 전용 공지 P-01 · 2/2','하루 최대 120분까지 이용할 수 있습니다.','앞쪽 문장의 대상과 확인 조건을 함께 읽어야 합니다.','일반 예약의 기본 한도는 바뀌지 않습니다.']]
c=canvas.Canvas(str(DATA/'page-boundary-ko.pdf'),pagesize=(595,842)); c.setTitle('쪽 경계 실험 전용 합성 공지 P-01')
for lines in pages:
    c.setFont('PracticeKorean',14)
    for i,line in enumerate(lines): c.drawString(45,770-i*40,line)
    c.showPage()
c.save()
(DATA/'page-boundary-source.md').write_text('# 쪽 경계 PDF 원문\n\n'+ '\n\n--- 쪽 나눔 ---\n\n'.join('\n'.join(x) for x in pages)+'\n',encoding='utf-8')
print('합성 데이터 및 원본 사본 생성 완료:',len(list(DATA.iterdir())),'files')
