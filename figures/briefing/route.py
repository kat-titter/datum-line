"""One view per click and printed page. Keep technical figures behind the appendix link."""
import json
import re

# (Source template, reveal) pairs. A reveal counts as a full view in the timing budget.
# The solution carries the talk: the problem in one view (the map), alignment on the vehicle control, the AMG 900 case and
# what alignment does for drug wells, then the record, the playground and the sharing layer (template 6, views 1 to 3).
# The count and feature families, the control check and the eleven fields moved to the appendix after A7, so A1 to A7 keep their codes.
CORE=[(0,0),(1,0),(1,1),(1,2),(4,0),(5,0),(2,1),(5,1),(6,1),(6,2),(6,3),(7,0),(8,0),(9,0)]
EXTRA=[(10,0),(1,3),(6,0),(2,0),(3,1),(4,1),(5,2),(5,3),(1,4),(4,2),(3,0)]
names={v:f'{n:02}' for n,v in enumerate(CORE,1)}
names.update({v:f'A{n}' for n,v in enumerate(EXTRA)})
assert len(names)==len(CORE)+len(EXTRA)
LAST_TALK=names[CORE[-1]]

def install(s):
    meta=json.loads(re.search(r'const META=(\[.*?\]);',s,re.S)[1])
    all_views={(i,j) for i,m in enumerate(meta) for j in range(len(m['steps']['tag']) if m['steps'] else 1)}
    assert len(names)==len(CORE)+len(EXTRA), 'a view is listed twice'
    assert set(names)==all_views, all_views.symmetric_difference(names)
    pages=[[i,j,key] for (i,j),key in names.items()]
    s=s.replace('Evidence shown is public JUMP Cell Painting data (CC0). Click, or press the space bar or an arrow, for the next view or slide; press D for sources and figure legends; scroll to browse.',
                'Use the arrow keys or click to advance. Press D for methods, A for the appendix and Esc to return.')
    s=s.replace('Documents: white paper, product vision, roadmap, landscape, brand','Supporting documents ↗')
    s=s.replace('const deck=document.getElementById', 'const ROUTE='+json.dumps(pages)+';\nconst deck=document.getElementById')
    return share_images(s[:s.index('META.forEach((m,i)=>')]+SCRIPT+s[s.rindex('</script>'):])

def share_images(s):
    """Store a single full-resolution copy of each repeated micrograph in the offline deck."""
    from collections import Counter
    attr=re.compile(r' (src|href)="(data:image/jpeg;base64,[A-Za-z0-9+/=]{12000,})"')
    counts=Counter(m[2] for m in attr.finditer(s))
    keys={uri:n for n,uri in enumerate(u for u,count in counts.items() if count>1)}
    if not keys:return s
    s=attr.sub(lambda m:f' data-field-{m[1]}="{keys[m[2]]}"' if m[2] in keys else m[0],s)
    script='<script id="dl-fields">\n{\nconst images='+json.dumps(list(keys))+';'+r'''
for(const template of document.querySelectorAll('template')){
  for(const attr of ['src','href']){
    const key='data-field-'+attr;
    for(const field of template.content.querySelectorAll('['+key+']')){
      field.setAttribute(attr,images[+field.getAttribute(key)]);
      field.removeAttribute(key);
    }
  }
}
}
</script>'''
    return s.replace('<main id="deck">',script+'<main id="deck">',1)


SCRIPT=r"""
// Each view has its own scroll position. The appendix is mounted only on request.
const legacy=Object.fromEntries(ROUTE.map(([i,s,id])=>[String(i+1).padStart(2,'0')+String.fromCharCode(97+s),id]));
const appendix=id=>id.startsWith('A');
// A link drawn inside an SVG reports its tag name in lower case.
const pressable=el=>/^(a|button)$/i.test(el.tagName);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const lastTalk=ROUTE.filter(([,,id])=>!appendix(id)).at(-1)[2];
let extra=null,returnTo=lastTalk,tgt=null,last=0;
const io=new IntersectionObserver(entries=>entries.forEach(e=>{
  if(e.intersectionRatio>=.3)e.target.classList.add('in');
}),{threshold:[0,.3]});
function mount(open){
  extra=open;io.disconnect();secs.length=0;deck.replaceChildren();
  for(const [i,step,id] of ROUTE){
    if(appendix(id)!==open)continue;
    const m=META[i],sec=document.createElement('section'),box=document.createElement('div');
    const st=document.createElement('div'),root=st.attachShadow({mode:'open'});
    sec.id=id;sec.setAttribute('aria-label',(open?'Appendix ':'Slide ')+id);
    box.className='box';st.className='stage';st.classList.toggle('details',!!window.__details);
    root.appendChild(document.getElementById('t'+i).content.cloneNode(true));
    if(m.steps){
      const r=root.querySelector('[class*="step-"]');
      r.className=r.className.replace(/step-\d/,'step-'+step);
      for(const k in m.steps)root.querySelectorAll('[data-h="'+k+'"]').forEach(e=>e.textContent=m.steps[k][step]);
    }
    if(i===3&&step===0){
      const viewer=root.querySelector('.field-view'), photo=viewer.querySelector('img');
      let source;
      function close(){
        viewer.hidden=true;
        source?.focus({preventScroll:true});
      }
      for(const tile of root.querySelectorAll('.gallery .field')){
        tile.onclick=()=>{
          source=tile;
          const img=tile.querySelector('img');
          viewer.dataset.lab=tile.dataset.lab;
          viewer.querySelector('.identity').textContent=tile.textContent;
          photo.src=img.src;photo.alt=img.alt;photo.style.transform=img.style.transform;
          viewer.hidden=false;
          viewer.focus({preventScroll:true});
        };
      }
      viewer.onclick=close;
      viewer.onkeydown=e=>{
        if(e.key==='Escape'){e.preventDefault();close();}
        if(e.key==='Tab'){e.preventDefault();close();}
      };
    }
    const style=document.createElement('style');
    style.textContent='.pdf{display:none!important}.pdfv{visibility:hidden!important}';
    root.appendChild(style);
    const n=secs.length;
    if(id!==(open?ROUTE.at(-1)[2]:lastTalk))st.classList.add('click');
    st.addEventListener('click',e=>{
      if(e.defaultPrevented||e.composedPath().some(pressable))return;
      go(n+1);
    });
    box.appendChild(st);sec.appendChild(box);deck.appendChild(sec);
    secs.push({id,i,m,step,st,root,sec});io.observe(st);
  }
}
function cur(){
  let b=0,bd=Infinity;
  secs.forEach(({sec},i)=>{
    const r=sec.getBoundingClientRect(),d=Math.abs(r.top+r.height/2-innerHeight/2);
    if(d<bd){bd=d;b=i;}
  });return b;
}
function go(n,instant=false){
  if(n<0||n>=secs.length)return;
  tgt=n;last=Date.now();
  secs[n].sec.scrollIntoView({behavior:instant||reduced.matches?'instant':'smooth',block:'center'});
}
function jump(){
  const hash=location.hash.slice(1),key=legacy[hash]||hash;
  const id=ROUTE.some(v=>v[2]===key)?key:'01',open=appendix(id);
  if(open&&extra===false)returnTo=secs[cur()].id;
  if(open!==extra)mount(open);
  go(secs.findIndex(s=>s.id===id),true);
}
function visit(id){
  if(location.hash==='#'+id)jump();else location.hash=id;
}
jump();
addEventListener('hashchange',jump);
addEventListener('click',e=>{
  const a=e.composedPath().find(el=>/^a$/i.test(el.tagName));
  if(!a||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  const href=a.getAttribute('href');
  if(href&&href.startsWith('#')){
    e.preventDefault();
    visit(extra&&href.slice(1)===lastTalk?returnTo:href.slice(1));
  }
});
for(const key of ['wheel','touchstart','pointerdown'])addEventListener(key,()=>{tgt=null;},{passive:true});
addEventListener('keydown',e=>{
  if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey)return;
  const k=e.key;
  if((k==='Enter'||k===' ')&&e.composedPath().some(pressable))return;
  const base=Date.now()-last<700&&tgt!==null?tgt:cur();
  if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].includes(k)){e.preventDefault();go(base+1);}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].includes(k)){e.preventDefault();go(base-1);}
  else if(k==='Home'){e.preventDefault();go(0);}
  else if(k==='End'){e.preventDefault();go(secs.length-1);}
  else if(k==='a'||k==='A'){e.preventDefault();visit('A0');}
  else if(k==='Escape'&&extra){e.preventDefault();visit(returnTo);}
  else if(k==='d'||k==='D'){
    window.__details=!window.__details;
    secs.forEach(({st})=>st.classList.toggle('details',window.__details));
  }
});
"""
