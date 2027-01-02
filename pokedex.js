/* ---------- le Pokédex de l'hermine ----------
   Un registre par Pokémon, toutes extensions confondues. build.py place ce fichier dans le moteur, juste avant les jauges de l'accueil.
   DATA.dex[n-1] = [nom, catégorie, génération, types, pré-évolution ou 0] (gen_dex.py) ; 5e colonne d'une carte = son ou ses numéros (gen_pk.py).
   Un Pokémon est consigné dès qu'on possède une de ses cartes : tout se déduit de la collection, y compris celle d'avant le registre.
   HUB.dx = {at: ouverture du registre, n: {numéro: jour, 0 = avant le registre}, p: {numéro: carte choisie comme portrait}, vu: dernier passage}. */
const DEX=DATA.dex,DX_REG=['Kanto','Johto','Hoenn','Sinnoh','Unys','Kalos','Alola','Galar et Hisui','Paldea'];
const DX_TY=[,['Normal','#6f6f63'],['Combat','#b3322c'],['Vol','#5b6fb8'],['Poison','#8b3f96'],['Sol','#96702a'],['Roche','#7d6b32'],['Insecte','#66781a'],['Spectre','#5f4d8a'],['Acier','#5c6b7e'],['Feu','#c4501b'],['Eau','#2f6bc0'],['Plante','#3d8238'],['Électrik','#8f6c00'],['Psy','#c43a68'],['Glace','#2b7f8a'],['Dragon','#5034c4'],['Ténèbres','#57463a'],['Fée','#b04c8c']];
const dxNums=c=>[].concat(c.raw[4]||[]),DX_CARDS={},DX_KIDS={},DX_GEN=DX_REG.map(()=>[]);
Object.values(GAMES.pk.CARD).forEach(c=>dxNums(c).forEach(n=>(DX_CARDS[n]=DX_CARDS[n]||[]).push(c)));
DEX.forEach((d,i)=>{DX_GEN[d[2]-1].push(i+1);if(d[4])(DX_KIDS[d[4]]=DX_KIDS[d[4]]||[]).push(i+1)});
const DX_ALL=DEX.map((d,i)=>i+1).filter(n=>DX_CARDS[n]);                     // Pokémon qui ont au moins une carte ici : eux seuls comptent
const dxId=n=>'N° '+String(n).padStart(4,'0'),dxPl=(n,a,b)=>`${n.toLocaleString('fr-FR')} ${n>1?b:a}`;
const dxDay=(d=new Date())=>Math.round(new Date(d.getFullYear(),d.getMonth(),d.getDate()).getTime()/864e5);
const dxOwn=n=>(DX_CARDS[n]||[]).filter(c=>isOwnedBase(c.id)),dxHas=n=>(DX_CARDS[n]||[]).some(c=>isOwnedBase(c.id));
const dxScore=c=>jrScore('pk',c,bestVariantOf(c.id));
const dxFace=n=>{const L=dxOwn(n),p=HUB.dx.p[n];return L.find(c=>c.id===p)||L.sort((a,b)=>dxScore(b)-dxScore(a))[0]||null};
const dxRoot=n=>{while(DEX[n-1][4])n=DEX[n-1][4];return n};
const dxLine=n=>{const S=[];let L=[dxRoot(n)];while(L.length){S.push(L);L=L.flatMap(x=>DX_KIDS[x]||[])}return S};   // la lignée, un tableau par stade
const DX_LINES=DEX.map((d,i)=>i+1).filter(n=>!DEX[n-1][4]&&DX_KIDS[n]).map(n=>dxLine(n).flat().filter(x=>DX_CARDS[x])).filter(L=>L.length>1);
function dxSync(){                                       // consigne ce que la collection contient déjà : lots, échanges, promos, partie importée
  const first=!HUB.dx||!HUB.dx.n,D=HUB.dx=first?{at:Date.now(),n:{},p:{},vu:0}:HUB.dx;let ch=first;
  DX_ALL.forEach(n=>{if(D.n[n]===undefined&&dxHas(n)){D.n[n]=first?0:dxDay();ch=true}});
  if(ch)saveHub();
}
let dxWait=[];                                           // numéros consignés dans les boosters passés par un saut, annoncés au booster d'arrivée
function dxFlip(item,pack){                              // une carte vient d'être retournée et rangée ; item.dx = premier numéro nouveau
  const N=dxNums(item.card).filter(n=>HUB.dx.n[n]===undefined);if(!N.length)return;
  N.forEach(n=>HUB.dx.n[n]=dxDay());(pack.dex=pack.dex||[]).push(...N);item.dx=N[0];
}
const dxTag=(el,item)=>{if(item.dx)el.insertAdjacentHTML('beforeend',`<span class="dxtag">${dxId(item.dx)}<br>Pokédex</span>`)};
function dxPackDone(pack){                               // le booster est fini : ce qui vient d'entrer au registre, et les lignées bouclées
  dxWait.push(...pack.dex||[]);if(skipping)return;
  const N=dxWait;dxWait=[];if(!N.length)return;
  toast(`Pokédex : ${N.slice(0,4).map(n=>DEX[n-1][0]).join(', ')}${N.length>4?` et ${N.length-4} de plus`:''}`);
  const L=[...new Set(N.map(dxRoot))].map(r=>[r,dxLine(r).flat().filter(x=>DX_CARDS[x])]).filter(([,l])=>l.length>1&&l.every(dxHas));
  if(L.length>3){setTimeout(()=>{toast(`${L.length} lignées complètes : ${L.slice(0,4).map(([r])=>DEX[r-1][0]).join(', ')}${L.length>4?'…':''}`);beep([659,784,988,1319])},1200);return}   // un saut peut en boucler beaucoup d'un coup
  L.forEach(([r],i)=>setTimeout(()=>{toast(`Lignée complète : ${DEX[r-1][0]} !`);beep([659,784,988,1319])},1200+i*900));
}
/* ---- la page : tiroirs à gauche, contenu du tiroir à droite ---- */
let dxG=1,dxF='all',dxQ='',dxHi=null,dxVu=0;
const dxNorm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’']/g,"'");
const dxShape=n=>{const g=DEX[n-1][2],i=n-DX_GEN[g-1][0],r=Math.ceil(DX_GEN[g-1].length/16);return `<span class="dx-s" style="--sh:url(images/dex/${g}.webp);--sx:${i%16/15*100}%;--sy:${r>1?Math.floor(i/16)/(r-1)*100:0}%"></span>`};
const dxSeal=(a,b)=>a>=b?'🏆 Complet':a>=b*.75?'🥇':a>=b*.5?'🥈':a>=b*.25?'🥉':'';
const dxImg=(box,c)=>{const im=document.createElement('img');im.alt='';im.loading='lazy';im.decoding='async';im.referrerPolicy='no-referrer';box.replaceChildren(im);loadImg(im,c,()=>im.remove())};   // la même image que dans le classeur : déjà en cache
function dxOpen(){dxSync();dxHi=pickLine(HERMINE.DEX.hi);dxVu=HUB.dx.vu||HUB.dx.at;HUB.dx.vu=Date.now();saveHub()}   // à l'arrivée sur la page
const dxNew=n=>HUB.dx.n[n]>=dxDay(new Date(dxVu))&&HUB.dx.n[n]>0;
function dxTile(n){
  const d=DEX[n-1],own=dxOwn(n);
  if(!DX_CARDS[n])return `<div class="dx-c mq abs" title="Aucune carte dans les extensions des archives"><span class="dx-im">${dxShape(n)}</span><span class="no">${dxId(n)}</span><span class="nm">Aucune carte</span></div>`;
  if(!own.length)return `<button class="dx-c mq" data-dx="${n}" aria-label="${dxId(n)}, pas encore consigné"><span class="dx-im">${dxShape(n)}</span><span class="no">${dxId(n)}</span><span class="nm">?</span></button>`;
  return `<button class="dx-c" data-dx="${n}" title="${esc(d[0])}">${dxNew(n)?'<span class="new">Nouveau</span>':''}<span class="dx-im" data-dxi="${n}"></span><span class="no">${dxId(n)}</span><span class="nm">${esc(d[0])}</span><span class="qt">${own.length} / ${DX_CARDS[n].length}</span></button>`;
}
function dxList(){                                       // ce que montre le tiroir ; une recherche parcourt tous les tiroirs
  const q=dxNorm(dxQ.trim()),num=/^\d+$/.test(q)?+q:0;
  return (q?DEX.map((d,i)=>i+1).filter(n=>num?n===num:dxNorm(DEX[n-1][0]).includes(q)):DX_GEN[dxG-1]).filter(n=>dxF==='all'||DX_CARDS[n]&&dxHas(n)===(dxF==='own'));
}
function dxGrid(){
  const box=$('hubDex').querySelector('.dx-g'),L=dxList();
  box.innerHTML=L.map(dxTile).join('')||`<div class="dx-vide">${dxQ.trim()?'Aucun Pokémon ne correspond.':dxF==='miss'?'Il ne manque personne dans ce tiroir.':'Ce tiroir est encore vide.'}</div>`;
  box.querySelectorAll('[data-dxi]').forEach(b=>dxImg(b,dxFace(+b.dataset.dxi)));
  box.querySelectorAll('[data-dx]').forEach(b=>b.onclick=()=>dxFile(+b.dataset.dx));
}
function dxDraw(){
  dxSync();
  const box=$('hubDex'),own=DX_ALL.filter(dxHas),S0=new Set(own),lin=DX_LINES.filter(L=>L.every(n=>S0.has(n))).length;
  const gs=DX_GEN.map(L=>{const a=L.filter(n=>DX_CARDS[n]);return [a.filter(n=>S0.has(n)).length,a.length]}),[a,b]=gs[dxG-1],R=DX_GEN[dxG-1];
  box.innerHTML=`<div class="dx"><div class="dx-top"><h2>Pokédex</h2><span><b>${own.length.toLocaleString('fr-FR')}</b> / ${dxPl(DX_ALL.length,'Pokémon consigné','Pokémon consignés')}</span><span><b>${lin}</b> / ${dxPl(DX_LINES.length,'lignée complète','lignées complètes')}</span></div>
    <div class="dx-tir" role="group" aria-label="Tiroirs par région">${DX_REG.map((r,i)=>{const [x,y]=gs[i];return `<button class="dx-t${i+1===dxG?' on':''}" data-dxg="${i+1}"${i+1===dxG?' aria-current="page"':''} style="--p:${(x/y*100).toFixed(1)}%"><b>${r}</b><span class="sc">${x} / ${y}</span><small>${DX_GEN[i][0]} à ${DX_GEN[i].at(-1)}</small><span class="sc">${dxSeal(x,y)}</span><i class="j"></i></button>`}).join('')}</div>
    <div class="dx-in"><div class="dx-bar"><h3>${DX_REG[dxG-1]}<small>${a} / ${b}</small></h3>${[['all','Tous'],['own','Consignés'],['miss','Manquants']].map(([k,l])=>`<button data-dxf="${k}"${k===dxF?' class="on" aria-pressed="true"':''}>${l}</button>`).join('')}<input type="search" placeholder="Nom ou numéro" aria-label="Chercher un Pokémon par nom ou numéro" value="${esc(dxQ)}"></div><div class="dx-g"></div></div></div>`;
  box.querySelector('input').oninput=e=>{dxQ=e.target.value;dxGrid()};
  dxGrid();
  const t=box.querySelector('.dx-t.on'),w=t.parentNode;if(w.scrollWidth>w.clientWidth)w.scrollLeft=t.offsetLeft-w.offsetLeft-(w.clientWidth-t.offsetWidth)/2;
}
$('hubDex').addEventListener('click',e=>{
  const b=e.target.closest('[data-dxg],[data-dxf]');if(!b)return;const d=b.dataset;
  if(d.dxg){if(+d.dxg===dxG&&!dxQ)return;dxG=+d.dxg;dxQ='';noise('lowpass',420,.2,.16);const [x,y]=[DX_GEN[dxG-1].filter(dxHas).length,DX_GEN[dxG-1].filter(n=>DX_CARDS[n]).length],l=pickLine(HERMINE.DEX[x>=y?'plein':x?'tiroir':'vide']);say(l[0],'',l[1])}
  else dxF=d.dxf;
  dxDraw();const f=$('hubDex').querySelector(d.dxg?`[data-dxg="${d.dxg}"]`:`[data-dxf=${d.dxf}]`);if(f)f.focus({preventScroll:true});
});
/* ---- la fiche d'un Pokémon : portrait, lignée, toutes ses cartes, ou les extensions où le chercher ---- */
function dxFile(n){
  let lb=$('dexLB'),pick=null;const back=document.activeElement;if(lb)lb.remove();
  lb=document.createElement('div');lb.id='dexLB';document.body.appendChild(lb);document.body.style.overflow='hidden';
  const close=()=>{lb.remove();document.body.style.overflow='';document.removeEventListener('keydown',key,true);if($('hubDex').querySelector('.dx')&&hubPage==='dex')dxGrid();const b=$('hubDex').querySelector(`[data-dx="${n}"]`)||back;if(b&&b.isConnected)b.focus({preventScroll:true})};
  const go=d=>{const L=dxList().filter(x=>DX_CARDS[x]),i=L.indexOf(n);if(L.length>1)show(L[((i<0?0:i+d)+L.length)%L.length])};
  const where=k=>{close();enterGame('pk',()=>{if(sel.value!==k){sel.value=k;sel.dispatchEvent(new Event('change'))}})};
  function key(e){
    if(!$('lb').classList.contains('hidden')||$('gradeLB')||$('wishLB'))return;
    if(e.key==='Escape')close();else if(e.key==='ArrowLeft')go(-1);else if(e.key==='ArrowRight')go(1);
    else if(e.key==='Tab'){const f=[...lb.querySelectorAll('button:not(:disabled),[tabindex="0"]')],i=f.indexOf(document.activeElement);f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}
    else return;
    e.preventDefault();e.stopPropagation();
  }
  function show(m,keep){
    if(m!==n)pick=null;n=m;
    const d=DEX[n-1],all=DX_CARDS[n],own=dxOwn(n),has=own.length>0,c=has&&(own.find(x=>x.id===pick)||dxFace(n)),St=dxLine(n),fam=St.flat(),day=HUB.dx.n[n];
    const okL=fam.filter(x=>DX_CARDS[x]),done=okL.length>1&&okL.every(dxHas),T=GAMES.pk.SETS;
    const say0=jrPick('dex'+n+(has?1:0),HERMINE.DEX[!has?'avis':done?'lignee':own.length===all.length?'tout':'fiche']);
    const sets=Object.keys(T).map(k=>[k,all.filter(x=>x.set===k).length,setOpen('pk',k)]).filter(x=>x[1]).sort((x,y)=>y[2]-x[2]);
    lb.innerHTML=`<div class="dxf" role="dialog" aria-modal="true" aria-label="${has?esc(d[0]):dxId(n)}"><div class="dxf-n"><button data-go="-1" aria-label="Fiche précédente">‹</button><button data-go="1" aria-label="Fiche suivante">›</button><button data-x>Fermer</button></div>
      <div class="dxf-h"><div class="dxf-v">${has?`<div class="ph"></div><div class="ac"><button data-big>Voir en grand</button>${dxFace(n)!==c?'<button data-por>En faire le portrait</button>':''}</div>`:`<div class="dxf-m">${dxShape(n)}</div>`}</div>
      <div><div class="no">${dxId(n)} · ${DX_REG[d[2]-1]}</div><h2>${has?esc(d[0]):'Pas encore consigné'}</h2><div class="dxf-g">${esc(d[1])}</div><div class="dxf-ty">${d[3].map(t=>`<span style="--c:${DX_TY[t][1]}">${DX_TY[t][0]}</span>`).join('')}</div>
        <p class="dxf-i">${has?`<b>${own.length}</b> / ${dxPl(all.length,'carte','cartes')} dans ta collection<br>${day?'Consigné le '+jrFmt(day*864e5+432e5,{day:'numeric',month:'long',year:'numeric'}):'Consigné avant l’ouverture de ce registre'}`:`${dxPl(all.length,'carte connue','cartes connues')}, dans ${dxPl(sets.length,'extension','extensions')}`}</p><p class="dxf-say">${esc(say0)}</p></div></div>
      ${fam.length>1?`<h3>Lignée d'évolution</h3><div class="dxf-l">${St.map(L=>`<div class="stade">${L.map(x=>`<button class="dxf-e${dxHas(x)?'':' mq'}${x===n?' on':''}" data-e="${x}"${DX_CARDS[x]?'':' disabled'}${dxHas(x)?'':` aria-label="${dxId(x)}, pas encore consigné"`}><span class="dx-im"${dxHas(x)?` data-dxi="${x}"`:''}>${dxHas(x)?'':dxShape(x)}</span><span class="t">${dxHas(x)?esc(DEX[x-1][0]):dxId(x)}</span></button>`).join('')}</div>`).join('<span class="fl" aria-hidden="true">›</span>')}${done?'<span class="ok">Lignée complète</span>':''}</div>`:''}
      ${has?'<h3>Toutes ses cartes</h3><div class="dxf-c"></div>':`<h3>Où le chercher</h3><div class="dxf-w">${sets.map(([k,q,o])=>`<button data-w="${k}"><span>${o?'':'🔒 '}${esc(T[k].name)}</span><small>${dxPl(q,'carte','cartes')}</small></button>`).join('')}</div>`}</div>`;
    const q=s=>lb.querySelector(s);
    lb.querySelectorAll('[data-dxi]').forEach(b=>dxImg(b,dxFace(+b.dataset.dxi)));
    lb.querySelectorAll('[data-e]').forEach(b=>b.onclick=()=>+b.dataset.e!==n&&show(+b.dataset.e));
    lb.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>go(+b.dataset.go));
    lb.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>where(b.dataset.w));
    q('[data-x]').onclick=close;
    if(has){
      const big=()=>openLB(own,own.indexOf(c),[],false),el=cardEl(c,bestVariantOf(c.id));el.classList.add('flipped');el.onclick=big;q('.ph').appendChild(el);q('[data-big]').onclick=big;
      const p=q('[data-por]');if(p)p.onclick=()=>{HUB.dx.p[n]=c.id;saveHub();toast('Portrait changé');show(n,1)};
      const g=q('.dxf-c');all.slice().sort((x,y)=>isOwnedBase(y.id)-isOwnedBase(x.id)).forEach(x=>{
        const o=isOwnedBase(x.id),f=document.createElement('figure'),k=cardEl(x,o?bestVariantOf(x.id):null);k.classList.add('flipped');if(!o)k.classList.add('missing');if(x===c)f.className='sel';
        k.tabIndex=0;k.setAttribute('role','button');k.setAttribute('aria-label',`${x.nm}, ${T[x.set].name}${o?'':', manquante'}`);
        k.onclick=()=>{if(o){pick=x.id;show(n,1);lb.scrollTo({top:0,behavior:CALM()?'auto':'smooth'})}else openLB([x],0,[],true)};k.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();k.onclick()}};
        f.append(k);f.insertAdjacentHTML('beforeend',`<figcaption>${esc(T[x.set].pk.short)}<br>${G.rarLabel(x)}</figcaption>`);g.appendChild(f)});
    }
    if(!keep)lb.scrollTop=0;const f=q(has?'[data-big]':'[data-x]');f.focus({preventScroll:true});
  }
  lb.onclick=e=>{if(e.target===lb)close()};document.addEventListener('keydown',key,true);
  show(n);sndPage();
}
