const $ = id => document.getElementById(id);
const node = (tag, value, cls='') => {
  const n=document.createElement(tag);
  n.textContent=value;
  n.className=cls;
  return n;
};
let data, seq=0;
function table(id, rows, columns) {
  const t=node('table',''), head=t.insertRow();
  columns.forEach(k=>head.append(node('th',k.toUpperCase())));
  for(const event of rows){
    const tr=t.insertRow();
    for(const k of columns) tr.append(node('td',k==='time'?displayTime(event):event[k],['result','severity'].includes(k)?event[k]:''));
  }
  $(id).replaceChildren(rows.length?t:node('p','No matching records.'));
}
function render(r){
  data=r;
  $('summary').replaceChildren();
  for(const [label,count] of Object.entries({Events:r.events.length,Successful:r.events.length-r.failed,Failed:r.failed,Skipped:r.skipped,Alerts:r.alerts.length})){
    const card=node('div',label,'stat');card.append(node('b',count));$('summary').append(card);
  }
  $('bars').replaceChildren();
  for(const [ip,n] of r.sources.slice(0,5)){
    const bar=node('div','','bar'), p=node('progress','');
    p.max=r.failed;p.value=n;
    bar.append(node('span',ip),p,node('b',n));$('bars').append(bar);
  }
  if(!r.failed)$('bars').textContent='No failed logins.';
  table('alerts',r.alerts,['severity','time','system','ip','reason','technique','line']);
  chart(r.events);page=0;filterRows();
}
async function api(path,body){
  const res=await fetch(path,body?{method:'POST',body,headers:{'Content-Type':'application/octet-stream'}}:{});
  const r=await res.json();
  if(!res.ok)throw Error(r.error||'Request failed');
  return r;
}
async function load(path,label,body){
  stopLive();
  const token=++seq;
  try{
    const r=await api(path,body);
    if(token!==seq)return;
    r.name=r.name||label;
    if(!path.startsWith('/case/'))$('history').value='';
    $('query').value=$('result').value='';
    document.querySelectorAll('#samples button').forEach(b=>b.classList.toggle('active',path==='/'+b.id));
    render(r);$('status').textContent=r.name+(r.events.length?'':' · No supported events found');
  }catch(e){if(token===seq)$('status').textContent='Previous view retained. '+e.message;}
}
for(const id of ['login','practice'])$(id).onclick=()=>load('/'+id,'Sample / '+id+'.log');
$('upload').onclick=()=>$('file').click();
$('file').onchange=e=>{
  const f=e.target.files[0];if(f)load('/import',f.name,f);e.target.value='';
};
$('incident').onclick=()=>load('/incident','Sample / incident.txt');
async function refresh(){
  const rows=await api('/history');
  $('history').replaceChildren(new Option('Saved cases · last 50',''));
  for(const [id,date,name,count] of rows)$('history').add(new Option('#'+id+' · '+name+' · '+count+' events · '+date+' UTC',id));
}
$('history').onchange=e=>{if(e.target.value)load('/case/'+e.target.value,'Saved case #'+e.target.value);};
$('save').onclick=async()=>{
  if(!data)return;
  try{
    const r=await api('/save',JSON.stringify(data));
    await refresh();$('status').textContent='Saved locally as case #'+r.id;
  }catch(e){$('status').textContent=e.message;}
};
refresh().catch(()=>$('status').textContent='Local history unavailable');
for(const os of ['windows','linux'])$(os).onclick=()=>load('/'+os,'Sample / '+os);
let timer, watching=false;
function stopLive(){
  clearTimeout(timer);watching=false;$('live').textContent='Watch file';
}
$('live').onclick=async()=>{
  if(watching){++seq;stopLive();$('status').textContent='Paused · '+(data?.name||'');return;}
  let handle;
  try{
    if(!location.hash.includes('watch') && window.showOpenFilePicker){
      [handle]=await window.showOpenFilePicker();
    }
  }catch(e){if(e.name!=='AbortError')$('status').textContent=e.message;return;}
  document.querySelectorAll('#samples button').forEach(b=>b.classList.remove('active'));
  const token=++seq;
  $('query').value=$('result').value=$('history').value='';
  watching=true;$('live').textContent='Pause';
  let digest='';
  async function tick(){
    if(token!==seq)return;
    try{
      let r;
      if(handle){
        const file=await handle.getFile();
        if(file.size>4194304)throw Error('Maximum watched file size is 4 MiB.');
        const version=file.lastModified+'-'+file.size;
        if(version!==digest){
          r=file.size?await api('/import',file):{events:[],failed:0,skipped:0,sources:[],alerts:[]};
          r.name=file.name;digest=version;
        }
      }else{
        r=await api('/live/'+digest);
        if(r.unchanged)r=null;else digest=r.digest;
      }
      if(token!==seq)return;
      if(r)render(r);
      $('status').textContent='LIVE · '+data.name+' · checked '+new Date().toLocaleTimeString();
      timer=setTimeout(tick,2000);
    }catch(e){
      if(token===seq){stopLive();$('status').textContent='Watch stopped. '+e.message+' Check file access or start server.py --watch PATH.';}
    }
  }
  tick();
};



function displayTime(e){
  const stamp=e.time.replace('T',' ');
  if(e.system==='Demo')return stamp.slice(11);
  return stamp.startsWith('2000-')&&e.system==='Linux'?stamp.slice(5):stamp;
}
function chart(events){
  const c=$('timeline'),ctx=c.getContext('2d');
  ctx.clearRect(0,0,c.width,c.height);
  if(!events.length){$('range').textContent='No events';return;}
  const start=Date.parse(events[0].time+'Z'),end=Date.parse(events.at(-1).time+'Z');
  const bins=Array.from({length:20},()=>[0,0]);
  for(const e of events){
    const i=Math.min(19,Math.floor(20*(Date.parse(e.time+'Z')-start)/Math.max(1,end-start)));
    bins[i][e.result==='Success'?0:1]++;
  }
  const peak=Math.max(...bins.map(([a,b])=>a+b));
  bins.forEach(([a,b],i)=>{
    const h=170/peak;
    ctx.fillStyle='#72dfbe';ctx.fillRect(i*45+3,188-a*h,35,a*h);
    ctx.fillStyle='#ff9b83';ctx.fillRect(i*45+3,188-(a+b)*h,35,b*h);
  });
  $('range').textContent=displayTime(events[0])+' — '+displayTime(events.at(-1))+' · Green: success / Coral: failed · Peak '+peak;
}
let page=0,filtered=[];
function filterRows(){
  if(!data)return;
  const q=$('query').value.trim().toLowerCase(),status=$('result').value;
  filtered=data.events.filter(e=>(!status||e.result===status)&&
    (e.user.toLowerCase().includes(q)||e.ip.toLowerCase().includes(q))).reverse();
  const start=page*25;
  $('matches').textContent=(filtered.length?start+1:0)+'–'+Math.min(start+25,filtered.length)+' of '+filtered.length+' matching · CSV exports matches / PDF prints this page';
  $('prev').disabled=!page;$('next').disabled=start+25>=filtered.length;
  table('events',filtered.slice(start,start+25),['line','time','system','user','ip','result']);
}
for(const id of ['query','result'])$(id).oninput=()=>{page=0;filterRows();};
$('prev').onclick=()=>{page--;filterRows();};
$('next').onclick=()=>{page++;filterRows();};
function download(text,type,ext){
  const a=node('a','');
  a.href=URL.createObjectURL(new Blob([text],{type}));
  a.download='SentinelLog-'+Date.now()+'.'+ext;
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
}
function quote(x){
  let v=String(x);
  if(/^\s*[=+@-]|^[\t\r\n]/.test(v))v="'"+v;
  return '"'+v.replaceAll('"','""')+'"';
}
$('csv').onclick=()=>{
  const keys=['line','time','system','user','ip','result'];
  const rows=filtered.map(e=>keys.map(k=>quote(k==='time'?displayTime(e):e[k])).join(','));
  download('\ufeff'+[keys.join(','),...rows].join('\r\n'),'text/csv','csv');
};
$('json').onclick=()=>{if(data)download(JSON.stringify(data,null,2),'application/json','json');};
$('print').onclick=()=>window.print();
$(location.hash==='#watch'?'live':'incident').click();
