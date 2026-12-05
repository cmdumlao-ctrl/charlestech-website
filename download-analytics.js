(()=>{'use strict';
const el=id=>document.getElementById(id),fmt=n=>n===null?'Unavailable':n.toLocaleString();
let running=false;
async function run(){if(running)return;running=true;el('analytics-refresh').disabled=true;el('analytics-status').textContent='Checking official GitHub releases…';
for(const id of ['an-apps','an-files','an-windows','an-android'])el(id).textContent='—';
el('analytics-rows').replaceChildren();
try{
const apps=await CTReleaseData.catalogue(),index=await CTReleaseData.releases(apps),totals=CTReleaseData.totals(index);
el('an-apps').textContent=totals.applications.toLocaleString();el('an-files').textContent=totals.files.toLocaleString();
el('an-windows').textContent=fmt(totals.windows);el('an-android').textContent=fmt(totals.android);
const rows=[];
for(const app of apps){
const releases=index.get(app.id)||[];let windows=0,android=0,unknownWindows=false,unknownAndroid=false,files=0;
for(const release of releases)for(const asset of release.assets){
const kind=CTReleaseData.kind(asset);if(kind!=='Windows'&&kind!=='Android')continue;files++;
const count=CTReleaseData.count(asset);if(kind==='Windows'){if(count===null)unknownWindows=true;else windows+=count}else{if(count===null)unknownAndroid=true;else android+=count}
}
if(!files)continue;
const w=unknownWindows?null:windows,a=unknownAndroid?null:android;
rows.push({name:app.name,windows:w,android:a,total:w===null||a===null?null:w+a,detail:'apps/'+app.id+'.html'});
}
rows.sort((a,b)=>(b.total??-1)-(a.total??-1)||a.name.localeCompare(b.name));
const fragment=document.createDocumentFragment();
for(const row of rows){const tr=document.createElement('tr'),td=document.createElement('td'),a=document.createElement('a');a.textContent=row.name;a.href=row.detail;td.append(a);tr.append(td);for(const key of ['windows','android','total']){const c=document.createElement('td');c.textContent=fmt(row[key]);tr.append(c)}fragment.append(tr)}
if(!rows.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=4;td.textContent='No published installer assets were found.';tr.append(td);fragment.append(tr)}
el('analytics-rows').replaceChildren(fragment);
el('analytics-status').textContent='Published release metadata checked '+new Date().toLocaleString()+'.';
}catch(error){el('analytics-status').textContent='Download analytics unavailable; GitHub release data could not be retrieved. Try Refresh.';const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=4;td.textContent='Counts unavailable.';tr.append(td);el('analytics-rows').replaceChildren(tr)}
finally{running=false;el('analytics-refresh').disabled=false}
}
el('analytics-refresh').addEventListener('click',run);run();
})();