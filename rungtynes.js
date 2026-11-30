/* Rungtynių archyvas. Kodas tik paslepia puslapį nuo atsitiktinių lankytojų – tai nėra tikra apsauga. */
(()=>{
const box=document.getElementById('rg'),K='ltn-rg';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const load=p=>fetch(p,{cache:'no-store'}).then(r=>r.ok?r.json():null).catch(()=>null);
let ok=false;try{ok=sessionStorage.getItem(K)==='1'}catch(e){}
if(ok)show();else{
  box.innerHTML='<form class="gate"><label for="code">Įveskite kodą</label><input id="code" type="password" autocomplete="off"><button>Atidaryti</button><p id="err" role="alert"></p></form>';
  box.querySelector('form').onsubmit=e=>{e.preventDefault();
    if(box.querySelector('#code').value.trim().toLowerCase()!=='panama'){box.querySelector('#err').textContent='Neteisingas kodas. Bandykite dar kartą.';return}
    try{sessionStorage.setItem(K,'1')}catch(_){}show()};
}
async function show(){
  box.innerHTML='<p class="empty">Kraunama…</p>';await mediaReady;
  const [m,sched,pl,man]=await Promise.all(['data/media.json','data/schedule.json','data/players.json','data/rankinis.json'].map(load));
  const ev=(m&&m.events)||{},players=(pl&&pl.players)||[],list=[],seen={};
  (sched||[]).forEach(g=>{const f=ev[g.event_id]&&ev[g.event_id].full;if(!f||seen[g.event_id])return;seen[g.event_id]=1;
    const names=players.filter(p=>p.team===g.team||p.team===g.opponent).map(p=>p.name);list.push({g,f,names,date:g.date})});
  Object.values((man&&man.videos)||{}).forEach(f=>{if(!f.eid)list.push({f,names:[],date:''})});
  list.sort((a,b)=>b.date.localeCompare(a.date));
  box.innerHTML=list.length?'<div class="gcs">'+list.map(({g,f,names,date})=>`<article class="gc W">
    ${g?`<div class="gc-meta">${new Date(date).toLocaleDateString('lt-LT',{timeZone:'America/Chicago',month:'long',day:'numeric'})}</div>
    ${[[g.team,g.for],[g.opponent,g.against]].map(([t,s])=>`<div class="gc-t"><span class="gc-n">${teamLogo(t,'tl')}<b>${esc(t)}</b></span><span class="gc-s w">${esc(s??'')}</span></div>`).join('')}
    <div>${esc(names.join(', '))}</div>`:`<div>${esc(f.title)}</div>`}
    <div class="gc-act"><button type="button" class="gt" data-id="${esc(f.id)}">▶ Žiūrėti</button></div></article>`).join('')+'</div>':'<p class="empty">Įrašų dar nėra. Įklijuokite nuorodą į data/rungtynes.txt.</p>';
  box.onclick=e=>{const b=e.target.closest('[data-id]');if(!b)return;
    document.querySelectorAll('.vwrap').forEach(v=>v.parentNode.querySelector('.gc-act').hidden=false);document.querySelectorAll('.vwrap').forEach(v=>v.remove());
    b.parentNode.hidden=true;b.closest('.gc').insertAdjacentHTML('beforeend',`<div class="vwrap"><iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(b.dataset.id)}?autoplay=1&playsinline=1" allow="autoplay; encrypted-media; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>`)};
}
})();
