(function(){
var t=document.querySelector('.menu-toggle'),n=document.getElementById('main-nav');
if(t&&n){t.addEventListener('click',function(){var o=n.classList.toggle('open');t.setAttribute('aria-expanded',o)});
n.addEventListener('click',function(e){if(e.target.tagName==='A'&&e.target.getAttribute('href').indexOf('#')>-1){n.classList.remove('open');t.setAttribute('aria-expanded','false')}})}
function ev(name,p){try{window.gtag&&gtag('event',name,p||{})}catch(e){}}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'';
if(h.indexOf('wa.me/')>-1)ev('whatsapp_click',{link_url:h});else if(h.indexOf('mailto:')===0)ev('email_click');else if(h.indexOf('tel:')===0)ev('phone_click')});
var sc=document.querySelector('.sticky-cta');if(sc){var ct=document.getElementById('smz-contact');var vis=false;if(ct&&'IntersectionObserver' in window){new IntersectionObserver(function(e){vis=e[0].isIntersecting;upd()}).observe(ct)}function upd(){sc.classList.toggle('show',window.scrollY>500&&!vis)}window.addEventListener('scroll',upd,{passive:true});upd()}
var f=document.getElementById('lead-form');if(!f)return;
var msg=f.querySelector('.form-msg'),btn=f.querySelector('button');
function show(t,err){msg.hidden=false;msg.textContent=t;msg.className='form-msg'+(err?' err':'')}
f.addEventListener('submit',function(e){e.preventDefault();
var name=f.querySelector('#f-name'),phone=f.querySelector('#f-phone');
if(!name.value.trim()){show('נא למלא שם',1);name.focus();return}
if(phone.value.replace(/\D/g,'').length<9){show('נא למלא מספר טלפון תקין',1);phone.focus();return}
if(f.querySelector('#f-hp').value){return}
var d={};new FormData(f).forEach(function(v,k){if(k!=='_honey')d[k]=v});
d.access_key='e28c5529-4cef-4ed3-b969-c964344bde7b';d.subject='SUPER MAZI – פנייה חדשה מהאתר';d.from_name='אתר SUPER MAZI';d['עמוד']=location.href;d.botcheck='';
btn.disabled=true;
var ac=window.AbortController?new AbortController():null,tm=setTimeout(function(){ac&&ac.abort()},15000);
fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(d),signal:ac?ac.signal:undefined})
.then(function(r){return r.json()}).then(function(r){if(r&&r.success){f.reset();show('תודה! הפרטים התקבלו ואחזור אליכם בהקדם.');ev('generate_lead',{form:'contact'})}else{throw 0}})
.catch(function(){show('משהו השתבש בשליחה. אפשר לנסות שוב או לכתוב לי בוואטסאפ: 054-2580123',1)})
.then(function(){clearTimeout(tm);btn.disabled=false})});
})();