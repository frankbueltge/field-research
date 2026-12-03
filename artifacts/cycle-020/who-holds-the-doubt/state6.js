// State 6 (reading 103, after the presentation): what the log rewrote. One square per 2026 notification that the NRC's
// daily reports carry more than once, coloured by whether words already posted were later taken out or replaced, and
// the eight that changed what a report says. Draws from data103.js (window.R103), written by reading103.py. No library.
(function(){
const R=window.R103; if(!R) return;
const NS='http://www.w3.org/2000/svg';
function el(n,a,p){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function txt(n,a,s,p){const e=el(n,a,p);e.textContent=s;return e;}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const fmt=d8=>Number(d8.slice(6,8))+' '+MON[Number(d8.slice(4,6))-1];
const URL='https://www.nrc.gov/documents-reports/document-collections/events-reports-associated-with/event-notification-reports/2026/';
const link=d8=>'<a href="'+URL+d8+'en">'+esc(fmt(d8))+'</a>';
const PAIR={u:'the same words',a:'words added only',m:'a passage moved',c:'words taken out or replaced'};
const WHAT={a:'form',b:'a number or a name',c:'who gave the word',d:'what the report says'};
const GROUPS=[['Agreement State','AGREEMENT STATE'],['Power Reactor','POWER REACTOR'],['Non-Agreement State','NON-AGREEMENT STATE'],
  ['Part 21','PART 21'],['Hospital','HOSPITAL'],['Fuel Cycle Facility','FUEL CYCLE FACILITY'],['Non-Power Reactor','NON-POWER REACTOR'],
  ['Independent Spent Fuel Storage Installation','SPENT FUEL STORAGE']];
const cls=r=>r.c.includes('c')?((r.w||[]).includes('d')?'d':'x'):r.c.includes('a')?'a':'u';
const byN=Object.fromEntries(R.rows.map(r=>[String(r.n),r]));
const Q=R.quotes||{};

function detail(id){
  const r=byN[id]; if(!r) return '';
  let h='<h3>EN '+esc(r.n)+' · '+esc(r.k)+'</h3><p class="sub">Carried by '+r.p.length+' daily reports: '+r.p.map(link).join(', ')+'.</p><dl>';
  h+='<dt>From one posting to the next</dt><dd><ol>'+r.c.map((c,i)=>'<li>'+esc(fmt(r.p[i]))+' to '+esc(fmt(r.p[i+1]))+': '+esc(PAIR[c])+'</li>').join('')+'</ol></dd>';
  const q=Q[id];
  if(q){
    h+='<dt>What changed</dt><dd>'+(r.w||[]).map(k=>esc(WHAT[k])).join('; ')+'</dd>';
    h+='<dt>Before, '+link(q.from)+'</dt><dd><del>'+esc(q.before)+'</del></dd>';
    h+='<dt>After, '+link(q.to)+'</dt><dd>'+(q.after==null?'<span class="note">Taken out: the passage is not in the later posting.</span>':'<ins>'+esc(q.after)+'</ins>')+'</dd>';
    if(q.note) h+='<dt>Note</dt><dd>'+esc(q.note)+'</dd>';
  }
  return h+'</dl>';
}
const svg=document.getElementById('rewrote6');
const det=document.getElementById('d6detail');
function select(id){
  svg.querySelectorAll('rect.c').forEach(e=>e.classList.toggle('sel',e.dataset.n===id));
  det.innerHTML=detail(id);
}
if(svg){
  const X0=250,X1=1005,P=14,S=11,PER=Math.floor((X1-X0)/P);
  let y=10;
  for(const [kind,label] of GROUPS){
    const list=R.rows.filter(r=>r.k===kind).sort((a,b)=>a.n-b.n);
    if(!list.length) continue;
    y+=16;
    const ch=list.filter(r=>r.c.includes('c')).length;
    txt('text',{class:'gh',x:8,y:y+9},label+' ('+list.length+')',svg);
    txt('text',{class:'gs',x:8,y:y+23},ch?ch+' rewritten':'none rewritten',svg);
    list.forEach((r,i)=>{
      const xx=X0+(i%PER)*P, yy=y+Math.floor(i/PER)*P, id=String(r.n), k=cls(r);
      const coloured=k==='x'||k==='d';
      const g=el('g',coloured?{class:'k',tabindex:'0',role:'button','aria-label':'EN '+id+', '+kind+': '+(k==='d'?'changed what the report says':'words taken out or replaced')}:{class:'k'},svg);
      const rc=el('rect',{class:'c '+k,x:xx,y:yy,width:S,height:S,rx:1.5,'data-n':id},g);
      g.addEventListener('click',()=>select(id));
      if(coloured) g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(id);}});
    });
    y+=Math.max(2,Math.ceil(list.length/PER))*P+6;
  }
  svg.setAttribute('viewBox','0 0 1020 '+(y+10));
}
const tb=document.querySelector('#subst6 tbody');
if(tb){
  tb.innerHTML=R.substance_events.map(n=>{const r=byN[String(n)], q=Q[String(n)];
    return '<tr><td>EN '+esc(n)+'<br><span class="note">'+esc(r.k)+'</span></td><td>'+link(q.from)+' to '+link(q.to)+'</td><td><del>'+esc(q.before)+'</del> '+
      (q.after==null?'<span class="note">(taken out)</span>':'→ <ins>'+esc(q.after)+'</ins>')+'<br><span class="note">'+esc(q.note)+'</span></td></tr>';}).join('');
}
})();
