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
    for(const k of columns) tr.append(node('td',event[k],['result','severity'].includes(k)?event[k]:''));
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
  table('events',r.events.slice(-100).reverse(),['line','time','system','user','ip','result']);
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
    render(r);$('status').textContent=label;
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
    if(window.showOpenFilePicker){
      [handle]=await window.showOpenFilePicker();
    }
  }catch(e){if(e.name!=='AbortError')$('status').textContent=e.message;return;}
  const token=++seq;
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
$('incident').click();

