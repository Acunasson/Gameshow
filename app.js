'use strict';
const $ = selector => document.querySelector(selector);
const main = $('main');
const demo = window.quizDemo;
const palette = ['#ffda90','#a5d7ff','#b3eed3','#e5b6fb','#feb6a9','#c9bcff'];
const letters = 'ABCD';
const escapeText = value => String(value).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
let state = {}, signature = '', endpoint = 0, request = 0, applied = 0, sequence = 0;
let key = location.hash.slice(1);
if (!demo && !key) {
  try { key = localStorage.getItem('tolv') || ''; } catch {}
}

function ornament() {
  const ticks = Array.from({length:61},(_,n) => {
    const length = n % 5 === 0 ? 21 : 8;
    return `<path transform="rotate(${(n-30)*3} 360 328)" d="M360 29v${length}" stroke-width="${length===21?2:1}"/>`;
  }).join('');
  return `<svg class="dial" viewBox="0 0 720 336" aria-hidden="true">
    <defs>
      <linearGradient id="fade" x2="0" y2="1">
        <stop stop-color="#ffe2a5"/><stop offset="1" stop-color="#edbc73" stop-opacity="0"/>
      </linearGradient>
      <path id="spark" d="M0 -19 Q1 -1 14 0 Q1 1 0 19 Q-1 1 -14 0 Q-1 -1 0 -19" fill="#ffe1a0"/>
    </defs>
    <g fill="none" stroke="url(#fade)" opacity=".55">
      <path d="M42 328a318 318 0 0 1 636 0"/><path d="M88 328a272 272 0 0 1 544 0"/>
    </g>
    <g stroke="#ffda90" opacity=".58">${ticks}</g>
    <use href="#spark" x="360" y="12"/><use href="#spark" x="89" y="107"/>
    <use href="#spark" x="640" y="137"/><use href="#spark" transform="translate(593 57) scale(.5)"/>
    <use href="#spark" transform="translate(131 79) scale(.45)"/>
  </svg>`;
}
const title = `<div class="hero">${ornament()}<small>Nyårsafton　·　2026 / 27</small><h1>Tolvslaget</h1></div>`;
const icon = '<svg viewBox="0 0 24 24"><path d="M3 9h4l5-4v14l-5-4H3z M16 9q3 3 0 6 M19 6q6 6 0 12"/>';
let audio, audible = false;
function soundButton() {
  $('#sound').innerHTML = icon + (audible?'':'<path d="M3 3l18 18"/>')+'</svg>';
  $('#sound').setAttribute('aria-label',audible?'Stäng av ljud':'Slå på ljud');
  $('#sound').setAttribute('aria-pressed',String(audible));
}
function notes(...tones) {
  if (!audible) return;
  tones.forEach((frequency,i)=>{
    const start=audio.currentTime+i*.12;
    const oscillator=audio.createOscillator(), gain=audio.createGain();
    oscillator.frequency.value=frequency;
    gain.gain.setValueAtTime(.0001,start);
    gain.gain.exponentialRampToValueAtTime(.09,start+.012);
    gain.gain.exponentialRampToValueAtTime(.0001,start+.55);
    oscillator.connect(gain).connect(audio.destination);
    oscillator.start(start);
    oscillator.stop(start+.56);
  });
}
soundButton();
$('#sound').onclick=()=>{
  audio = audio || new (window.AudioContext||window.webkitAudioContext)();
  audio.resume();
  audible=!audible;
  soundButton();
  notes(523,784);
};
$('#full').hidden=!document.fullscreenEnabled;
$('#full').onclick=()=>document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();

function action(label,kind='advance',secondary=false,disabled=false) {
  return `<button class="${secondary?'secondary':'action'}" data-action="${kind}" ${disabled?'disabled':''}>${label}${secondary?'':'<span aria-hidden="true">&#8594;</span>'}</button>`;
}
function avatar(name,index) {
  return `<i aria-hidden="true" style="--shade:${palette[index%palette.length]}">${escapeText(Array.from(name)[0].toUpperCase())}</i>`;
}
function ranks(board) {
  return '<div class="ranking">'+board.map(([name,score],i)=>
    `<div class="row"><span>${board.findIndex(row=>row[1]===score)+1}.</span>${avatar(name,i)}${escapeText(name)}<strong>${score} p</strong></div>`
  ).join('')+'</div>';
}
function lobby(s) {
  const {board,admin}=s;
  return title + `<p>${s.total} frågor　·　${s.duration} sekunder per fråga　·　1 poäng per rätt</p>`
    + (demo ? '<p>Spela mot fem testspelare. Du styr också frågorna.</p>'
      : admin ? `<p>Öppna på mobilen via samma wifi</p><h2>${escapeText(s.url)}</h2>`
      : '<p>Du är med! Vänta på att spelet börjar.</p>')
    + `<small>${board.length} spelare i lobbyn</small><div class="chips">`
    + board.map(([name],i)=>`<div class="pill">${avatar(name,i)}${escapeText(name)}</div>`).join('')
    + '</div>' + (admin?action(demo?'Starta demo':'Starta spelet','advance',false,!board.length):'');
}
function clock() {
  return `<svg class="clock" viewBox="0 0 100 100" role="img" aria-label="Tid kvar">
    <g fill="none" stroke-width="4" transform="rotate(-90 50 50)">
      <circle class="ticks" cx="50" cy="50" r="46"/>
      <circle class="remaining" cx="50" cy="50" r="46" stroke-linecap="round" stroke-dasharray="289.03"/>
    </g><text x="49" y="62" text-anchor="middle"></text></svg>`;
}
function options(s) {
  const show=s.phase==='result', playable=s.phase==='open'&&(!s.admin||demo);
  return '<div class="matrix">'+s.options.map((label,i)=>{
    const selected=i===s.choice;
    const style=show&&i===s.correct?'correct':selected?(show?'wrong':'selected'):'';
    const share=show?Math.round(s.votes[i]*100/Math.max(1,s.count)):0;
    const detail=show ? `<div class="fill" style="width:${share}%"></div><span>${i===s.correct?'✓ ':selected?'× ':''}${share}%</span>` : selected?'<span>✓</span>':'';
    return `<button class="choice ${style}" data-vote="${i}" aria-pressed="${selected}" ${playable?'':'disabled'}><b>${letters[i]}</b>${escapeText(label)}${detail}</button>`;
  }).join('')+'</div>';
}
function question(s) {
  const show=s.phase==='result', open=s.phase==='open';
  const n=s.round+1, total=s.board.length;
  const meta=`<div class="meta">Fråga ${String(n).padStart(2,'0')} / ${s.total}<em></em>${open?'Tid kvar':show?'Facit':'Svar låsta'}</div>`;
  let tools='';
  if (s.admin) {
    if (open) tools=action(demo?'Lås svaren':'Lås alla svar','lock',true,!demo&&s.count<total);
    else if (!show) tools=action('Visa rätt svar');
    else tools=action(n===s.total?'Visa vinnare':'Nästa fråga')+action('Poängställning','board',true);
  }
  let message='';
  if (!s.admin||demo) {
    if (show) message=s.choice===s.correct?'<strong>Rätt! +1 poäng</strong>':s.choice==null?'Du hann inte svara':'Du valde '+letters[s.choice];
    else if (s.choice!=null) message='<strong>Svar '+letters[s.choice]+(open?' sparat':' låst')+'</strong>'+(open?' · Du kan ändra dig':'');
    else message=open?'Välj ditt svar':'Inget svar registrerat';
  }
  const tally=show?`${s.votes[s.correct]} av ${total} fick rätt`:`<div class="meter"><div style="width:${100*s.count/total}%"></div></div>${s.count} av ${total} har svarat`;
  return meta+(open?clock():'')+`<h2>${escapeText(s.q)}</h2>`+options(s)
    +(show?`<p class="explain">${escapeText(s.reason)}</p>`:'')
    +`<div class="stats" role="status">${message}${message&&s.admin?' · ':''}${s.admin?tally:''}</div>`
    +(tools?`<div class="controls">${tools}</div>`:'');
}
function finale(s) {
  const best=s.board[0][1];
  const winners=s.board.filter(([,score])=>score===best).map(([name])=>escapeText(name));
  return '<div class="symbol">✦</div><small>'+ (winners.length>1?'Delad seger':'Kvällens vinnare')+' · '+best+' poäng</small>'
    +'<h2>'+winners.join(' &amp; ')+'</h2>'+ranks(s.board)+(s.admin?action('Spela igen'):'')
    +'<div class="rain" aria-hidden="true">'+Array.from({length:55},(_,i)=>
      `<i style="left:${Math.random()*98}%;background:${palette[i%6]};animation-delay:${Math.random()*1.5}s"></i>`).join('')+'</div>';
}
let showingBoard=false;
let joining=false;
function render(s,changed) {
  $('#tag').textContent=demo?'Demo':s.admin?'Spelledare':s.name? s.name+' · '+s.score+' p':'Nyår 2027';
  if (s.guest) {
    main.innerHTML=title+'<form><input aria-label="Spelarnamn" autocomplete="nickname" placeholder="Ditt namn" maxlength="18" required><button class="action">Gå med →</button></form>';
  } else if (s.phase==='lobby') main.innerHTML=lobby(s);
  else if (s.phase==='final') main.innerHTML=finale(s);
  else if (showingBoard) main.innerHTML='<small>Efter fråga '+(s.round+1)+'</small><h2>Poängställning</h2>'+ranks(s.board)+action('Tillbaka till facit','board',true);
  else main.innerHTML=question(s);
  if (changed) {
    main.classList.remove('enter');
    void main.offsetHeight;
    main.classList.add('enter');
    window.scrollTo(0,0);
    if (s.phase==='locked') notes(293,220);
    if (s.phase==='result') notes(523,659,784);
    if (s.phase==='final') notes(392,523,659,784,1046);
  }
}
function tick() {
  const face=$('.clock');
  if (!face) return;
  const left=Math.max(0,endpoint-performance.now())/1000;
  face.querySelector('text').textContent=Math.ceil(left);
  face.querySelector('.remaining').style.strokeDashoffset=289.03*(1-left/state.duration);
  face.classList.toggle('urgent',left<=5);
  if (!left) main.querySelectorAll('.choice').forEach(button=>button.disabled=true);
}
async function send(body) {
  if (demo) return demo.play(body);
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),3500);
  try {
    const res=await fetch('/game',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(body),signal:controller.signal});
    if (!res.ok) throw Error();
    return await res.json();
  } finally {clearTimeout(timeout);}
}
async function sync(action,extra={}) {
  const id=++request;
  try {
    const s=await send({action,key,round:state.round,phase:state.phase,...extra});
    if (s.error) { $('aside').textContent=s.error;return; }
    if (s.key) {
      key=s.key;
      try {localStorage.setItem('tolv',key);} catch {}
      return sync();
    }
    if (id<applied) return;
    applied=id;
    if (!s.guest||$('aside').textContent.startsWith('Kontakt')) $('aside').textContent='';
    const changed=s.phase!==state.phase||s.round!==state.round;
    if (changed) {sequence=0;showingBoard=false;}
    sequence=Math.max(sequence,s.seq||0);
    state=s;
    endpoint=performance.now()+s.left*1000;
    const next=JSON.stringify({...s,left:0,count:s.admin?s.count:0});
    if (signature!==next) {signature=next;render(s,changed);}
    tick();
  } catch (error) {
    if (id>=applied) $('aside').textContent='Kontakt saknas. Försöker igen …';
    console.error(error);
  }
}
main.addEventListener('submit',event=>{
  event.preventDefault();
  if (joining) return;
  joining=true;
  sync('join',{name:event.target.elements[0].value}).finally(()=>{joining=false;});
});
main.addEventListener('click',event=>{
  const button=event.target.closest('button');
  if (!button||button.disabled) return;
  if (button.dataset.vote!==undefined) sync('vote',{choice:Number(button.dataset.vote),seq:++sequence});
  const action=button.dataset.action;
  if (action==='board') {showingBoard=!showingBoard;render(state,true);}
  else if (action) sync(action);
});
if (demo) {
  document.body.classList.add('demo');
  const mode=$('#mode');
  mode.hidden=false;
  mode.textContent='Mobilvy';
  mode.onclick=()=>{mode.textContent=document.body.classList.toggle('phone')?'TV-vy':'Mobilvy';};
}
sync();
setInterval(()=>{if (!document.hidden&&(demo||key||!signature)) sync();},demo?200:400);
setInterval(tick,60);
document.addEventListener('visibilitychange',()=>{if (!document.hidden) sync();});
