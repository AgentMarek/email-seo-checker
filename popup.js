const o=document.getElementById('o');
const row=(ok,t)=>`<div>${ok?'✅':'❌'} ${t}</div>`;
async function txt(n){const r=await fetch('https://dns.google/resolve?type=TXT&name='+encodeURIComponent(n));const j=await r.json();return (j.Answer||[]).map(a=>a.data.replace(/"\s*"/g,'').replace(/^"|"$/g,''));}
async function mx(n){const r=await fetch('https://dns.google/resolve?type=MX&name='+encodeURIComponent(n));const j=await r.json();return (j.Answer||[]).length;}
(async()=>{
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 const u=new URL(tab.url);if(!/^https?:$/.test(u.protocol)){o.textContent='Open a website first.';return;}
 const host=u.hostname.replace(/^www\./,'');let h=`<b>${host}</b><br>`;
 try{
  const s=(await txt(host)).filter(x=>/^v=spf1/i.test(x));
  h+=row(s.length==1,s.length==1?'SPF present':s.length?'Multiple SPF records (invalid)':'No SPF record');
  if(s[0]) h+=row(/[-~]all/.test(s[0]),'SPF ends with -all/~all');
  const d=(await txt('_dmarc.'+host)).filter(x=>/^v=DMARC1/i.test(x));
  h+=row(d.length>0,d.length?'DMARC present':'No DMARC record');
  if(d[0]){const p=(d[0].match(/p=(\w+)/i)||[])[1]||'?';h+=row(p!='none','DMARC policy p='+p);}
  h+=row(await mx(host)>0,'MX records');
 }catch(e){h+='DNS lookup failed';}
 try{
  const [r]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:()=>({t:document.title.length,d:(document.querySelector('meta[name=description]')||{}).content||'',h1:document.querySelectorAll('h1').length,c:!!document.querySelector('link[rel=canonical]'),v:!!document.querySelector('meta[name=viewport]'),noimg:[...document.images].filter(i=>!i.alt).length})});
  const p=r.result;h+='<hr>'+row(p.t>=15&&p.t<=65,'Title length '+p.t)+row(p.d.length>=70&&p.d.length<=165,'Meta description length '+p.d.length)+row(p.h1==1,'H1 count '+p.h1)+row(p.c,'Canonical link')+row(p.v,'Viewport meta')+row(p.noimg==0,p.noimg+' images without alt');
 }catch(e){h+='<hr>Page checks unavailable here.';}
 h+='<p><a target=_blank href="https://agentmarek.com/tools-email-domain-checker.html?d='+host+'">Full checker + fix steps</a></p>';
 o.innerHTML=h;})();
