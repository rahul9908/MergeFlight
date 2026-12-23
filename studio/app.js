'use strict';
const $=id=>document.getElementById(id), qs=s=>document.querySelectorAll(s);
const template=document.querySelector('meta[name=studio]').content;
const icons={"grid":"<path d=\"M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z\"/>","history":"<path d=\"m.427 1.927 1.215 1.215a8.002 8.002 0 1 1-1.6 5.685.75.75 0 1 1 1.493-.154 6.5 6.5 0 1 0 1.18-4.458l1.358 1.358A.25.25 0 0 1 3.896 6H.25A.25.25 0 0 1 0 5.75V2.104a.25.25 0 0 1 .427-.177ZM7.75 4a.75.75 0 0 1 .75.75v2.992l2.028.812a.75.75 0 0 1-.557 1.392l-2.5-1A.751.751 0 0 1 7 8.25v-3.5A.75.75 0 0 1 7.75 4Z\"/>","flow":"<path d=\"M0 1.75C0 .784.784 0 1.75 0h3.5C6.216 0 7 .784 7 1.75v3.5A1.75 1.75 0 0 1 5.25 7H4v4a1 1 0 0 0 1 1h4v-1.25C9 9.784 9.784 9 10.75 9h3.5c.966 0 1.75.784 1.75 1.75v3.5A1.75 1.75 0 0 1 14.25 16h-3.5A1.75 1.75 0 0 1 9 14.25v-.75H5A2.5 2.5 0 0 1 2.5 11V7h-.75A1.75 1.75 0 0 1 0 5.25Zm1.75-.25a.25.25 0 0 0-.25.25v3.5c0 .138.112.25.25.25h3.5a.25.25 0 0 0 .25-.25v-3.5a.25.25 0 0 0-.25-.25Zm9 9a.25.25 0 0 0-.25.25v3.5c0 .138.112.25.25.25h3.5a.25.25 0 0 0 .25-.25v-3.5a.25.25 0 0 0-.25-.25Z\"/>","down":"<path d=\"M12.78 5.22a.749.749 0 0 1 0 1.06l-4.25 4.25a.749.749 0 0 1-1.06 0L3.22 6.28a.749.749 0 1 1 1.06-1.06L8 8.939l3.72-3.719a.749.749 0 0 1 1.06 0Z\"/>","next":"<path d=\"M6.22 3.22a.75.75 0 0 1 1.06 0l4.25 4.25a.75.75 0 0 1 0 1.06l-4.25 4.25a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042L9.94 8 6.22 4.28a.75.75 0 0 1 0-1.06Z\"/>","prev":"<path d=\"M9.78 12.78a.75.75 0 0 1-1.06 0L4.47 8.53a.75.75 0 0 1 0-1.06l4.25-4.25a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042L6.06 8l3.72 3.72a.75.75 0 0 1 0 1.06Z\"/>","plus":"<path d=\"M7.75 2a.75.75 0 0 1 .75.75V7h4.25a.75.75 0 0 1 0 1.5H8.5v4.25a.75.75 0 0 1-1.5 0V8.5H2.75a.75.75 0 0 1 0-1.5H7V2.75A.75.75 0 0 1 7.75 2Z\"/>","x":"<path d=\"M3.72 3.72a.75.75 0 0 1 1.06 0L8 6.94l3.22-3.22a.749.749 0 0 1 1.275.326.749.749 0 0 1-.215.734L9.06 8l3.22 3.22a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215L8 9.06l-3.22 3.22a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042L6.94 8 3.72 4.78a.75.75 0 0 1 0-1.06Z\"/>","split":"<path d=\"M2.75 0h2.5C6.216 0 7 .784 7 1.75v12.5A1.75 1.75 0 0 1 5.25 16h-2.5A1.75 1.75 0 0 1 1 14.25V1.75C1 .784 1.784 0 2.75 0Zm8 0h2.5C14.216 0 15 .784 15 1.75v12.5A1.75 1.75 0 0 1 13.25 16h-2.5A1.75 1.75 0 0 1 9 14.25V1.75C9 .784 9.784 0 10.75 0ZM2.5 1.75v12.5c0 .138.112.25.25.25h2.5a.25.25 0 0 0 .25-.25V1.75a.25.25 0 0 0-.25-.25h-2.5a.25.25 0 0 0-.25.25Zm8 0v12.5c0 .138.112.25.25.25h2.5a.25.25 0 0 0 .25-.25V1.75a.25.25 0 0 0-.25-.25h-2.5a.25.25 0 0 0-.25.25Z\"/>","expand":"<path d=\"M1.75 10a.75.75 0 0 1 .75.75v2.5c0 .138.112.25.25.25h2.5a.75.75 0 0 1 0 1.5h-2.5A1.75 1.75 0 0 1 1 13.25v-2.5a.75.75 0 0 1 .75-.75Zm12.5 0a.75.75 0 0 1 .75.75v2.5A1.75 1.75 0 0 1 13.25 15h-2.5a.75.75 0 0 1 0-1.5h2.5a.25.25 0 0 0 .25-.25v-2.5a.75.75 0 0 1 .75-.75ZM2.75 2.5a.25.25 0 0 0-.25.25v2.5a.75.75 0 0 1-1.5 0v-2.5C1 1.784 1.784 1 2.75 1h2.5a.75.75 0 0 1 0 1.5ZM10 1.75a.75.75 0 0 1 .75-.75h2.5c.966 0 1.75.784 1.75 1.75v2.5a.75.75 0 0 1-1.5 0v-2.5a.25.25 0 0 0-.25-.25h-2.5a.75.75 0 0 1-.75-.75Z\"/>","download":"<path d=\"M2.75 14A1.75 1.75 0 0 1 1 12.25v-2.5a.75.75 0 0 1 1.5 0v2.5c0 .138.112.25.25.25h10.5a.25.25 0 0 0 .25-.25v-2.5a.75.75 0 0 1 1.5 0v2.5A1.75 1.75 0 0 1 13.25 14Z\"/><path d=\"M7.25 7.689V2a.75.75 0 0 1 1.5 0v5.689l1.97-1.969a.749.749 0 1 1 1.06 1.06l-3.25 3.25a.749.749 0 0 1-1.06 0L4.22 6.78a.749.749 0 1 1 1.06-1.06l1.97 1.969Z\"/>","refresh":"<path d=\"M1.705 8.005a.75.75 0 0 1 .834.656 5.5 5.5 0 0 0 9.592 2.97l-1.204-1.204a.25.25 0 0 1 .177-.427h3.646a.25.25 0 0 1 .25.25v3.646a.25.25 0 0 1-.427.177l-1.38-1.38A7.002 7.002 0 0 1 1.05 8.84a.75.75 0 0 1 .656-.834ZM8 2.5a5.487 5.487 0 0 0-4.131 1.869l1.204 1.204A.25.25 0 0 1 4.896 6H1.25A.25.25 0 0 1 1 5.75V2.104a.25.25 0 0 1 .427-.177l1.38 1.38A7.002 7.002 0 0 1 14.95 7.16a.75.75 0 0 1-1.49.178A5.5 5.5 0 0 0 8 2.5Z\"/>","play":"<path d=\"M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm4.879-2.773 4.264 2.559a.25.25 0 0 1 0 .428l-4.264 2.559A.25.25 0 0 1 6 10.559V5.442a.25.25 0 0 1 .379-.215Z\"/>","pause":"<path d=\"M5 2h1a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1Zm5 0h1a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1Z\"/>","passed":"<path d=\"M13.78 4.22a.75.75 0 0 1 0 1.06l-7.25 7.25a.75.75 0 0 1-1.06 0L2.22 9.28a.751.751 0 0 1 .018-1.042.751.751 0 0 1 1.042-.018L6 10.94l6.72-6.72a.75.75 0 0 1 1.06 0Z\"/>","observed":"<path d=\"M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z\"/>","unverified":"<path d=\"M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.92 6.085h.001a.749.749 0 1 1-1.342-.67c.169-.339.436-.701.849-.977C6.845 4.16 7.369 4 8 4a2.756 2.756 0 0 1 1.637.525c.503.377.863.965.863 1.725 0 .448-.115.83-.329 1.15-.205.307-.47.513-.692.662-.109.072-.22.138-.313.195l-.006.004a6.24 6.24 0 0 0-.26.16.952.952 0 0 0-.276.245.75.75 0 0 1-1.248-.832c.184-.264.42-.489.692-.661.103-.067.207-.132.313-.195l.007-.004c.1-.061.182-.11.258-.161a.969.969 0 0 0 .277-.245C8.96 6.514 9 6.427 9 6.25a.612.612 0 0 0-.262-.525A1.27 1.27 0 0 0 8 5.5c-.369 0-.595.09-.74.187a1.01 1.01 0 0 0-.34.398ZM9 11a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z\"/>","failed":"<path d=\"M3.72 3.72a.75.75 0 0 1 1.06 0L8 6.94l3.22-3.22a.749.749 0 0 1 1.275.326.749.749 0 0 1-.215.734L9.06 8l3.22 3.22a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215L8 9.06l-3.22 3.22a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042L6.94 8 3.72 4.78a.75.75 0 0 1 0-1.06Z\"/>","branch":"<path d=\"M9.5 3.25a2.25 2.25 0 1 1 3 2.122V6A2.5 2.5 0 0 1 10 8.5H6a1 1 0 0 0-1 1v1.128a2.251 2.251 0 1 1-1.5 0V5.372a2.25 2.25 0 1 1 1.5 0v1.836A2.493 2.493 0 0 1 6 7h4a1 1 0 0 0 1-1v-.628A2.25 2.25 0 0 1 9.5 3.25Zm-6 0a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Zm8.25-.75a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5ZM4.25 12a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Z\"/>","arrow":"<path d=\"M7.78 12.53a.75.75 0 0 1-1.06 0L2.47 8.28a.75.75 0 0 1 0-1.06l4.25-4.25a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042L4.81 7h7.44a.75.75 0 0 1 0 1.5H4.81l2.97 2.97a.75.75 0 0 1 0 1.06Z\"/>","file":"<path d=\"M2 1.75C2 .784 2.784 0 3.75 0h6.586c.464 0 .909.184 1.237.513l2.914 2.914c.329.328.513.773.513 1.237v9.586A1.75 1.75 0 0 1 13.25 16h-9.5A1.75 1.75 0 0 1 2 14.25Zm1.75-.25a.25.25 0 0 0-.25.25v12.5c0 .138.112.25.25.25h9.5a.25.25 0 0 0 .25-.25V6h-2.75A1.75 1.75 0 0 1 9 4.25V1.5Zm6.75.062V4.25c0 .138.112.25.25.25h2.688l-.011-.013-2.914-2.914-.013-.011Z\"/>","github":"<path d=\"M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656\"/>","lock":"<path d=\"M4 4a4 4 0 0 1 8 0v2h.25c.966 0 1.75.784 1.75 1.75v5.5A1.75 1.75 0 0 1 12.25 15h-8.5A1.75 1.75 0 0 1 2 13.25v-5.5C2 6.784 2.784 6 3.75 6H4Zm8.25 3.5h-8.5a.25.25 0 0 0-.25.25v5.5c0 .138.112.25.25.25h8.5a.25.25 0 0 0 .25-.25v-5.5a.25.25 0 0 0-.25-.25ZM10.5 6V4a2.5 2.5 0 1 0-5 0v2Z\"/>","terminal":"<path d=\"M0 2.75C0 1.784.784 1 1.75 1h12.5c.966 0 1.75.784 1.75 1.75v10.5A1.75 1.75 0 0 1 14.25 15H1.75A1.75 1.75 0 0 1 0 13.25Zm1.75-.25a.25.25 0 0 0-.25.25v10.5c0 .138.112.25.25.25h12.5a.25.25 0 0 0 .25-.25V2.75a.25.25 0 0 0-.25-.25ZM7.25 8a.749.749 0 0 1-.22.53l-2.25 2.25a.749.749 0 0 1-1.275-.326.749.749 0 0 1 .215-.734L5.44 8 3.72 6.28a.749.749 0 0 1 .326-1.275.749.749 0 0 1 .734.215l2.25 2.25c.141.14.22.331.22.53Zm1.5 1.5h3a.75.75 0 0 1 0 1.5h-3a.75.75 0 0 1 0-1.5Z\"/>","shield":"<path d=\"m8.533.133 5.25 1.68A1.75 1.75 0 0 1 15 3.48V7c0 1.566-.32 3.182-1.303 4.682-.983 1.498-2.585 2.813-5.032 3.855a1.697 1.697 0 0 1-1.33 0c-2.447-1.042-4.049-2.357-5.032-3.855C1.32 10.182 1 8.566 1 7V3.48a1.75 1.75 0 0 1 1.217-1.667l5.25-1.68a1.748 1.748 0 0 1 1.066 0Zm-.61 1.429.001.001-5.25 1.68a.251.251 0 0 0-.174.237V7c0 1.36.275 2.666 1.057 3.859.784 1.194 2.121 2.342 4.366 3.298a.196.196 0 0 0 .154 0c2.245-.957 3.582-2.103 4.366-3.297C13.225 9.666 13.5 8.358 13.5 7V3.48a.25.25 0 0 0-.174-.238l-5.25-1.68a.25.25 0 0 0-.153 0ZM11.28 6.28l-3.5 3.5a.75.75 0 0 1-1.06 0l-1.5-1.5a.749.749 0 0 1 .326-1.275.749.749 0 0 1 .734.215l.97.97 2.97-2.97a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042Z\"/>","search":"<path d=\"M10.68 11.74a6 6 0 0 1-7.922-8.982 6 6 0 0 1 8.982 7.922l3.04 3.04a.749.749 0 0 1-.326 1.275.749.749 0 0 1-.734-.215ZM11.5 7a4.499 4.499 0 1 0-8.997 0A4.499 4.499 0 0 0 11.5 7Z\"/>","pull":"<path d=\"M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354ZM3.75 2.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm0 9.5a.75.75 0 1 0 0 1.5.75.75 0 0 0 0-1.5Zm8.25.75a.75.75 0 1 0 1.5 0 .75.75 0 0 0-1.5 0Z\"/>"};
const ico=k=>'<svg viewBox="0 0 16 16" aria-hidden="true" fill="currentColor">'+(icons[k]||icons.file)+'</svg>';
qs('[data-i]').forEach(n=>n.innerHTML=ico(n.dataset.i));
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const labels={passed:'Passed',observed:'Observed',unverified:'Unverified',failed:'Failed'};
let hostedMode=false;
const customs={};const profiles={inventory:'Snapshot inventory · any language',browser:'Static site · Chromium',pytest:'Python · pytest',unittest:'Python · unittest',source:'Python & JSON · syntax only',node:'Node.js · node --test',custom:'Custom runtime','custom-browser':'Web app · custom runtime'};
const modal=$('modal'),body=$('modalBody');
let run,view='head',tab='steps',idx=0,focus=0,playing=0,runtime,seq=0,jobId=null;
const dot=k=>'<span class="dot '+k+'">'+ico(k)+'</span>';
async function api(op,data={}){
 const r=await fetch('/api/'+op,{method:'POST',headers:{'Content-Type':'application/json','X-Studio':template},body:JSON.stringify(data)});
 const j=await r.json();if(r.status===401&&hostedMode){window.location.assign('/login');throw Error('Sign in again.')}if(!r.ok)throw Error(j.error||'Reload the review workspace.');return j;
}
function popup(title,html,wide=false){
 stop();seq++;$('modalTitle').textContent=title;body.innerHTML=html;modal.classList.toggle('wide',wide);
 if(!modal.open)modal.showModal();modal.scrollTop=0;
}
function fail(e){popup('Review unavailable','<div class="error">'+esc(e.message)+'</div><button id="retry">Open a pull request</button>');$('retry').onclick=importer}
modal.onclose=()=>{seq++};$('close').onclick=()=>modal.close();
function toggle(selector,key,val,cls='active'){qs(selector).forEach(el=>{const yes=el.dataset[key]===val;el.classList.toggle(cls,yes);el.setAttribute('aria-pressed',yes)})}
const clip=s=>String(s).slice(0,8);
const stamp=v=>new Date(v).toLocaleString('en-US',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
function details(k,v){return '<div class="spread datum"><span>'+esc(k)+'</span><b>'+esc(v)+'</b></div>'}
function selectNav(id){
 for(const key of ['deskTab','history']){
  $(key).classList.toggle('current',key===id);
  if(key===id)$(key).setAttribute('aria-current','page');else $(key).removeAttribute('aria-current');
 }
}
function checks(){
 const rows=run.checks.map((x,n)=>({x,n}));
 const short={changedtests:'Tests changed',summary:'Overview'};
 const renderRow=({x,n})=>'<button class="claim '+x.status+(focus===n?' selected':'')+'" data-check="'+n+'" title="'+esc(x.title+' · '+labels[x.status])+'" aria-label="'+esc(x.title+' · '+labels[x.status])+'">'+dot(x.status)+'<span>'+esc(short[x.key]||x.title)+'</span><i>'+ico('next')+'</i></button>';
 const pairedSummary=!run.result.head.steps&&rows.some(({x})=>x.key==='summary');
 const main=rows.filter(({x})=>!x.key.startsWith('claim')&&!(pairedSummary&&['base','head'].includes(x.key)));
 const claims=rows.filter(({x})=>x.key.startsWith('claim'));
 const expanded=$('checks').querySelector('.otherClaims')?.open||claims.some(({n})=>n===focus);
 $('checks').innerHTML=main.map(renderRow).join('')+(claims.length?'<details class="otherClaims" '+(expanded?'open':'')+'><summary>PR claims <span>'+claims.length+'</span></summary>'+claims.map(renderRow).join('')+'</details>':'');
 qs('[data-check]').forEach(b=>b.onclick=()=>selectCheck(+b.dataset.check));
 if(matchMedia('(max-width:820px)').matches){
  const strip=$('checks'), active=strip.querySelector('.selected');
  if(active)strip.scrollLeft+=active.getBoundingClientRect().left-strip.getBoundingClientRect().left-8;
 }
}
async function load(id){
 try{
  stop();run=await api('run',{id});$('empty').hidden=true;$('historyPage').hidden=true;$('live').hidden=true;$('workspace').hidden=false;$('new').disabled=false;$('history').disabled=false;selectNav('history');
  const m=run.meta,c=run.checks;view='both';tab=run.agents?'agents':'diff';idx=0;focus=0;
  $('title').textContent=m.title;$('pr').textContent='PR #'+m.number;$('repo').textContent=m.repo;
  $('repo').href=m.url.split('/pull/')[0];$('pr').href=m.url;$('record').textContent='Run';
  $('branch').innerHTML=ico('branch')+'<code>'+esc(m.baseRef)+'</code>'+ico('arrow')+'<code>'+esc(m.headRef)+'</code>';
  $('counts').innerHTML=esc(m.total)+(m.total===1?' file':' files')+' <b class="add">+'+m.add+'</b><b class="remove">−'+m.remove+'</b>';
  $('fraction').textContent=c.length+' checks';
  const browser=!!run.result.head.steps;
  $('checksTitle').textContent=browser?'Checks':'Review';
  $('legend').hidden=!browser;
  $('segments').hidden=true;
  $('segments').innerHTML=c.map(x=>'<b class="'+x.status+'"></b>').join('');
  $('legend').innerHTML=Object.keys(labels).map(k=>{const n=c.filter(x=>x.status===k).length;return n?'<span class="'+k+'">'+n+' '+labels[k].toLowerCase()+'</span>':''}).join('');
  $('elapsed').textContent=run.events.at(-1)[0]+'s';
  $('details').innerHTML=details('Base commit',clip(m.base))+details('PR commit',clip(m.head))+details('Profile',profiles[run.options.profile])+details('Run date',stamp(run.at))+details('Containers','Removed');
  $('executionStrip').hidden=!run.execution;
  if(run.execution)$('executionStrip').innerHTML=flowMarkup(run.execution);
  renderIsolation(run.result.security,run.result.audit);
  renderAgentStrip('agentStrip',run.agents);
  document.querySelector('[data-tab="agents"]').hidden=!run.agents;
  document.querySelector('.runMeta').open=matchMedia('(min-width:821px)').matches;
  $('isolation').open=matchMedia('(min-width:821px)').matches;
  checks();render();window.scrollTo(0,0);
 }catch(e){fail(e)}
}
const frames=()=>run.result[view==='base'?'base':'head'].steps||[];
const stepIdentity=step=>['Check visible text','Expected text was missing'].includes(step?.label)?'Visible text check':step?.label;
function selectCheck(n){
 stop();focus=n;const key=run.checks[n].key;
 if(!run.result.head.steps){view=['base','head'].includes(key)?key:'both';tab=key==='changedtests'?'diff':key.startsWith('claim')?'notes':'steps'}
 else{
  if(!run.result.base.steps.some(s=>s.key===key))view='head';
  const target=frames().map(s=>s.key).lastIndexOf(key);
  if(target>=0){idx=target;tab='steps'}else{tab='notes'}
 }
 checks();render();
 if(matchMedia('(max-width:820px)').matches)$('viewTitle').scrollIntoView({block:'start',behavior:'smooth'});
}
function changeView(next){
 stop();let frame=frames()[idx];view=next;
 idx=frame?Math.max(0,frames().findIndex(s=>stepIdentity(s)===stepIdentity(frame))):0;
 render();
}
function showAt(i){
 idx=i;const frame=frames()[idx];const n=run.checks.findIndex(c=>c.key===frame?.key);
 if(n>=0&&n!==focus){focus=n;checks()}
 render();
}
function stop(){clearInterval(playing);playing=0;$('play').innerHTML=ico('play');$('play').setAttribute('aria-label','Play evidence')}
function playback(){
 if(playing)return stop();
 if(idx===frames().length-1)showAt(0);
 $('play').innerHTML=ico('pause');$('play').setAttribute('aria-label','Pause replay');
 playing=setInterval(()=>{if(idx+1>=frames().length)return stop();showAt(idx+1)},1850);
}
function panel(side){
 const label=side==='base'?'Base':'PR',r=run.result[side],anchor=frames()[idx];
 if(!r.steps){
  const status=run.options.profile==='inventory'?'observed':!r.verified?'unverified':r.code?'failed':'passed';
  return '<div class="resultPanel"><div class="resultHeader"><span>'+label+'</span><span class="resultStatus '+status+'">'+dot(status)+labels[status]+'</span></div><div class="resultHeadline">'+esc(r.summary.replace(/^Ran (\d+ tests?)$/,'$1'))+'</div><details class="output" '+(r.logs?'open':'')+'><summary>Output</summary><pre>'+esc(r.logs||'No output')+'</pre></details></div>';
 }
 const s=view==='both'&&side==='base'?r.steps.find(x=>stepIdentity(x)===stepIdentity(anchor)):r.steps[idx];
 const picture=s?.image&&s.image.startsWith('data:image/jpeg;base64,')?'<img alt="'+esc(s.label)+'" src="'+esc(s.image)+'">':'<div class="box">'+esc(r.errors[0]||'This step only ran on the other revision.')+'</div>';
 return '<div class="window"><div class="browserBar"><b>'+label+'</b><span>'+esc(s?.path||'No capture')+'</span></div>'+picture+'</div>';
}
function render(){
 const browser=!!run.result.head.steps, set=frames(), current=run.checks[focus];
 $('viewTitle').textContent=browser?'Replay':'Results';
 $('switch').hidden=false;toggle('[data-view]','view',view);
 $('stage').className=(view==='both'?'both ':'')+(browser?'':'logs');
 $('stage').innerHTML=view==='both'?panel('base')+panel('head'):panel(view);
 $('transport').hidden=!set.length;$('expand').hidden=!browser;
 $('position').textContent=String(idx+1).padStart(2,'0')+' / '+String(set.length).padStart(2,'0');
 $('prev').disabled=idx===0;$('next').disabled=idx>=set.length-1;
 $('scrub').innerHTML=set.map((s,i)=>'<button data-frame="'+i+'" aria-label="'+esc(s.label)+'" class="track '+(i<=idx?'played ':'')+(i===idx?'now':'')+'"></button>').join('');
 qs('[data-frame]').forEach(b=>b.onclick=()=>{stop();showAt(+b.dataset.frame)});
 const matching=set[idx]&&set[idx].key===current.key;
 $('caption').hidden=!browser&&current.key==='summary'&&run.options.profile!=='inventory';
 $('caption').innerHTML=(browser&&!matching&&tab!=='notes'?'<div class="captureLabel"><b>'+esc(set[idx]?.label||'Capture unavailable')+'</b>'+esc(set[idx]?'':run.result.head.errors?.[0])+'</div>':
  dot(current.status)+'<div>'+esc(current.detail)+'</div>');
 document.querySelector('[data-tab="requests"]').hidden=!browser;drawTab();
}
function diffMarkup(patch){
 if(!patch)return '<p class="diffEmpty">Text diff unavailable. Open GitHub to view the file.</p>';
 let oldLine=0,newLine=0;
 return '<div class="diffCode">'+patch.split('\n').map(line=>{
  const header=/^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@/.exec(line);
  if(header){oldLine=Number(header[1]);newLine=Number(header[2]);return '<div class="diffHunk"><span>'+esc(line)+'</span></div>'}
  let type='context',oldNum='',newNum='';
  if(line.startsWith('+')){type='addition';newNum=newLine++}
  else if(line.startsWith('-')){type='deletion';oldNum=oldLine++}
  else if(line.startsWith(' ')){oldNum=oldLine++;newNum=newLine++}
  return '<div class="diffLine '+type+'"><span class="lineNo">'+oldNum+'</span><span class="lineNo">'+newNum+'</span><code>'+esc(line||' ')+'</code></div>';
 }).join('')+'</div>';
}
function drawTab(){
 toggle('[data-tab]','tab',tab,'selected');const c=$('content'),r=run.result,m=run.meta;
 if(tab==='diff'){
  const previous=new Map([...c.querySelectorAll('details[data-file]')].map(el=>[el.dataset.file,el.open]));
  c.innerHTML=(m.total>m.files.length?'<div class="warn">Showing the first '+m.files.length+' of '+m.total+' files.</div>':'')+
    m.files.map((f,i)=>'<details data-file="'+esc(f.path)+'" '+((previous.has(f.path)?previous.get(f.path):i===0)?'open':'')+'><summary><span class="pathName">'+esc(f.path)+'</span><span class="add">+'+f.added+'</span> <span class="remove">−'+f.removed+'</span></summary>'+diffMarkup(f.diff)+'</details>').join('');
 }else if(tab==='agents'){c.innerHTML=agentReportMarkup(run.agents)}
 else if(tab==='notes'){c.innerHTML='<pre>'+esc(m.body||'No description')+'</pre>'}
 else if(tab==='requests'){
  c.innerHTML=(view==='both'?['base','head']:[view]).map(k=>r[k].requests.filter(a=>!a.path.startsWith('/_')).map(a=>'<div class="logLine"><code>'+esc(k)+'</code><b>'+esc(a.method)+'</b><span class="grow">'+esc(a.path)+'</span><code>'+esc(a.status)+'</code></div>').join('')).join('')||'No app requests captured.';
 }else if(frames().length){
  c.innerHTML=frames().map((f,i)=>'<button class="event '+(i===idx?'selected':'')+'" data-at="'+i+'"><span>'+String(i+1).padStart(2,'0')+'</span>'+esc(f.label)+'</button>').join('');
  qs('[data-at]').forEach(b=>b.onclick=()=>{stop();showAt(+b.dataset.at)});
  const el=c.querySelector('.selected');if(el)c.scrollTop=Math.max(0,el.offsetTop-c.firstElementChild.offsetTop-58);
 }else c.innerHTML=run.events.map(x=>'<div class="logLine"><code>'+x[0]+'s</code>'+esc(x[1])+'</div>').join('');
}
function pick(i,t,sub,id){return '<button id="'+id+'" class="pick">'+ico(i)+'<span class="grow">'+esc(t)+'<small>'+esc(sub)+'</small></span>'+ico('next')+'</button>'}
let homePage=1,homeHost='github.com',homeItems=[],homeSequence=0;
function showHome(){
 if(jobId)return;
 stop();run=undefined;$('empty').hidden=false;$('workspace').hidden=true;$('historyPage').hidden=true;$('live').hidden=true;selectNav('deskTab');
 renderHome();
}
function drawHomeRows(){
 const q=$('homeFilter').value.trim().toLowerCase();
 const entries=homeItems.filter(repo=>repo.title.toLowerCase().includes(q));
 $('homeRows').innerHTML=entries.map((repo,i)=>'<tr class="repositoryRow"><td><button class="repoLink" data-repo="'+i+'"><i>'+ico('grid')+'</i><span>'+esc(repo.title)+'</span></button></td><td class="repoLanguage">'+esc(repo.detail||'—')+'</td><td class="repoPrivacy">'+(repo.private?ico('lock')+' Private':'Public')+'</td><td class="repoUpdated">'+(repo.updated?esc(new Date(repo.updated).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})):'—')+'</td><td class="rowOpen">'+ico('next')+'</td></tr>').join('')||'<tr><td colspan="5" class="homeEmpty">No repositories found'+(q?' on this page.':'.')+'</td></tr>';
 $('homeRows').querySelectorAll('[data-repo]').forEach(btn=>{const open=()=>prepare(entries[Number(btn.dataset.repo)].url);btn.closest('tr').onclick=open;btn.onclick=e=>{e.stopPropagation();open()}});
}
async function loadHomeRepos(page=1){
 homePage=page;
 const request=++homeSequence;
 $('homeRows').innerHTML='<tr><td colspan="5" class="homeEmpty">Loading repositories…</td></tr>';
 $('homePages').replaceChildren();
 try{
  const d=await api('repos',{page,host:homeHost});
  if(request!==homeSequence)return;
  homeItems=d.items||[];
  drawHomeRows();
  $('homePages').innerHTML='<button id="homePrev" '+(page<=1?'disabled':'')+'>Previous</button><span>Page '+page+'</span><button id="homeNext" '+(homeItems.length<30?'disabled':'')+'>Next</button>';
  $('homePrev').onclick=()=>loadHomeRepos(page-1);$('homeNext').onclick=()=>loadHomeRepos(page+1);
 }catch(e){
  if(request!==homeSequence)return;
  homeItems=[];$('homeRows').innerHTML='<tr><td colspan="5" class="homeEmpty"><p>'+esc(e.message)+'</p><button id="homeRetry">Retry</button></td></tr>';
  $('homeRetry').onclick=()=>renderHome(true);
 }
}
async function renderHome(refresh=false){
 $('homeFilter').oninput=drawHomeRows;
 try{
  const r=refresh||!runtime?await checkRuntime():runtime;
  if(!r)return;
  const hostOptions=r.hosts||['github.com'];
  if(!hostOptions.includes(homeHost))homeHost=hostOptions[0];
  $('homeHost').innerHTML=hostOptions.length>1?'<select id="homeHostSelect" aria-label="GitHub host">'+hostOptions.map(h=>'<option '+(h===homeHost?'selected':'')+'>'+esc(h)+'</option>').join('')+'</select>':'';
  if($('homeHostSelect'))$('homeHostSelect').onchange=()=>{homeHost=$('homeHostSelect').value;loadHomeRepos(1)};
  const imageCount=Object.values(r.images||{}).filter(Boolean).length;
  const imageTotal=Object.keys(r.images||{}).length;
  $('homeHealth').innerHTML='<span>'+ico(r.docker?'passed':'unverified')+' Docker '+(r.docker?'ready':'unavailable')+'</span><span>'+ico('terminal')+' '+imageCount+' of '+imageTotal+' profiles ready</span><button id="homeSettings" class="plain settingsLink">Connection details '+ico('next')+'</button>';
  $('homeSettings').onclick=$('runtime').onclick;
  loadHomeRepos(1);
 }catch(e){$('homeHealth').innerHTML='<p class="homeEmpty">'+esc(e.message)+'</p>'}
}
function importer(){
 popup('New review','<label for="link">GitHub repository or pull request</label><form class="row" id="importForm"><input required type="text" id="link" aria-label="GitHub PR or repository" placeholder="GitHub URL or owner/repository" autocomplete="off"><button class="primary">Continue</button></form>'+pick('github','Browse repositories',runtime?.login?'Connected account':'GitHub CLI connection','browse'));
 $('importForm').onsubmit=e=>{e.preventDefault();let l=$('link').value.trim();if(/^github\.com\//.test(l))l='https://'+l;prepare(l)};
 $('link').focus();$('browse').onclick=browse;
}
function browse(){
 const hosts=runtime?.hosts||['github.com'];
 if(hosts.length===1)return prepare(null,1,hosts[0]);
 popup('Choose GitHub host',hosts.map((h,i)=>pick('github',h,'Browse repositories','host'+i)).join(''));
 hosts.forEach((h,i)=>$('host'+i).onclick=()=>prepare(null,1,h));
}
async function prepare(link,page=1,host='github.com',returnTo=null){
 popup('Loading GitHub','<progress id="progress"></progress><p>Checking access and reading the latest commits…</p>');
 let key=seq;
 try{
 const d=await api(link?'prepare':'repos',{link,page,host});if(key!==seq)return;
 if(d.items){
  popup(link?'Pull requests · '+d.repo:'My repositories','<div class="row repoToolbar"><button id="return">Back</button><input id="filterRepos" aria-label="Filter results" placeholder="Filter results"></div><div id="repoList">'+(d.items.map((x,i)=>pick('branch',x.title,(x.private?'Private · ':'')+x.detail,'res'+i)).join('')||'<p>No matching entries.</p>')+'</div><div class="row end">'+(page>1?'<button id="previous">Previous</button>':'')+'<span class="tiny">Page '+page+'</span>'+(d.items.length===30?'<button id="more">Next page</button>':'')+'</div>');
  $('return').onclick=()=>{modal.close();showHome()};
  d.items.forEach((it,i)=>$('res'+i).onclick=()=>prepare(it.url,1,host,link?()=>prepare(link,page,host):null));
  $('filterRepos').oninput=()=>{
   const q=$('filterRepos').value.toLowerCase();
   let visible=0;
   d.items.forEach((it,i)=>{const match=it.title.toLowerCase().includes(q);$('res'+i).hidden=!match;if(match)visible++});
   const previous=$('noFilterResults');
   if(previous)previous.remove();
   if(d.items.length&&!visible){const message=document.createElement('p');message.id='noFilterResults';message.textContent='No matches on this page.';$('repoList').append(message)}
  };
  if($('more'))$('more').onclick=()=>prepare(link,page+1,host);
  if($('previous'))$('previous').onclick=()=>prepare(link,page-1,host);
  return;
 }
 plan(d,returnTo);
 }catch(e){if(key===seq)fail(e)}
}
function plan(d,returnTo){
 const m=d.meta,list=['inventory','source','pytest','unittest','node','browser',...Object.keys(customs),...(hostedMode?[]:['custom','custom-browser'])];
 let choice=m.recommendation?.profile||'inventory';
 if(!list.includes(choice))choice='inventory';
 if(run&&run.meta.url===m.url&&list.includes(run.options.profile))choice=run.options.profile;
 const display=d.claims.slice(0,4), models=d.agentModels||[];
 const agentUI=hostedMode?'':'<label for="agentModel">AI review agents</label><select id="agentModel"><option value="">Off</option>'+models.map(name=>'<option value="'+esc(name)+'">'+esc(name)+' · local</option>').join('')+'</select><p class="agentTip">'+(models.length?'Three review roles run locally through Ollama.':'Install a local Ollama model to enable agents.')+'</p>';
 popup('Configure review','<div class="overline">'+esc(m.repo)+' · #'+m.number+'</div><h2>'+esc(m.title)+'</h2><div class="planRefs"><div><small>BASE</small><code>'+esc(clip(m.base))+'</code></div><i>'+ico('arrow')+'</i><div><small>PR</small><code>'+esc(clip(m.head))+'</code></div></div><details class="planDetails"><summary>Review commits and changes</summary><div class="box"><code>Base &nbsp; '+esc(m.base)+'<br>PR &nbsp;&nbsp;&nbsp; '+esc(m.head)+'</code></div><ul>'+display.map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul><a href="'+esc(m.url)+'/files" target="_blank" rel="noopener noreferrer">View GitHub diff</a></details><label for="profile">Test profile</label><select id="profile">'+list.map(k=>'<option value="'+k+'">'+esc(profiles[k])+'</option>').join('')+'</select><div id="profileInfo"></div>'+agentUI+'<div class="warn">Two temporary, offline containers. Review the source before running code.</div><div class="row end"><button id="back">Back</button><button class="primary" id="approve">Approve &amp; run</button></div>');
 const explanations={inventory:'File inventory only.',pytest:'Requires project dependencies in the prepared image.',unittest:'Discovers Python unit tests.',node:'Runs the built-in Node test runner.',source:'Syntax check only.',browser:'Checks visible text on a static site.',custom:'Use a locally installed trusted image.','custom-browser':'Launch the app on port 3000 and capture Chromium evidence from a prepared image.'};
 $('profile').value=choice;
 if($('agentModel'))$('agentModel').value=run?.meta.url===m.url&&models.includes(run.options.agent_model)?run.options.agent_model:(models[0]||'');
 const setup=()=>{
  const k=$('profile').value;
  const custom=k==='custom'||k==='custom-browser',browser=k==='browser'||k==='custom-browser';
  $('profileInfo').innerHTML='<p>'+esc(explanations[k]||'Uses a locally configured runtime.')+'</p>'+
    (custom?'<label for="image">Local Docker image</label><input id="image" placeholder="Image name or digest"><label for="command">Command arguments (JSON array)</label><textarea id="command" rows="3" placeholder="[&quot;command&quot;,&quot;argument&quot;]"></textarea>':'')+
    (browser?'<label for="path">Page path</label><input id="path" value="/"><label for="selector">CSS selector (optional)</label><input id="selector"><label for="text">Expected text</label><input id="text">':'');
  if(custom&&m.recommendation?.args)$('command').value=JSON.stringify(m.recommendation.args);
  if(run?.options?.profile===k&&run.meta.url===m.url){if(custom){$('image').value=run.options.image;$('command').value=run.options.args?JSON.stringify(run.options.args):$('command').value}if(browser){$('path').value=run.options.path;$('selector').value=run.options.selector;$('text').value=run.options.text}}
  if(m.recommendation?.reason)$('profileInfo').insertAdjacentHTML('afterbegin','<p class="recommendation">Detected: '+esc(m.recommendation.reason)+'</p>');
  const audit=runtime?.audits?.[k];
  if(audit&&(audit.critical||audit.high))$('profileInfo').insertAdjacentHTML('beforeend','<div class="warn">Runtime scan: '+esc(audit.critical)+' critical, '+esc(audit.high)+' high findings. Use this profile only on an isolated worker.</div>');
 };
 setup();$('profile').onchange=setup;$('back').onclick=returnTo||(()=>{modal.close();showHome()});
 $('approve').onclick=async()=>{
  $('approve').disabled=true;
  try{const info=await api('start',{plan:d.plan,profile:$('profile').value,approve:true,path:$('path')?.value,text:$('text')?.value,selector:$('selector')?.value,image:$('image')?.value,command:$('command')?.value,agentModel:$('agentModel')?.value||''});modal.close();watch(info.id)}
  catch(e){fail(e)}
 };
}
const phaseOrder={waiting:0,preparing:1,ready:1,running:2,checked:2,cleaning:3,complete:4,stopped:0};
function flowMarkup(lanes,error=false){
 const active=Math.min(...Object.values(lanes).map(l=>phaseOrder[l.phase==='stopped'?l.lastPhase:l.phase]??0));
 return ['Resolve commits','Start containers','Run checks','Clean up','Complete'].map((label,i)=>{
  const done=i<active||(i===4&&active===4),current=i===active&&!done&&!error;
  return '<div class="flowStep '+(done?'done':current?'running':'')+'"><span class="flowMark">'+(done?ico('passed'):String(i+1))+'</span><span>'+label+'</span></div>';
 }).join('');
}
function renderIsolation(security,audit){
 $('isolation').hidden=!security;
 if(!security)return;
 const all=Object.entries(security.base||{});
 const names={network_off:'External network disabled',root_readonly:'Read-only root filesystem',non_root:'Non-root user',no_capabilities:'Capabilities dropped',no_privilege_escalation:'Privilege escalation disabled',no_host_mounts:'No host or persistent volume mounts',limited_resources:'CPU, memory and process limits',no_privileged_mode:'Privileged mode disabled'};
 $('isolationTitle').textContent='Isolation · '+all.filter(([k,v])=>v&&security.head?.[k]).length+' checks verified';
 $('isolationChecks').innerHTML=all.map(([k,v])=>'<div>'+dot(v&&security.head?.[k]?'passed':'failed')+esc(names[k]||k)+'</div>').join('')+'<div class="runtimeAudit">'+(audit?'Runtime scan: '+esc(audit.critical)+' critical, '+esc(audit.high)+' high findings':'Runtime scan: no matching image report')+'</div>';
}
function renderAgentStrip(id,report){
 const target=$(id);target.hidden=!report;if(!report)return;
 const names={pending:'Waiting',running:'Working',complete:'Complete',unavailable:'Unavailable'};
 const checks=report.checks||[],failed=checks.filter(c=>c.status==='failed').length;
 const count=checks.length?' · '+checks.length+' additional check'+(checks.length===1?'':'s')+(failed?' · '+failed+' failed':''):'';
 target.innerHTML='<div class="agentStripTitle"><b>Review agents</b><span>'+esc(report.model)+' · local'+esc(count)+'</span></div><div class="agentStages">'+report.stages.map(stage=>'<div class="agentStage"><b>'+esc(stage.name)+'</b><span class="agentState '+esc(stage.status)+'">'+esc(names[stage.status]||stage.status)+'</span></div>').join('')+'</div>';
}
function agentReportMarkup(report){
 if(!report)return '<p class="diffEmpty">AI review was not enabled for this run.</p>';
 const checks=report.checks||[],risk=report.risk;
 const statusRows=checks.map(c=>'<tr><td>'+esc(c.label)+'</td><td>'+esc(c.base??'—')+'</td><td>'+esc(c.head??'—')+'</td><td class="agentResult '+esc(c.status)+'">'+esc(labels[c.status]||c.status)+'</td></tr>').join('');
 const section=(title,value)=>value?'<div class="agentText"><h3>'+title+'</h3><p>'+esc(value)+'</p></div>':'';
 return '<div class="agentReport">'+(risk?section('Code reviewer · hypothesis'+(risk.file?' · '+esc(risk.file):''),risk.risk)+section('Scenario to verify',risk.scenario):'')+section('Check planner',report.plan)+
 (checks.length?'<div class="agentText"><h3>Additional evidence checks</h3><table class="agentChecks"><thead><tr><th>Visible label</th><th>Base</th><th>PR</th><th>Result</th></tr></thead><tbody>'+statusRows+'</tbody></table><p class="tiny">Agent-suggested stability checks, evaluated against captured browser text. Changed values may be intentional.</p></div>':'<p class="tiny">No additional browser assertions were verified.</p>')+
 section('Evidence reviewer',report.finding)+section('Suggested next step',report.next_step)+
 '<p class="tiny">Model assessment is advisory. Review the observed checks before merging.</p></div>';
}
function renderLive(job){
 $('empty').hidden=true;$('workspace').hidden=true;$('historyPage').hidden=true;$('live').hidden=false;selectNav('history');
 $('new').disabled=job.active;$('history').disabled=job.active;
 $('liveRepo').textContent=job.repo+' / PR #'+job.number;
 $('liveTitle').textContent=job.title;
 $('liveTime').textContent=job.elapsed.toFixed(1)+'s';
 $('liveFlow').innerHTML=flowMarkup(job.lanes,!!job.error);
 renderAgentStrip('liveAgents',job.agents);
 if($('liveLanes').dataset.job!==job.id){
  $('liveLanes').dataset.job=job.id;
  $('liveLanes').innerHTML=['base','head'].map(side=>'<section class="liveLane"><div class="laneHeading"><div><h2>'+ (side==='base'?'Base':'Pull request')+'</h2><code id="'+side+'Sha"></code></div><span class="laneState" id="'+side+'State"></span></div><div class="laneProgress" id="'+side+'Progress"></div><div class="laneMessage" id="'+side+'Message"></div><pre class="liveConsole" id="'+side+'Console"></pre></section>').join('');
 }
 for(const side of ['base','head']){
  const lane=job.lanes[side],step=phaseOrder[lane.phase]??0;
  $(side+'Sha').textContent=clip(lane.sha);
  $(side+'State').textContent=lane.phase==='complete'?'Removed':lane.phase==='stopped'?'Stopped':lane.phase==='waiting'?'Waiting':'In progress';
  $(side+'State').className='laneState '+lane.phase;
  $(side+'Message').textContent=lane.message;
  $(side+'Progress').innerHTML=['Fetch','Container','Checks','Cleanup'].map((s,i)=>'<span class="'+(step>i?'done':step===i&&lane.phase!=='stopped'?'current':'')+'">'+s+'</span>').join('');
  const consoleEl=$(side+'Console'),nearEnd=consoleEl.scrollHeight-consoleEl.scrollTop-consoleEl.clientHeight<25;
  const trace=(lane.trace||[]).map(([t,msg])=>'['+t.toFixed(1)+'s] '+msg).join('\n');
  consoleEl.textContent=trace+(lane.logs?'\n\n'+lane.logs:'\n\nWaiting for command output…');
  if(nearEnd)consoleEl.scrollTop=consoleEl.scrollHeight;
 }
  $('liveActivity').innerHTML=job.events.slice(-4).reverse().map(([t,msg])=>'<div class="activityRow"><code>'+esc(t)+'s</code><span>'+esc(msg)+'</span></div>').join('');
 $('liveError').hidden=!job.error;$('liveError').textContent=job.error||'';
 $('cancel').hidden=!job.active;
}
async function watch(id){
 jobId=id;
 try{
  const {job}=await api('job');if(!job||job.id!==jobId)return;
  renderLive(job);
  if(job.active){
   $('cancel').onclick=async()=>{try{$('cancel').disabled=true;await api('cancel')}catch(e){$('liveError').hidden=false;$('liveError').textContent=e.message}};
   setTimeout(()=>watch(id),550);
  }else{
   $('cancel').disabled=false;jobId=null;
   if(!job.error)load(job.id);
  }
 }catch(e){$('liveError').hidden=false;$('liveError').textContent='Connection interrupted. Reconnecting…';setTimeout(()=>watch(id),1800)}
}
async function history(page=1){
 if(jobId)return;
 stop();$('empty').hidden=true;$('workspace').hidden=true;$('live').hidden=true;$('historyPage').hidden=false;selectNav('history');
 $('historyRows').innerHTML='<tr><td colspan="5" class="homeEmpty">Loading reviews…</td></tr>';
 let s;
 try{s=await api('history',{page})}catch(e){fail(e);return}
 const draw=()=>{
  const q=$('historyFilter').value.trim().toLowerCase();
  const items=s.items.filter(x=>(x.title+' '+x.repo).toLowerCase().includes(q));
  $('historyRows').innerHTML=items.map((x,i)=>'<tr class="runRow"><td><button class="repoLink" data-run="'+i+'"><i>'+ico('pull')+'</i><span>'+esc(x.title)+'<small>'+esc(x.repo)+' #'+esc(x.number)+'</small></span></button></td><td>'+esc(profiles[x.profile]||x.profile)+'</td><td><code>'+esc(x.head)+'</code></td><td>'+esc(stamp(x.at))+'</td><td class="rowOpen">'+ico('next')+'</td></tr>').join('')||'<tr><td colspan="5" class="homeEmpty">'+(q?'No matching reviews.':'No completed reviews yet.')+'</td></tr>';
  $('historyRows').querySelectorAll('[data-run]').forEach(btn=>{const open=()=>load(items[Number(btn.dataset.run)].id);btn.closest('tr').onclick=open;btn.onclick=e=>{e.stopPropagation();open()}});
 };
 $('historyFilter').oninput=draw;draw();
 $('historyPages').innerHTML='<button id="historyPrev" '+(page<=1?'disabled':'')+'>Previous</button><span>Page '+page+'</span><button id="historyNext" '+(s.items.length<30?'disabled':'')+'>Next</button>';
 $('historyPrev').onclick=()=>history(page-1);$('historyNext').onclick=()=>history(page+1);
 $('historyClear').disabled=!s.items.length;
 $('historyClear').onclick=()=>{popup('Clear history','<p>Remove persisted review evidence from this workspace?</p><div class="row end"><button id="clearCancel">Cancel</button><button class="danger" id="clearConfirm">Clear history</button></div>');$('clearCancel').onclick=()=>modal.close();$('clearConfirm').onclick=async()=>{try{await api('clear');modal.close();run=undefined;history()}catch(e){fail(e)}}};
}
async function checkRuntime(){
 const r=await api('runtime');runtime=r;
 $('health').textContent=r.login?'GitHub connected':'Public GitHub';
 $('health').className=r.login?'connected':'';
 return r;
}
$('runtime').onclick=async()=>{
 popup('Connections','<p>Checking connection…</p>');const key=seq;
 let r;
 try{r=await checkRuntime()}catch(e){if(seq===key){body.innerHTML='<div class="error">'+esc(e.message)+'</div><button id="recheck">Retry</button>';$('recheck').onclick=$('runtime').onclick}return}
 if(seq!==key)return;
 body.innerHTML=details('GitHub',r.login?'@'+r.login:'Public access only')+details('Docker',r.docker||'Unavailable')+details('Hosts',r.hosts.join(', '))+'<details class="connectionProfiles"><summary>Runtime images</summary>'+Object.keys(profiles).filter(k=>!hostedMode||!['custom','custom-browser'].includes(k)).map(k=>details(profiles[k],['custom','custom-browser'].includes(k)?'Local image':r.images[k]?'Ready':'Image or clean scan required')).join('')+'</details>'+(hostedMode?'<p>GitHub App authorization for this isolated workspace.</p>':'<p>Use the setup launcher to connect or switch GitHub accounts.</p>')+'<div class="row"><button id="browseRuntime">Browse repositories</button><button id="recheck">Refresh</button>'+(hostedMode?'<button id="logout">Sign out</button>':'')+'</div>';
 $('browseRuntime').onclick=browse;$('recheck').onclick=$('runtime').onclick;if($('logout'))$('logout').onclick=async()=>{await api('logout');window.location.assign('/login')};
};
$('guide').onclick=()=>popup('How it works','<img src="/flow.svg" alt="GitHub provides two pinned commits. Optional local agents inspect changed code and select evidence checks. Temporary containers execute the approved plan and the report retains the results."><div class="row end"><a href="/flow.svg" target="_blank" rel="noopener">Open diagram</a></div>',true);
$('export').onclick=()=>{
 const clean=x=>String(x).replace(/[\r\n]+/g,' ').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/([!\x60\[\]*_\\])/g,'\\$1');
 const controls=run.result.security?['## Container isolation',...Object.entries(run.result.security.base||{}).map(([key,value])=>'- '+clean(key.replaceAll('_',' '))+': '+(value&&run.result.security.head?.[key]?'verified on both containers':'unverified'))]:[];
 const text=['# '+clean(run.meta.title),run.meta.url,'Base '+run.meta.base,'PR '+run.meta.head,'Run '+run.at,...run.checks.map(t=>'**'+labels[t.status]+'** · '+clean(t.title)+'\n\n'+clean(t.detail)),...controls,...(run.agents?['## Local AI review · '+clean(run.agents.model),...run.agents.stages.map(s=>clean(s.name)+' · '+clean(s.status)+' — '+clean(s.detail)),...run.agents.checks.map(c=>clean(c.label)+' · Base '+clean(c.base??'—')+' · PR '+clean(c.head??'—')+' · '+clean(c.status)),'Suggested next step: '+clean(run.agents.next_step||'Unavailable')]:[])].join('\n\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/markdown'}));a.download='review-'+run.meta.number+'-'+clip(run.meta.head)+'.md';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
};
$('expand').onclick=()=>popup('Review evidence','<div class="fleximg">'+$('stage').innerHTML+'</div>',true);
 $('history').onclick=()=>history();$('new').onclick=()=>{showHome();$('homeLink').focus()};$('homeImport').onsubmit=e=>{e.preventDefault();prepare($('homeLink').value.trim())};
 $('homeRefresh').onclick=()=>renderHome(true);
 document.querySelector('.brand').onclick=e=>{e.preventDefault();showHome()};
$('again').onclick=()=>prepare(run.meta.url);
$('deskTab').onclick=showHome;
$('play').onclick=playback;
$('prev').onclick=()=>{stop();showAt(idx-1)};$('next').onclick=()=>{stop();showAt(idx+1)};
qs('[data-view]').forEach(b=>b.onclick=()=>changeView(b.dataset.view));
qs('[data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;drawTab()});
(async()=>{
 const s=await api('state');hostedMode=!!s.hosted;Object.assign(customs,s.custom);Object.assign(profiles,s.custom);
 if(s.history.length){await load(s.history[0].id);checkRuntime().catch(()=>{})}else showHome();
 if(s.job?.active||s.job?.error)watch(s.job.id);
})().catch(fail);
