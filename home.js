/* Titulinis: vakaro geriausieji (5 kategorijos), nuotrauka iš ESPN, dienos rungtynės ir savaitės kalendorius */
const $=s=>document.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
async function load(p){try{const r=await fetch(p,{cache:'no-store'});if(!r.ok)throw 0;return await r.json()}catch(e){return null}}
const GS=g=>g.pts+0.4*g.fgm-0.7*g.fga-0.4*(g.fta-g.ftm)+0.5*g.reb+g.stl+0.7*g.ast+0.7*g.blk-0.4*(g.pf||0)-g.to;
const D=d=>new Date(d+'T12:00:00'),iso=d=>d.toISOString().slice(0,10);
const monday=d=>{const m=D(d);m.setDate(m.getDate()-((m.getDay()+6)%7));return iso(m)};
const addDays=(d,n)=>{const x=D(d);x.setDate(x.getDate()+n);return iso(x)};
const lt=(iso,o)=>new Date(iso).toLocaleString('lt-LT',Object.assign({timeZone:'Europe/Vilnius'},o));
const fm=d=>D(d).toLocaleDateString('lt-LT',{month:'long',day:'numeric'});
const wd=d=>D(d).toLocaleDateString('lt-LT',{weekday:'short'}).replace('.','');
const usDate=iso=>new Date(new Date(iso).getTime()-6*3600e3).toISOString().slice(0,10); /* kaip update.py us_date */
function sc(g){const n=String(g.score).split('-').map(Number);if(n.length<2||n.some(isNaN))return '';const h=Math.max(...n),l=Math.min(...n);return g.result==='L'?`${l}–${h}`:`${h}–${l}`}
const rk=r=>r?`<span class="rk">#${r}</span>`:'';
const CATS=[['pts','TAŠKAI','tšk.'],['reb','ATKOVOTI','atk.'],['ast','PERDAVIMAI','perd.'],['stl','PERIMTI','perim.'],['blk','BLOKAI','blok.']];
const S={players:[],byId:{},sched:[],photos:{photos:{}},res:[],rows:[],evDate:{},day:null,week:null,f:''};

const media=eid=>((S.media&&S.media.events)||{})[eid]||{};
const short=n=>{const w=String(n).split(' ');return w.length>1?w[0][0]+'. '+w.slice(1).join(' '):n};
/* Rungtynių kortelė: rezultatų lentelė, lietuviai, veiksmų juosta (Boxscore · Pilnos rungtynės · Highlights) ir grotuvas */
function resCard(r){
  const m=media(r.eid),win=r.result==='W',fo=r.for,ag=r.against,has=fo!=null&&ag!=null;
  const chips=r.pl.map(p=>{const pp=S.byId[p.id]||{id:p.id,name:p.name,team:r.team};
    return `<a class="pch" style="--tc:${teamColor(r.team)}" href="players/${esc(p.id)}.html">${avatar(pp,'sm')}<b>${esc(short(p.name))}</b>${[p.pts,p.reb,p.ast,p.stl,p.blk].filter(v=>v>=10).length>=3?'<em>TD</em>':[p.pts,p.reb,p.ast,p.stl,p.blk].filter(v=>v>=10).length===2?'<em>DD</em>':''}<span class="pln"><b>${p.pts}</b> tšk · <b>${p.reb}</b> atk · <b>${p.ast}</b> perd</span></a>`}).join('');
  const tab=(k,ic,l)=>`<button type="button" class="gt mv" data-k="${k}">${ic}<span class="short">${l}</span></button>`;
  return `<article class="gc ${win?'W':'L'}" data-e="${esc(r.eid)}">
   <div class="gc-b"><div class="gc-t"><span class="gc-n">${teamLogo(r.team,'tl')}<b>${esc(r.team)}</b>${confChip(r.team)}</span><span class="gc-s${win?' w':''}">${has?esc(fo):sc(r)}</span></div>
   <div class="gc-t op"><span class="gc-n">${teamLogo(r.opp,'tl')}<span>${esc(r.opp||'?')}</span>${oppChip(r.opp)||rk(r.rank)}</span>${has?`<span class="gc-s${win?'':' w'}">${esc(ag)}</span>`:''}</div></div>
   <div class="gc-side"><div class="gc-meta">${win?'PERGALĖ':'PRALAIMĖJIMAS'} · ${r.home?'NAMUOSE':'IŠVYKOJE'}</div>
   <div class="gc-act"><button type="button" class="gt bx" data-e="${esc(r.eid)}">📋<span class="short">Box</span></button>${m.full?tab('full','<i class="yt">▶</i>','Pilnos'):''}${m.hl?tab('hl','⚡','HL'):''}</div></div>
   <div class="gc-who">${chips}</div>
   <div class="gc-pl" hidden></div></article>`}
/* grotuvas kortelės viduje: YouTube (nocookie) arba ESPN video; nieko nesiunčiama ir nesaugoma */
function openPlayer(card,k){
  const m=media(card.dataset.e)[k==='full'?'full':'hl'];if(!m)return;
  const box=card.querySelector('.gc-pl'),same=!box.hidden&&box.dataset.k===k;
  document.querySelectorAll('.gc-pl').forEach(b=>{b.hidden=true;b.innerHTML='';b.dataset.k=''});document.querySelectorAll('.gt.mv.on').forEach(b=>b.classList.remove('on'));
  if(same)return;
  card.querySelector(`.mv[data-k="${k}"]`).classList.add('on');box.dataset.k=k;box.hidden=false;
  const cap=(t,l,u)=>`<div class="vcap"><span>${esc(t)}</span><a href="${esc(l)}" target="_blank" rel="noopener">${u} ↗</a></div>`;
  if(m.kind==='yt')box.innerHTML=`<div class="vwrap"><iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(m.id)}?autoplay=1&rel=0&playsinline=1" title="${esc(m.title)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>`+cap((m.ch?m.ch+' · ':'')+m.title,'https://www.youtube.com/watch?v='+m.id,'YouTube');
  else if(m.src)box.innerHTML=`<div class="vwrap"><video controls autoplay playsinline src="${esc(m.src)}"${m.thumb?` poster="${esc(m.thumb)}"`:''}></video></div>`+cap(m.title,m.link||'#','ESPN');
  else box.innerHTML=`<a class="vwrap vlink" href="${esc(m.link||'#')}" target="_blank" rel="noopener">${m.thumb?`<img src="${esc(m.thumb)}" alt="" referrerpolicy="no-referrer">`:''}<span class="pbtn">▶</span><span class="vtag">ESPN · žiūrėti</span></a>`+cap(m.title,m.link||'#','ESPN');
  box.scrollIntoView({block:'nearest',behavior:'smooth'});
}
function upCard(g){
  const ltp=S.players.filter(p=>p.team===g.team);
  return `<div class="rc"><div class="m">${teamLogo(g.team,'tl xs')}${esc(g.team)}${confChip(g.team)} · ${g.home?'namuose':'išvykoje'}</div>
  <div class="sc">${lt(g.date,{hour:'2-digit',minute:'2-digit'})} · ${g.home?'prieš':'@'} ${teamLogo(g.opponent,'tl xs')}${esc(g.opponent)}${oppChip(g.opponent)||rk(g.opp_rank)}</div>
  <div class="who">${ltp.map(p=>`<a href="players/${esc(p.id)}.html" style="color:var(--ac);text-decoration:none">${esc(p.name)}</a>`).join(' · ')}</div></div>`}

/* ---- kuriais rodikliais žaidėjas išsiskyrė (3 ryškiausi) ---- */
const REF={pts:20,reb:10,ast:7,stl:3,blk:3,tpm:4};
function topStats(g){
  const c=[];
  [['pts','tšk.'],['reb','atk.'],['ast','perd.'],['stl','perim.'],['blk','blok.']].forEach(([k,u])=>{if(g[k]>0)c.push({k,w:g[k]/REF[k],v:String(g[k]),u})});
  if(g.tpm>=2)c.push({k:'tpm',w:g.tpm/REF.tpm,v:`${g.tpm}/${g.tpa}`,u:'tritaškiai'});
  if(g.fga>=6&&g.fgm/g.fga>=.6)c.push({k:'fg',w:(g.fgm/g.fga)/.62*Math.min(1,g.fga/10)*1.1,v:Math.round(g.fgm/g.fga*100)+'%',u:`metimai (${g.fgm}/${g.fga})`});
  if(g.fta>=5&&g.ftm===g.fta)c.push({k:'ft',w:.8,v:`${g.ftm}/${g.fta}`,u:'baudos'});
  return c.sort((a,b)=>b.w-a.w).slice(0,3);
}
const statLine=t=>t.map(x=>`${x.v} ${x.u}`).join(' · ');
const ddN=g=>['pts','reb','ast','stl','blk'].filter(k=>g[k]>=10).length;
const isDD=g=>ddN(g)>=2;
const ddLabel=g=>ddN(g)>=3?'TRIPLE-DOUBLE':ddN(g)===2?'DOUBLE-DOUBLE':'';
const headUrl=p=>p.espn_id?`https://a.espncdn.com/i/headshots/mens-college-basketball/players/full/${p.espn_id}.png`:((window.PHOTOS[p.id]&&window.PHOTOS[p.id].url)||p.photo||'').replace('width=100&height=100','width=500&height=500');

/* ---- nuotraukos tinkamumas (euristika pagal parašą ir dydį; ESPN neleidžia „pamatyti“, ar kadras iš arti) ---- */
const PHOTO_MIN=4;
const BAD=/huddle|bench|coach|fans|crowd|team\b|teammates|players|scoreboard|tip-?off|cheerleader|mascot|band\b|staff|trainer|referee|official|timeout|national anthem/i;
const GOOD=/reacts|celebrat|smil|looks on|poses|portrait|handles|dribbl|drives|shoots|dunk|scores|rebound|blocks|steals|passes|lays|yell|roar|flex/i;
function photoScore(ph,p){
  const cap=String(ph.caption||''),sn=p.name.split(' ').slice(-1)[0].toLowerCase(),i=cap.toLowerCase().indexOf(sn);let s=0;
  if(i>=0)s+=i<80?2:1;
  if((ph.w||0)>=1000)s+=1;
  if(GOOD.test(cap))s+=1;
  if(BAD.test(cap))s-=3;
  if((cap.match(/[A-Z][a-z]+ [A-Z][a-z]+/g)||[]).length>2)s-=1;
  if(ph.w&&ph.h){const r=ph.w/ph.h;if(r>1.75)s-=1;if(r<=1.35)s+=1}
  return s;
}
/* 1) to vakaro gera nuotrauka, 2) gera archyvinė nuotrauka su šiuo žaidėju, 3) null → maketas */
function pickPhoto(best){
  const P=(S.photos&&S.photos.photos)||{},ov=(S.hero||{})[S.day];
  if(ov&&typeof ov==='object'&&ov.photo)return {url:ov.photo,caption:ov.caption||'',credit:ov.credit||'',kind:'game'};
  const mine=[];Object.keys(P).forEach(e=>(P[e]||[]).forEach(x=>{if(x.player===best.p.id)mine.push({...x,e,date:S.evDate[e]||'',score:photoScore(x,best.p)})}));
  const good=mine.filter(x=>x.score>=PHOTO_MIN);
  const same=good.filter(x=>x.e===best.eid).sort((a,b)=>b.score-a.score)[0];if(same)return {...same,kind:'game'};
  const other=good.filter(x=>x.e!==best.eid).sort((a,b)=>b.score-a.score||b.date.localeCompare(a.date))[0];
  return other?{...other,kind:'other'}:null;
}
const dur=s=>{s=Math.round(+s||0);return s?`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`:''};
const meta=best=>`${esc(best.p.team)} · ${best.g.home?'prieš':'@'} ${esc(best.g.opponent)} · ${esc(best.g.result||'')} ${esc(sc(best.g))}`;
const shareBtn='';
function videoHero(best,v){
  const g=best.g,link=v.link||'';
  return `<div class="hph-link vid" style="--tc:${teamColor(best.p.team)}"><div class="hph-img">
    <a class="vplay" href="${esc(link||'#')}" target="_blank" rel="noopener" data-src="${esc(v.src||'')}" data-poster="${esc(v.thumb||'')}" data-link="${esc(link)}" aria-label="Paleisti ESPN vaizdo įrašą">
      ${v.thumb?`<img src="${esc(v.thumb)}" alt="" referrerpolicy="no-referrer">`:''}<span class="pbtn">▶</span><span class="vtag">ESPN VIDEO${dur(v.duration)?' · '+dur(v.duration):''}</span></a></div>
    <div class="hph-txt"><div class="kick">VAKARO ŽAIDĖJAS · ${esc(fm(S.day))}</div><h2><a href="players/${esc(best.p.id)}.html" style="color:inherit;text-decoration:none">${esc(best.p.name)}</a></h2>
    <div class="hl2">${esc(statLine(topStats(g)))}</div><div class="hm">${meta(best)}</div>
    ${v.headline?`<div class="vh">${esc(v.headline)}</div>`:''}</div></div>${shareBtn}`;
}
/* Maketas (kai nėra geros nuotraukos): ESPN portretas + švytėjimas + trys išsiskyrę rodikliai – tinka ir kaip socialinio tinklo įrašas */
function posterHero(best){
  const g=best.g,p=best.p,tiles=topStats(g),sur=p.name.split(' ').slice(-1)[0].toUpperCase(),hu=headUrl(p),ini=p.name.split(' ').map(w=>w[0]).slice(0,2).join('');
  return `<a class="hph-link poster" href="players/${esc(p.id)}.html" style="--tc:${teamColor(p.team)}"><div class="pbg"><span class="pbig">${esc(sur)}</span></div>
   <div class="hph-img">${hu?`<img class="pimg" src="${esc(hu)}" alt="" referrerpolicy="no-referrer" onerror="this.replaceWith(Object.assign(document.createElement('span'),{className:'pini',textContent:'${esc(ini)}'}))">`:`<span class="pini">${esc(ini)}</span>`}</div>
   <div class="hph-txt"><div class="kick">VAKARO ŽAIDĖJAS · ${esc(fm(S.day))}${isDD(g)?' <i class="ddtag">'+ddLabel(g)+'</i>':''}</div><h2>${esc(p.name)}</h2><div class="hm">${meta(best)}</div>
   <div class="pst">${tiles.map(t=>`<div class="pt3"><b>${esc(t.v)}</b><span>${esc(t.u)}</span></div>`).join('')}</div></div></a>${shareBtn}`;
}
function heroHTML(rows){
  S.heroBest=null;
  if(!rows.length)return `<div class="hph-empty"><b>Tą dieną lietuviai nežaidė</b><span>Pasirink kitą dieną kalendoriuje.</span></div>`;
  const best=rows.slice().sort((a,b)=>b.gs-a.gs)[0],g=best.g;S.heroBest=best;
  const ov=(S.hero||{})[S.day],vid=(((S.photos||{}).videos||{})[best.eid]||[]).find(x=>x.player===best.p.id);
  if(ov==='poster')return posterHero(best);
  if(vid&&(vid.thumb||vid.src)&&ov!=='photo')return videoHero(best,vid);
  const ph=pickPhoto(best);
  if(!ph)return posterHero(best);
  return `<a class="hph-link" href="players/${esc(best.p.id)}.html" style="--tc:${teamColor(best.p.team)}"><div class="hph-img"><img class="gp" src="${esc(ph.url)}" alt="${esc(ph.caption||best.p.name)}" referrerpolicy="no-referrer" onerror="this.closest('.hph').classList.add('nophoto');this.remove()"></div>
   <div class="hph-shade"></div><div class="hph-txt"><div class="kick">VAKARO ŽAIDĖJAS · ${esc(fm(S.day))}${isDD(g)?' <i class="ddtag">'+ddLabel(g)+'</i>':''}</div><h2>${esc(best.p.name)}</h2>
   <div class="hl2">${esc(statLine(topStats(g)))}</div><div class="hm">${meta(best)}</div></div></a>
   <figcaption>${esc((ph.caption||'').slice(0,110))}${ph.credit?` · Foto: ${esc(ph.credit)}`:' · ESPN'}${ph.kind==='other'?' · archyvinė':''}</figcaption>${shareBtn}`;
}
function catsHTML(rows){
  if(!rows.length)return '';
  return CATS.map(([k,t,u])=>{
    const top=rows.filter(r=>r.g[k]>0).sort((a,b)=>b.g[k]-a.g[k]||b.gs-a.gs).slice(0,3);
    if(!top.length)return `<section class="cc"><h3>${t}</h3><p class="empty">Nieko nebuvo</p></section>`;
    const [a,...rest]=top;
    return `<section class="cc"><h3>${t}</h3>
    <a class="ccl" href="players/${esc(a.p.id)}.html">${avatar(a.p,'md')}<div class="cn"><b>${esc(a.p.name)}</b><span>${esc(a.p.team)}</span></div><div class="cv">${a.g[k]}<small>${u}</small></div></a>
    ${rest.map(r=>`<a class="ccr" href="players/${esc(r.p.id)}.html"><span>${esc(r.p.name)}</span><b>${r.g[k]}</b></a>`).join('')}</section>`}).join('');
}

function drawDay(){
  const day=S.day,rows=S.rows.filter(r=>r.g.date===day);
  $('#hph').innerHTML=heroHTML(rows);$('#hph').classList.toggle('empty',!rows.length);
  $('#cats').innerHTML=catsHTML(rows);$('#hero').classList.toggle('noday',!rows.length);
  const res=S.res.filter(r=>r.date===day&&(!S.f||(S.f==='V'?(media(r.eid).full||media(r.eid).hl):r.result===S.f)));
  const up=S.sched.filter(g=>g.state!=='post'&&usDate(g.date)===day).sort((a,b)=>a.date.localeCompare(b.date));
  let h='';
  if(res.length)h+=`<div class="dayh">Rezultatai · ${res.length}</div>`+`<div class="gcs">${res.map(resCard).join('')}</div>`;
  if(up.length&&!S.f)h+=`<div class="dayh">Dar nesužaista / artimiausios · ${up.length}</div>`+up.map(upCard).join('');
  $('#list').innerHTML=h||`<p class="empty">${S.f?'Pagal pasirinktą filtrą nieko nėra':'Šią dieną lietuvių komandų rungtynių nebuvo'}</p>`;
}
function drawWeek(){
  const mon=S.week,days=[...Array(7)].map((_,i)=>addDays(mon,i)),cnt={};
  S.res.forEach(r=>{cnt[r.date]=(cnt[r.date]||0)+1});
  S.sched.filter(g=>g.state!=='post').forEach(g=>{const d=usDate(g.date);cnt[d]=(cnt[d]||0)+1});
  const a0=D(days[0]),b0=D(days[6]);$('#wlab').textContent=a0.getMonth()===b0.getMonth()?fm(days[0]).replace(' d.','')+'–'+b0.getDate()+' d.':fm(days[0])+' – '+fm(days[6]);
  $('#days').innerHTML=days.map(d=>`<button type="button" class="dchip${d===S.day?' on':''}${cnt[d]?'':' off'}" data-d="${d}"><b>${D(d).getDate()}</b><span>${esc(wd(d))}</span><i>${cnt[d]||''}</i></button>`).join('');
  document.querySelectorAll('.dchip').forEach(b=>b.onclick=()=>{S.day=b.dataset.d;drawWeek();drawDay()});
  $('#wdate').value=S.day;
}
function go(day){S.day=day;S.week=monday(day);drawWeek();drawDay()}

(async()=>{
  await mediaReady;
  S.players=(await load('data/players.json'))?.players||[];S.players.forEach(p=>S.byId[p.id]=p);
  S.sched=(await load('data/schedule.json'))||[];S.hero=(await load('data/hero.json'))||{};S.media=(await load('data/media.json'))||{events:{}};S.photos=(await load('data/gamephotos.json'))||{photos:{}};
  const stt=await load('data/stats.json');$('#upd').textContent=stt?.updated?`Atnaujinta: ${stt.updated}`:'';
  const files=await Promise.all(S.players.map(p=>load(`data/games/${p.id}.json`)));
  const rank={},fa={},map={};S.sched.forEach(g=>{rank[g.event_id+'|'+g.team]=g.opp_rank;fa[g.event_id+'|'+g.team]=[g.for,g.against]});
  S.players.forEach((p,i)=>(files[i]||[]).forEach(g=>{
    if(!(g.min>0))return;S.evDate[g.event_id]=g.date;S.rows.push({p,g,eid:g.event_id,gs:GS(g)});
    const k=g.event_id+'|'+p.team;map[k]=map[k]||{eid:g.event_id,date:g.date,team:p.team,opp:g.opponent,home:g.home,result:g.result,score:g.score,rank:rank[k],for:(fa[k]||[])[0],against:(fa[k]||[])[1],pl:[]};
    map[k].pl.push({id:p.id,name:p.name,pts:g.pts,reb:g.reb,ast:g.ast,stl:g.stl,blk:g.blk,min:g.min})}));
  S.res=Object.values(map).sort((a,b)=>b.date.localeCompare(a.date));
  /* pradinė diena: naujausia su rezultatais; jei nėra – artimiausia suplanuota */
  const dates=S.res.map(r=>r.date).sort(),first=dates.at(-1)||usDate((S.sched[0]||{}).date||new Date().toISOString())||new Date().toISOString().slice(0,10);
  $('#wprev').onclick=()=>go(addDays(S.week,-7));$('#wnext').onclick=()=>go(addDays(S.week,7));
  $('#wdate').onchange=e=>{if(e.target.value)go(e.target.value)};
  $('.wcal').addEventListener('click',e=>{const i=$('#wdate');if(e.target!==i&&i.showPicker){try{i.showPicker()}catch(_){}}});
  document.querySelectorAll('#hf button').forEach(b=>b.onclick=()=>{S.f=b.dataset.f;document.querySelectorAll('#hf button').forEach(x=>x.classList.toggle('on',x===b));drawDay()});
  $('#list').addEventListener('click',e=>{const b=e.target.closest('.mv');if(!b)return;e.preventDefault();openPlayer(b.closest('.gc'),b.dataset.k)});
  $('#hph').addEventListener('click',e=>{
    const a=e.target.closest('.vplay');if(!a||!a.dataset.src)return;e.preventDefault();
    const box=a.closest('.hph-img'),v=document.createElement('video');v.controls=true;v.autoplay=true;v.playsInline=true;v.src=a.dataset.src;if(a.dataset.poster)v.poster=a.dataset.poster;
    v.onerror=()=>{box.replaceChildren(a);$('#hph').classList.remove('playing');if(a.dataset.link)window.open(a.dataset.link,'_blank','noopener')};
    box.replaceChildren(v);$('#hph').classList.add('playing')});
  let sx=null,sy=0;const L=$('#list');
  L.addEventListener('touchstart',e=>{sx=e.touches[0].clientX;sy=e.touches[0].clientY},{passive:true});
  L.addEventListener('touchend',e=>{if(sx==null)return;const dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;sx=null;
    if(Math.abs(dx)>90&&Math.abs(dx)>2*Math.abs(dy))go(addDays(S.day,dx<0?1:-1))},{passive:true});
  go(first);
})();
