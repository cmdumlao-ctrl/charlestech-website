(()=>{'use strict';
const el=id=>document.getElementById(id);
const fmt=n=>n===null?'Unavailable':Number(n).toLocaleString();
const cell=(textValue,tag='td')=>{const c=document.createElement(tag);c.textContent=String(textValue);return c};
let running=false,exportRows=[];
const addRow=(parent,items)=>{const tr=document.createElement('tr');for(const value of items)tr.append(cell(value));parent.append(tr)};
const escapeCSV=v=>'"'+String(v??'').replace(/"/g,'""')+'"';
async function refresh(){
if(running)return;running=true;exportRows=[];
el('analytics-refresh').disabled=true;el('analytics-csv').disabled=true;
el('analytics-status').textContent='Checking official GitHub releases…';
for(const id of ['an-apps','an-files','an-windows','an-android'])el(id).textContent='—';
for(const id of ['analytics-rows','analytics-assets'])el(id).replaceChildren();
try{
const apps=await CTReleaseData.catalogue(),index=await CTReleaseData.releases(apps),totals=CTReleaseData.totals(index);
el('an-apps').textContent=fmt(totals.applications);el('an-files').textContent=fmt(totals.files);
el('an-windows').textContent=fmt(totals.known?totals.windows:null);el('an-android').textContent=fmt(totals.known?totals.android:null);
const pc=el('platform-comparison');pc.textContent=totals.known&&totals.downloads>0?'Windows: '+(100*totals.windows/totals.downloads).toFixed(1)+'% · Android: '+(100*totals.android/totals.downloads).toFixed(1)+'% of recorded installer downloads.':totals.known?'No recorded downloads yet.':'Unavailable: at least one installer counter is missing.';
el('link-metadata').textContent=totals.files+' published, uploaded installer assets listed in GitHub metadata. Binary availability is not independently tested.';
let byApp=[],byAsset=[];
for(const app of apps){
let windows=0,android=0,missingWin=false,missingAndroid=false,hasWin=false,hasAndroid=false;
for(const release of index.get(app.id)||[])for(const asset of release.assets){
const kind=CTReleaseData.kind(asset);if(kind!=='Windows'&&kind!=='Android')continue;
const n=CTReleaseData.count(asset);
if(kind==='Windows'){hasWin=true;if(n===null)missingWin=true;else windows+=n}
else {hasAndroid=true;if(n===null)missingAndroid=true;else android+=n}
byAsset.push({app:app.name,name:asset.name,tag:release.tag_name,downloads:n});
}
if(!hasWin&&!hasAndroid)continue;
const win=!hasWin?0:missingWin?null:windows,and=!hasAndroid?0:missingAndroid?null:android;
byApp.push({app:app.name,id:app.id,windows:win,android:and,total:win===null||and===null?null:win+and});
}
byApp.sort((a,b)=>(b.total??-1)-(a.total??-1)||a.app.localeCompare(b.app));
byAsset.sort((a,b)=>(b.downloads??-1)-(a.downloads??-1)||a.app.localeCompare(b.app)||a.name.localeCompare(b.name));
const appFrag=document.createDocumentFragment();
for(const row of byApp){const tr=document.createElement('tr'),td=document.createElement('td'),link=document.createElement('a');link.href=row.id==='usb-port-share-tool'?'https://github.com/cmdumlao-ctrl/CharlesTech-USB-Port-Share-Tool/releases':'apps/'+row.id+'.html';link.textContent=row.app;td.append(link);tr.append(td);for(const key of ['windows','android','total'])tr.append(cell(fmt(row[key])));appFrag.append(tr)}
if(!byApp.length)addRow(appFrag,['No published installer assets were found.','','','']);
el('analytics-rows').replaceChildren(appFrag);
const assetFrag=document.createDocumentFragment();
for(const row of byAsset)addRow(assetFrag,[row.app,row.name,row.tag,fmt(row.downloads)]);
if(!byAsset.length)addRow(assetFrag,['No release assets found.','','','']);
el('analytics-assets').replaceChildren(assetFrag);
exportRows=byAsset;
el('analytics-csv').disabled=!exportRows.length;
el('analytics-status').textContent='Public counts refreshed '+new Date().toLocaleString()+'.';
}catch(e){
for(const id of ['analytics-rows','analytics-assets']){const fragment=document.createDocumentFragment();addRow(fragment,['GitHub release data unavailable.','','','']);el(id).replaceChildren(fragment)}
el('platform-comparison').textContent='Unavailable';el('link-metadata').textContent='Unavailable';
el('analytics-status').textContent='Analytics unavailable. Confirm network access to api.github.com and select Refresh.';
}finally{running=false;el('analytics-refresh').disabled=false}
}
function exportCSV(){
if(!exportRows.length)return;
const rows=[['Application','Asset filename','Release tag','GitHub recorded downloads'],...exportRows.map(x=>[x.app,x.name,x.tag,x.downloads===null?'Unavailable':x.downloads])];
const csv=rows.map(row=>row.map(escapeCSV).join(',')).join('\r\n')+'\r\n';
const blob=new Blob([csv],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');
a.href=url;a.download='charlestech-public-download-counts.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
el('analytics-refresh').addEventListener('click',refresh);
el('analytics-csv').addEventListener('click',exportCSV);
refresh();
})();