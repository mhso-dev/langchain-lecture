const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs=require('fs');const path=require('path');const root=path.resolve(__dirname,'..');
let debugPage;
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'chrome'});
 const page=await browser.newPage({viewport:{width:1360,height:1100},deviceScaleFactor:1});debugPage=page;
 page.setDefaultTimeout(180000);
 const fromUnit=Number(process.env.PRE_BROWSER_FROM||2);
 const evidence=fromUnit>2?JSON.parse(fs.readFileSync(path.join(root,'evidence/browser-partial.json'),'utf8')):[];
 async function open(port,title){await page.goto(`http://127.0.0.1:${port}`);await page.getByRole('heading',{name:title,exact:true}).waitFor();}
 async function shot(name,steps){if(name.startsWith('unit05'))await page.setViewportSize({width:1360,height:1700});await page.screenshot({path:path.join(root,'evidence',name),fullPage:true});evidence.push({screenshot:name,steps,url:page.url()});fs.writeFileSync(path.join(root,'evidence/browser-partial.json'),JSON.stringify(evidence,null,2));console.log('CAPTURE',name);}
 async function choose(label,value){await page.getByRole('combobox',{name:label,exact:true}).click();await page.getByRole('option',{name:value,exact:true}).click();await page.waitForTimeout(400);}
 async function text(s){await page.getByText(s,{exact:false}).first().waitFor();}
 async function click(name){const b=page.getByRole('button',{name,exact:true});await b.click();}
 if(fromUnit<=2){
 await open(18502,'영화제 공지 검수함');await click('실제 API 공지 만들기');
 await text('실제 API 공지 수신');
 await choose('검수할 공지','LIVE');
 const generated=await page.getByRole('textbox',{name:'후보 공지',exact:true}).inputValue();
 if(!generated)throw new Error('Live notice missing');
 await page.getByRole('textbox',{name:'검수 이유',exact:true}).fill('실제 생성 공지의 날짜·시각·장소·무료 조건을 원문과 대조함');
 await page.getByRole('textbox',{name:'검수 이유',exact:true}).press('Enter');await page.waitForTimeout(400);
 await click('확인 기록');await choose('검수할 공지','F02');await choose('검수할 공지','LIVE');
 await text('실제 생성 공지의 날짜·시각·장소·무료 조건을 원문과 대조함');
 await shot('unit02-reviewed.png',['실제 API 공지 만들기','LIVE 생성 본문 확인','원문 대조 기록','F02 전환 후 LIVE 복귀','기록 유지 확인']);
 }
 if(fromUnit<=3){
 await open(18503,'쪽 경계 근거 실험');await click('근거 확인');await text('실제 API 답변 수신');
 await shot('unit03-page.png',['쪽별 분할','실제 임베딩 검색 및 생성','답변 확인']);
 await page.getByText('공지 단위 연결',{exact:true}).click();await click('근거 확인');await text('실제 API 답변 수신');await text('p.1,2');
 await shot('unit03-joined.png',['공지 단위 연결','실제 임베딩 검색 및 생성','p.1,2 문맥 및 답변 확인']);
 }
 if(fromUnit<=4){
 await open(18504,'축제 검토 작업 흐름');await click('검토 실행');await text('결론: 검토 완료');
 await shot('unit04-reviews.png',['T01 실제 라우터 호출','안전/접근성/문구 실제 병렬 API','검토 완료와 내용 확인']);
 await choose('요청 ID','T03');await click('검토 실행');await text('결론: 추가 질문');
 await shot('unit04-clarify.png',['T03 실제 라우터 호출','추가 질문 표시','검토 시도 없음']);
 }
 if(fromUnit<=5){
 await open(18505,'팟캐스트 스레드 교차 재개');await click('초안 만들고 중단');await text('검수 대기');
 await choose('스레드','podcast-B');await click('초안 만들고 중단');
 await page.getByRole('button',{name:'초안 만들고 중단',exact:true}).waitFor({state:'visible'});
 await page.waitForFunction(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.includes('선택 스레드 재개'));return b&&!b.disabled;});
 await page.getByText('내용 확인 완료',{exact:true}).click();await page.waitForTimeout(500);
 if(!await page.getByRole('checkbox',{name:'내용 확인 완료',exact:true}).isChecked())throw new Error('B approval checkbox not checked');
 await click('선택 스레드 재개');await text('발행 준비 완료');await text('검수 대기');
 await shot('unit05-b-resumed.png',['A 실제 대본 생성 후 중단','B 실제 대본 생성 후 중단','B 확인/재개','A 대기 유지']);
 await choose('스레드','podcast-A');await click('선택 스레드 재개');await text('보류');await text('발행 준비 완료');
 await shot('unit05-final.png',['A 미승인 재개','A 보류/B 발행 준비 완료 유지']);
 }
 if(fromUnit<=6){
 await open(18506,'평가와 실패 진단실');await click('평가 실행');await text('실제 생성 및 Judge 평가 완료: 기준선: 날짜 무시 / dev');
 await shot('unit06-baseline.png',['기준선 dev','실제 배치 답변 + Judge','실제 판정 확인']);
 await page.getByText('후보: 적용 날짜 필터',{exact:true}).click();await click('평가 실행');await text('실제 생성 및 Judge 평가 완료: 후보: 적용 날짜 필터 / dev');
 await shot('unit06-candidate.png',['후보 날짜 필터/dev','실제 배치 답변 + Judge','실제 판정 확인']);
 await choose('데이터 분리','holdout');await click('평가 실행');await text('실제 생성 및 Judge 평가 완료: 후보: 적용 날짜 필터 / holdout');
 await shot('unit06-holdout.png',['고정 후보 holdout','실제 배치 답변 + Judge','실제 판정 확인']);
 }
 await page.goto('http://127.0.0.1:18500/index.html');await page.getByRole('heading',{level:1}).waitFor();
 await shot('book-desktop.png',['교재 1360px 확인']);
 await page.setViewportSize({width:390,height:844});
 for(const target of ['index.html',...Array.from({length:6},(_,i)=>`unit0${i+1}.html`)]){
  await page.goto('http://127.0.0.1:18500/'+target);await page.getByRole('heading',{level:1}).waitFor();
  const sizes=await page.evaluate(()=>({width:window.innerWidth,scroll:document.documentElement.scrollWidth}));
  if(sizes.scroll>sizes.width)throw new Error('HorizontalOverflow '+target);
  evidence.push({page:target,viewport:390,horizontalOverflow:false});
 }
 await page.goto('http://127.0.0.1:18500/index.html');await shot('book-mobile.png',['교재 7페이지 모바일 390px 가로 넘침 없음']);
 fs.writeFileSync(path.join(root,'evidence/browser.json'),JSON.stringify({browser:await browser.version(),captured_at:new Date().toISOString(),mode:'fresh real OpenAI API responses; no fallback',checks:evidence},null,2)+'\n');
 await browser.close();console.log('PASS real API browser interactions and responsive pages');
})().catch(async error=>{console.error(error.name,error.message);if(debugPage)await debugPage.screenshot({path:path.join(root,'evidence/browser-debug.png'),fullPage:true});process.exit(1)});
