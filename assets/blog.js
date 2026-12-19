'use strict';
document.documentElement.classList.add('js');
const ro = document.documentElement.lang === 'ro';
const menu = document.querySelector('.menu');
const nav = document.getElementById('nav');
function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('opened',open);
}
menu.addEventListener('click', () => setMenu(!nav.classList.contains('opened')));
document.addEventListener('keydown', ev => {
  if(ev.key === 'Escape' && nav.classList.contains('opened')) {
    setMenu(false);
    menu.focus();
  }
});
document.addEventListener('click', ev => {
  if (!ev.target.closest('.bar')) setMenu(false);
});
const search = document.querySelector('.finder input');
if (search) {
  const grid = document.querySelector('.listing .grid');
  const spot = document.getElementById('spot');
  const feature = spot.firstElementChild;
  const cards = [...document.querySelectorAll('article[data-cat]')];
  const filters = [...document.querySelectorAll('[data-filter]')];
  const feedback = document.querySelector('.feedback');
  const clean = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  const index = cards.map(card => clean(card.dataset.search+' '+card.innerText));
  let category = 'all';
  function filter(updateUrl=true) {
    const q = clean(search.value);
    const all = category==='all' && !q;
    spot.hidden = !all;
    feature.className = all ? 'feature' : 'card';
    if(all) spot.append(feature);
    else grid.prepend(feature);
    let count=0;
    cards.forEach((card,i) => {
      card.hidden = (category!=='all' && card.dataset.cat!==category) ||
        !q.split(' ').every(word => index[i].includes(word));
      if (!card.hidden) count++;
    });
    filters.forEach(f=>f.setAttribute('aria-pressed',String(f.dataset.filter===category)));
    document.querySelector('.empty').hidden = count!==0;
    feedback.textContent = all ? '' : count + (ro ? (count===1?' ghid':' ghiduri') : (count===1?' guida':' guide'));
    if(updateUrl) {
      const params = new URLSearchParams(location.search);
      if(category==='all') params.delete('topic');
      else params.set('topic',category);
      const query=params.toString();
      history.replaceState(null,'',location.pathname+(query ? '?'+query : ''));
    }
  }
  const topic = new URLSearchParams(location.search).get('topic');
  if(filters.some(f=>f.dataset.filter===topic)) category=topic;
  filters.forEach(f=>f.addEventListener('click',()=>{
    const position=f.getBoundingClientRect().top;
    category=f.dataset.filter;
    filter();
    if(f.getBoundingClientRect().top < 0 || f.getBoundingClientRect().top>innerHeight-80)
      window.scrollBy(0,f.getBoundingClientRect().top-Math.min(120,position));
  }));
  search.addEventListener('input',()=>filter());
  document.querySelector('.reset').addEventListener('click',()=>{
    search.value='';category='all';filter();search.focus();
  });
  window.addEventListener('pageshow',()=>filter(false));
}
document.getElementById('print')?.addEventListener('click',()=>window.print());
document.getElementById('copy')?.addEventListener('click',async()=>{
  const status=document.getElementById('copied');
  const url=document.querySelector('[rel=canonical]').href;
  try{
    await navigator.clipboard.writeText(url);
    status.textContent=ro?'Link copiat':'Link copiato';
  }catch{
    status.textContent=url;
    const range=document.createRange();
    range.selectNodeContents(status);
    const selection=window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  }
});
