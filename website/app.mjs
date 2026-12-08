export const METHODS=['clear-before','clear-after','version-ack'];
export function simulate(c,method){
 const guest=Array(c.pages).fill(0),snapshot=Array(c.pages).fill(-1),dirty=Array(c.pages).fill(true),steps=[{event:'Initial',guest:[...guest],snapshot:[...snapshot],dirty:[...dirty]}];
 for(const event of c.events){const [ptext,op]=event.split(':'),p=Number(ptext);
  if(op.startsWith('W')){guest[p]++;dirty[p]=true;}
  if(op==='B'&&method==='clear-before')dirty[p]=false;
  if(op==='R')snapshot[p]=guest[p];
  if(op==='E'&&(method==='clear-after'||(method==='version-ack'&&snapshot[p]===guest[p])))dirty[p]=false;
  steps.push({event,guest:[...guest],snapshot:[...snapshot],dirty:[...dirty]});
 }
 const drain=dirty.filter(Boolean).length,redundant=dirty.filter((d,p)=>d&&guest[p]===snapshot[p]).length;
 for(let p=0;p<c.pages;p++)if(dirty[p]){snapshot[p]=guest[p];dirty[p]=false;}
 steps.push({event:'Paused drain',guest:[...guest],snapshot:[...snapshot],dirty:[...dirty]});
 return {steps,metrics:[snapshot.filter((s,p)=>s!==guest[p]).length,drain,redundant,c.pages+drain,[...snapshot]]};
}
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id);let cases=[],results=[],summary,seal,current,method='version-ack',step=0,limit=40,timer=null;
 const names={'clear-before':'Clear before','clear-after':'Clear after · faulty control','version-ack':'Version acknowledgment'};
 function stop(){if(timer){clearInterval(timer);timer=null;}$('play').textContent='Play sequence';}
 function selectCase(id){current=cases[id-1];step=0;$('case-id').value=id;stop();draw();}
 function draw(){
  const simulation=simulate(current,method),max=simulation.steps.length-1;step=Math.min(step,max);const state=simulation.steps[step];
  $('case-title').textContent=`Case ${current.id.toLocaleString()} · ${current.pages} ${current.pages===1?'page':'pages'}`;
  $('step').max=max;$('step').value=step;$('step-label').textContent=`Step ${step} of ${max} · ${state.event}`;
  $('events').replaceChildren(...simulation.steps.map((s,i)=>{const b=document.createElement('button');b.textContent=i===0?'Start':i===max?'Drain':s.event;b.className=i===step?'active':'';b.setAttribute('aria-label',`Go to step ${i}: ${s.event}`);b.setAttribute('aria-pressed',String(i===step));b.onclick=()=>{stop();step=i;draw();};return b;}));
  $('state-body').innerHTML=state.guest.map((g,p)=>`<tr><th scope="row">Page ${p}</th><td>${g}</td><td>${state.snapshot[p]===-1?'Uncopied':state.snapshot[p]}</td><td>${state.dirty[p]?'Dirty':'Clean'}</td><td>${g===state.snapshot[p]?'Matches now':'Different'}</td></tr>`).join('');
  $('barrier').textContent=step===max?(simulation.metrics[0]?'Published snapshot is stale after the drain.':'Published snapshot matches the paused guest.'):'Background copy in progress. This content is not yet a valid monitor snapshot.';
  $('barrier').className=step===max&&simulation.metrics[0]?'notice fault':'notice';
  $('compare-body').innerHTML=METHODS.map((m,i)=>{const r=results[current.id-1][i];return `<tr${m===method?' class="selected"':''}><th scope="row">${names[m]}</th><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`;}).join('');
  const a=results[current.id-1][0],b=results[current.id-1][2],bad=results[current.id-1][1];
  $('case-outcome').textContent=`Final comparison: version acknowledgment uses ${b[3]} page ${b[3]===1?'copy':'copies'}; clear-before uses ${a[3]}. The faulty control leaves ${bad[0]} mismatched ${bad[0]===1?'page':'pages'}.`;
  $('previous').disabled=step===0;$('next').disabled=step===max;
 }
 function filtered(){const q=$('search').value.trim().toLowerCase(),n=$('pages').value,f=$('outcome').value;return cases.filter(c=>{const r=results[c.id-1];return (!n||c.pages===Number(n))&&(!q||String(c.id)===q||c.events.join(' ').toLowerCase().includes(q))&&(f==='all'||(f==='lost'&&r[1][0]>0)||(f==='saved'&&r[2][3]<r[0][3])||(f==='tie'&&r[2][3]===r[0][3]));});}
 function filter(){const rows=filtered();$('match-count').textContent=`${rows.length.toLocaleString()} matching interleavings`;const body=$('cohort-body');body.replaceChildren();for(const c of rows.slice(0,limit)){const r=results[c.id-1],tr=document.createElement('tr');const td=document.createElement('td'),b=document.createElement('button');b.textContent=`Open ${c.id}`;b.onclick=()=>{selectCase(c.id);view('timeline');};td.append(b);tr.append(td);for(const value of [c.pages,c.writes.join(' / '),r[1][0],r[0][3],r[2][3]]){const cell=document.createElement('td');cell.textContent=value;tr.append(cell);}body.append(tr);}$('empty').hidden=rows.length!==0;$('more').hidden=rows.length<=limit;$('csv').disabled=rows.length===0;}
 function view(name){stop();for(const s of document.querySelectorAll('[data-view]'))s.hidden=s.dataset.view!==name;for(const b of document.querySelectorAll('[data-nav]'))b.setAttribute('aria-pressed',String(b.dataset.nav===name));}
 function download(name,text,type){const u=URL.createObjectURL(new Blob([text],{type})),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),1000);$('export-status').textContent=`Downloaded ${name}`;}
 async function load(){try{$('inspect').disabled=true;$('load-error').hidden=true;$('loading').hidden=false;$('workspace').hidden=true;
  const files=await Promise.all(['cohort','results','summary','seal'].map(async n=>{const r=await fetch(`data/${n}.json`);if(!r.ok)throw Error(`${n} returned ${r.status}`);return r.text();}));
  seal=JSON.parse(files[3]);summary=JSON.parse(files[2]);
  for(const [i,expected] of [[0,seal.cohort_sha256],[1,summary.results_sha256]]){const bytes=new TextEncoder().encode(files[i]);const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(b=>b.toString(16).padStart(2,'0')).join('');if(hash!==expected)throw Error('Saved data integrity check failed');}
  cases=JSON.parse(files[0]);results=JSON.parse(files[1]);if(cases.length!==summary.cases||results.length!==cases.length)throw Error('Saved cohort length mismatch');
  $('loading').hidden=true;$('workspace').hidden=false;$('inspect').disabled=false;selectCase(898);filter();
 }catch(e){$('loading').hidden=true;$('load-error').hidden=false;$('load-message').textContent=`Could not load verified study data. ${e.message}`;}}
 $('retry').onclick=load; $('inspect').onclick=()=>{view('timeline');selectCase(898);$('case-title').scrollIntoView({block:'start'});};
 for(const b of document.querySelectorAll('[data-nav]'))b.onclick=()=>view(b.dataset.nav);
 $('load-case').onclick=()=>{const value=$('case-id').value.trim(),id=Number(value);$('case-error').textContent=/^\d+$/.test(value)&&id>=1&&id<=cases.length?'':`Enter a whole case number from 1 to ${cases.length.toLocaleString()}.`;$('case-id').setAttribute('aria-invalid',String(Boolean($('case-error').textContent)));if(!$('case-error').textContent)selectCase(id);};
 for(const b of document.querySelectorAll('[data-case]'))b.onclick=()=>{selectCase(Number(b.dataset.case));$('case-error').textContent='';$('case-id').setAttribute('aria-invalid','false');};
 $('method').onchange=()=>{stop();method=$('method').value;draw();};$('step').oninput=()=>{stop();step=Number($('step').value);draw();};
 $('previous').onclick=()=>{stop();step--;draw();};$('next').onclick=()=>{stop();step++;draw();};
 $('play').onclick=()=>{if(timer){stop();return;}if(step>=current.events.length+1)step=0;$('play').textContent='Pause sequence';timer=setInterval(()=>{step++;draw();if(step>=current.events.length+1)stop();},900);};
 for(const id of ['search','pages','outcome'])$(id).oninput=()=>{limit=40;filter();};$('more').onclick=()=>{limit+=40;filter();};$('reset-filters').onclick=()=>{$('search').value='';$('pages').value='';$('outcome').value='all';limit=40;filter();};
 $('export').onclick=()=>{const record={schema:1,case:current,method,selected_step:step,receipt:simulate(current,method),saved_results:results[current.id-1],source:'https://www.pdl.cmu.edu/PDL-FTP/associated/pklemperer_ece_2014.pdf',source_sha256:'a215a85de5dd624630565e99744d2d26efa22cee54e577422c0be5b59a3bf590',cohort_sha256:seal.cohort_sha256,results_sha256:summary.results_sha256,hash_scope:'Source hash covers original PDF bytes; cohort/results hashes cover saved JSON files. These are not hashes of this export.',scope:'Authored atomic-page state model; no VM, malware, hardware timing or real concurrency validation.'};download(`dirty-order-case-${current.id}-${method}-step-${step}.json`,JSON.stringify(record,null,2)+'\n','application/json');};
 $('csv').onclick=()=>{const rows=filtered(),header='case_id,pages,writes_page_0,writes_page_1,clear_after_mismatches,clear_before_copies,version_ack_copies\n';download('dirty-order-filtered.csv',header+rows.map(c=>[c.id,c.pages,c.writes[0],c.writes[1]??'',results[c.id-1][1][0],results[c.id-1][0][3],results[c.id-1][2][3]].join(',')).join('\n')+'\n','text/csv');};
 load();
}
