
const menu=document.querySelector('.menu');const nav=document.querySelector('.nav-links');
if(menu&&nav){menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});}
document.querySelectorAll('[data-filter]').forEach(btn=>btn.addEventListener('click',()=>{document.querySelectorAll('[data-filter]').forEach(b=>b.classList.remove('active'));btn.classList.add('active');const v=btn.dataset.filter;document.querySelectorAll('[data-cat]').forEach(el=>{el.style.display=(v==='all'||el.dataset.cat.includes(v))?'block':'none';});}));
document.querySelectorAll('[data-year]').forEach(el=>{el.textContent=new Date().getFullYear();});

const search=document.querySelector('#article-search'),year=document.querySelector('#context-year');function filterInsights(){document.querySelectorAll('.insight-card').forEach(c=>{c.hidden=!(c.textContent.toLowerCase().includes(search.value.toLowerCase())&&(!year.value||c.dataset.context===year.value));});}if(search&&year){search.addEventListener('input',filterInsights);year.addEventListener('change',filterInsights);}