"""Pure deterministic synthetic data; no network, real identities, or machine clock."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import csv, hashlib, json, random
ROOT = Path(__file__).resolve().parent
KST = timezone(timedelta(hours=9))
SEED = 8012026

def generate():
    rng = random.Random(SEED)
    rows = {}
    rows['studios'] = [dict(studio_id=i, name=n, district=d) for i,n,d in [(1,'흙빛 공방','성수'),(2,'나뭇결 작업실','망원'),(3,'빛담 유리공방','연남')]]
    rows['members'] = [dict(member_id=i,display_name=f'합성회원{i:03}',email=f'member{i:03}@example.invalid',joined_on=f'2025-{1+(i%12):02}-{1+(i%27):02}',tier='plus' if i%4==0 else 'basic') for i in range(1,241)]
    rows['classes'] = [dict(class_id=i,studio_id=(i-1)//4+1,title=['도자기','목공','유리'][(i-1)//4]+['입문','소품','선물','심화'][(i-1)%4],category=['ceramic','wood','glass'][(i-1)//4],price_won=35000+(i%4)*10000) for i in range(1,13)]
    for name in ['sessions','reservations','reservation_events','payments','attendance']: rows[name]=[]
    def event(rid,at,old,new,reason):
        rows['reservation_events'].append(dict(event_id=len(rows['reservation_events'])+1,reservation_id=rid,occurred_at=at.isoformat(),from_status=old,to_status=new,reason=reason))
    def pay(rid,at,kind,amount):
        i=len(rows['payments'])+1
        rows['payments'].append(dict(payment_id=i,reservation_id=rid,occurred_at=at.isoformat(),kind=kind,amount_won=amount,provider_ref=f'synthetic-{i:06}'))
    for sid in range(1,193):
        at=datetime(2026,1,1,14,tzinfo=KST)+timedelta(days=sid-1)
        cid=(sid-1)%12+1
        capacity=12+(sid%3)*4
        price=rows['classes'][cid-1]['price_won']
        active=0
        # 11 future July sessions; every 16th session has no bookings.
        people=[] if sid%16==0 else rng.sample(range(1,221), 8+sid%7)
        for j,mid in enumerate(people):
            booked=at-timedelta(days=3+j%15,hours=2)
            status='cancelled' if j%6==0 else ('waitlisted' if j%7==0 else ('confirmed' if sid>181 else ('no_show' if j%9==0 else 'completed')))
            if status in ('confirmed','completed','no_show') and active>=capacity: status='waitlisted'
            if status in ('confirmed','completed','no_show'): active+=1
            rid=len(rows['reservations'])+1
            quoted=price-(5000 if mid%4==0 else 0)
            rows['reservations'].append(dict(reservation_id=rid,session_id=sid,member_id=mid,request_key=f'seed-{rid:06}',status=status,booked_at=booked.isoformat(),quoted_won=quoted))
            initial='waitlisted' if status=='waitlisted' else 'confirmed'
            event(rid,booked,None,initial,'신규 신청')
            if initial=='confirmed': pay(rid,booked+timedelta(minutes=1),'charge',quoted)
            if status=='cancelled':
                event(rid,at-timedelta(days=2),'confirmed',status,'일정 변경')
                pay(rid,at-timedelta(days=2)+timedelta(minutes=5),'refund',quoted)
            elif status in ('completed','no_show'):
                event(rid,at+timedelta(hours=2),'confirmed',status,'수업 마감')
                rows['attendance'].append(dict(reservation_id=rid,checked_at=(at-timedelta(minutes=10)).isoformat() if status=='completed' else None,outcome='attended' if status=='completed' else 'absent'))
        rows['sessions'].append(dict(session_id=sid,class_id=cid,starts_at=at.isoformat(),capacity=capacity,seats_left=capacity-active))
    manifest={'seed':SEED,'as_of':'2026-07-01T00:00:00+09:00','synthetic':True,'tables':{}}
    (ROOT/'data').mkdir(exist_ok=True)
    for table,records in rows.items():
        path=ROOT/'data'/f'{table}.csv'
        with path.open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
        manifest['tables'][table]={'rows':len(records),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    (ROOT/'data/manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    return manifest
if __name__=='__main__': print(json.dumps(generate(),ensure_ascii=False,indent=2))
