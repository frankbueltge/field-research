// State 5 (reading 102, after the presentation): where the doubt sat. The 22 Part 21 events of the NRC's 2026 log on a
// time line, solid from the day the log names a US plant that holds the part; the two readings' disagreements and their
// rulings. Draws from data102.js (window.R102), written by reading102.py. No library.
(function(){
const R=window.R102; if(!R) return;
const NS='http://www.w3.org/2000/svg';
function el(n,a,p){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function txt(n,a,s,p){const e=el(n,a,p);e.textContent=s;return e;}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const day=s=>{const [y,m,d]=s.split('-').map(Number);return Date.UTC(y,m-1,d)/864e5;};
const fmt=s=>{const [y,m,d]=s.split('-').map(Number);return d+' '+MON[m-1]+(y!==2026?' '+y:'');};
const iso=s=>s.length===8?s.slice(0,4)+'-'+s.slice(4,6)+'-'+s.slice(6,8):s;
const CODE={named:'a US plant named',unknown:'the plants said to be unknown',none:'no plant named'};
const rows=R.rows, byN=Object.fromEntries(rows.map(r=>[String(r.n),r]));
const END='2026-11-25';
const groups=[
  ['THE FOUR OPEN EVALUATIONS',rows.filter(r=>r.open_evaluation)],
  ['OTHER REPORTS BY THE SUPPLIER OF THE PART',rows.filter(r=>!r.open_evaluation&&r.reporter==='supplier')],
  ['REPORTS BY THE LICENSEE OF THE PLANT',rows.filter(r=>r.reporter==='licensee')]];

const svg=document.getElementById('where5');
const det=document.getElementById('d5detail');
const X0=300,X1=1005,D0=day('2026-01-01'),D1=day('2026-11-30');
const x=s=>X0+(day(s)-D0)/(D1-D0)*(X1-X0);
const TOP=24, RH=19, GH=26;
function detail(id){
  const r=byN[id]; if(!r) return '';
  const first=iso(r.first_day);
  let h='<h3>EN '+esc(r.n)+' · '+esc(r.rep_org)+'</h3><p class="sub">Reported by the '+esc(r.reporter)+(r.open_evaluation?', an open evaluation':'')+
    '; made to the regulator '+esc(fmt(r.nd))+', first in the 2026 log '+esc(fmt(first))+'.</p><dl>';
  h+='<dt>First day: '+esc(CODE[r.plant_first])+'</dt><dd>'+(r.plant_first_q?'<q>'+esc(r.plant_first_q)+'</q>':'<span class="note">No passage: the text names no plant.</span>')+'</dd>';
  h+='<dt>Last report read: '+esc(CODE[r.plant_last])+'</dt><dd>'+(r.plant_last_q?'<q>'+esc(r.plant_last_q)+'</q>':'<span class="note">No passage: the text names no plant.</span>')+'</dd>';
  if(r.plant_day) h+='<dt>Plant first named</dt><dd>in the update of '+esc(fmt(r.plant_day))+', '+esc(r.plant_days_after_notification)+' days after the report; in the log from '+esc(fmt(r.plant_posted))+(r.after_close==='yes'?', after the report that called itself final':'')+'.</dd>';
  if(r.foreign) h+='<dt>Not counted</dt><dd>'+esc(r.foreign)+'</dd>';
  if(r.note) h+='<dt>Note</dt><dd>'+esc(r.note)+'</dd>';
  h+='<dt>The script read</dt><dd>'+esc(CODE[r.mech_first])+' on the first day; '+esc(CODE[r.mech_last])+' at the last report.</dd></dl>';
  return h;
}
function select(id){
  svg.querySelectorAll('.row').forEach(g=>g.classList.toggle('sel',g.dataset.n===id));
  det.innerHTML=detail(id);
}
if(svg){
  let y=TOP;
  const rowsY=[];
  for(const [title,list] of groups){
    y+=(y===TOP?GH-6:GH+8);
    txt('text',{class:'gh',x:8,y:y},title+' ('+list.length+')',svg);
    y+=4;
    for(const r of list){ y+=RH; rowsY.push([r,y]); }
  }
  const AXIS=y+18;
  svg.setAttribute('viewBox','0 0 1020 '+(AXIS+44));
  for(let m=0;m<=10;m++){
    const s='2026-'+String(m+1).padStart(2,'0')+'-01', xx=x(s);
    el('line',{class:'grid',x1:xx,y1:TOP,x2:xx,y2:AXIS},svg);
    txt('text',{x:xx+3,y:AXIS+16},MON[m].slice(0,3),svg);
  }
  el('line',{class:'axis',x1:X0,y1:AXIS,x2:X1,y2:AXIS},svg);
  const xe=x(END);
  el('line',{class:'end',x1:xe,y1:TOP,x2:xe,y2:AXIS},svg);
  txt('text',{x:xe-4,y:AXIS+30,'text-anchor':'end'},'the log read to 25 November',svg);
  for(const [r,yy] of rowsY){
    const id=String(r.n);
    const g=el('g',{class:'row','data-n':id,tabindex:'0',role:'button',
      'aria-label':'EN '+id+', '+r.rep_org+': '+CODE[r.plant_first]+' on the first day, '+CODE[r.plant_last]+' at the last report'},svg);
    el('rect',{class:'hit',x:2,y:yy-RH/2-1,width:1014,height:RH,rx:3},g);
    g.addEventListener('click',()=>select(id));
    g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();select(id);}});
    txt('text',{class:'id',x:8,y:yy+4},'EN '+id,g);
    const org=r.rep_org.length>34?r.rep_org.slice(0,33)+'…':r.rep_org;
    txt('text',{class:'lab',x:74,y:yy+4},org,g);
    const a=iso(r.first_day), cls=r.plant_first==='named'?'known':r.plant_first;
    const turn=r.plant_first!=='named'&&r.plant_last==='named'?r.plant_posted:null;
    el('line',{class:cls,x1:x(a),y1:yy,x2:x(turn||END),y2:yy},g);
    if(turn){
      el('line',{class:'known',x1:x(turn),y1:yy,x2:x(END),y2:yy},g);
    }
    el('circle',{class:'first'+(r.plant_first==='unknown'?' u':r.plant_first==='none'?' n':''),cx:x(a),cy:yy,r:3.6},g);
    const fp=R.closed_posted&&r.open_evaluation&&r.after_close==='yes'?R.closed_posted[id]:null;
    if(fp){
      el('circle',{class:'final',cx:x(fp),cy:yy,r:4.6},g);
      txt('text',{class:'lab halo',x:x(fp)-8,y:yy+4,'text-anchor':'end'},'“final”, '+fmt(fp),g);
    }
    if(turn){
      el('circle',{class:'placed',cx:x(turn),cy:yy,r:5},g);
      txt('text',{class:'placed halo',x:x(turn)+9,y:yy+4},fmt(turn),g);
    }
  }
}
// ---- the rulings
const tb=document.querySelector('#rulings5 tbody');
if(tb){
  tb.innerHTML=R.disagreements.map(d=>'<tr><td>EN '+esc(d.n)+'<br><span class="note">'+(d.var==='plant_first'?'first day':'last report')+'</span></td><td>'+esc(d.conductor)+'</td><td>'+esc(d.mechanical)+'</td><td>'+esc(d.ruling)+'</td></tr>').join('');
}
})();
