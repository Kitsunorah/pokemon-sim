/* ---------- les promos et les Coffrets Dresseur d'Élite ----------
   build.py place ce fichier juste après tresors.js, dont il ajoute deux onglets. DATA.coffrets = [extension, photo, boosters, promo ou ''] (outils/gen_promos.py) ;
   les promos sont des extensions « hors booster » de pk.json, une par bloc (PR-EB, PR-EV, PR-ME) : collection, classeur et Pokédex les connaissent.
   Tiroir : scellé jusqu'à ses trois conditions (prSeals). Ensuite, chaque mission accomplie dans le bloc donne un pli, qui contient une promo jamais obtenue :
   une lignée réunie en cartes de boosters du bloc (la promo est de cette famille s'il en reste une), ou un quart de plus d'une extension.
   HUB.pr = {o: {tiroir: date d'ouverture}, c: {mission: promo reçue, ou 1}} ; HUB.et = {n: {extension: coffrets achetés}, run: coffret posé sur le tapis {k, n}}.
   Tout est enregistré avant l'animation : recharger la page ne fait rien perdre et ne rejoue rien. */
const PR_BL=GAMES.pk.blocs.map(([nm,ks])=>{const k=ks.find(x=>GAMES.pk.SETS[x].pk.promo),ext=ks.filter(x=>x!==k),in_=new Set(ext),by={};
  Object.keys(DX_CARDS).forEach(n=>{const L=DX_CARDS[n].filter(c=>in_.has(c.set));if(L.length)by[n]=L});
  const lin=DEX.map((d,i)=>i+1).filter(n=>!DEX[n-1][4]&&DX_KIDS[n]).map(n=>[n,dxLine(n).flat().filter(x=>by[x])]).filter(([,L])=>L.length>1);
  return {k,nm,ext,by,lin}});
const PR_B=Object.fromEntries(PR_BL.map(b=>[b.k,b])),PR_PLEIN=150,PR_SEAL=[3,60,5];                       // pièces d'un pli quand le tiroir est complet ; conditions des trois sceaux
const prState=()=>{const p=HUB.pr=HUB.pr||{};p.o=p.o||{};p.c=p.c||{};return p};
const prHas=(b,n)=>b.by[n].some(c=>isOwnedBase(c.id)),prGot=b=>GAMES.pk.SETS[b.k].ids.filter(isOwnedBase).length;
const prLinOk=b=>b.lin.filter(([,L])=>L.every(n=>prHas(b,n)));
function prSeals(b){
  const own=b.ext.flatMap(k=>GAMES.pk.SETS[k].ids).filter(isOwnedBase);
  return [[prLinOk(b).length,PR_SEAL[0],"lignées d'évolution complètes"],[own.length,PR_SEAL[1],'cartes différentes du bloc'],[own.filter(i=>['rr','top'].includes(GAMES.pk.CARD[i].t)).length,PR_SEAL[2],'cartes très rares ou ultimes']];
}
function prReady(b){                                      // missions accomplies dont le pli n'est pas encore ouvert
  const c=prState().c,L=prLinOk(b).map(([r])=>({id:`${b.k}:l${r}`,r,txt:`Lignée de ${DEX[r-1][0]}`}));
  b.ext.forEach(k=>{const q=Math.floor(trPart(k)*4+1e-9);for(let i=1;i<=q;i++)L.push({id:`${b.k}:${k}:${i}`,txt:`${GAMES.pk.SETS[k].pk.short}, ${i<4?i*25+' %':'extension complète'}`})});
  return L.filter(m=>!c[m.id]);
}
let prN=0,prD='';                                         // plis en attente et tiroirs descellés, tenus à jour par prCount : claimables les lit toutes les 2 secondes
function prCount(){prN=0;prD='';PR_BL.forEach(b=>{if(prState().o[b.k])prN+=prReady(b).length;else if(prSeals(b).every(([x,y])=>x>=y))prD+=b.k})}
function prPackDone(){                                    // un booster est fini : dit seulement ce que ce booster vient de changer
  const n=prN,d=prD;prCount();
  if(prN>n)setTimeout(()=>toast(prN-n>1?`${prN-n} missions d'archiviste accomplies : des plis t'attendent`:"Mission d'archiviste accomplie : un pli t'attend"),2200);
  if(prD.length>d.length)setTimeout(()=>toast('Un tiroir de promos est descellé : va voir les Trésors'),2200);
}
function prPick(b,fam){                                   // une promo jamais obtenue, de la famille demandée s'il en reste une
  const L=GAMES.pk.SETS[b.k].ids.map(i=>GAMES.pk.CARD[i]).filter(c=>!isOwnedBase(c.id)),F=fam?L.filter(c=>dxNums(c).some(n=>fam.includes(n))):[];
  return F.length?rnd(F):L.length?rnd(L):null;
}
function prGrant(c){const neuf=grantCard(c,null).newBase;if(chaseGet(c.id))chaseHit(c,'promo');HUB.lastPromo={g:'pk',id:c.id,at:Date.now()};save();dxSync();checkAch();updStats();return neuf}
function prShut(lb,key){lb.remove();document.body.style.overflow='';document.removeEventListener('keydown',key,true)}
function prKeys(lb,close){                                // Échap et tabulation d'une fenêtre ; renvoie la fonction de fermeture
  const key=e=>{
    if(!$('lb').classList.contains('hidden'))return;
    if(e.key==='Escape')shut();
    else if(e.key==='Tab'){const f=[...lb.querySelectorAll('button:not(:disabled)')],i=f.indexOf(document.activeElement);if(f.length)f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}
    else if(['ArrowLeft','ArrowRight',' ','Enter'].includes(e.key)){e.stopPropagation();return}
    else return;
    e.preventDefault();e.stopPropagation();
  },shut=()=>{prShut(lb,key);close()};
  document.addEventListener('keydown',key,true);document.body.style.overflow='hidden';return shut;
}
/* ---- un pli : cire, rabat, puis la promo ---- */
function prOpenPli(b){
  let lb=$('prLB');if(lb)return;lb=document.createElement('div');lb.id='prLB';lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Pli scellé');document.body.appendChild(lb);
  const shut=prKeys(lb,()=>{prCount();renderNotif();trDraw();const f=$('hubTr').querySelector('[data-pli]')||$('hubTr').querySelector('.pr-dr.on');if(f)f.focus({preventScroll:true})});
  const next=()=>{
    const m=prReady(b)[0];if(!m){shut();return}
    let busy=false;const n=prReady(b).length;
    lb.innerHTML=`<div class="pli-t">${esc(m.txt)}</div><div class="pli"><i class="dos"></i><div class="pc"></div><i class="corps"></i><i class="rabat"></i><button class="cire" aria-label="Briser le sceau"><b></b><b></b></button></div><div class="pli-m" aria-live="polite">${COARSE?'Touche':'Clique sur'} le sceau pour ouvrir le pli</div><div class="pli-a"><button data-x>Plus tard</button></div>`;
    lb.querySelector('[data-x]').onclick=shut;const s=lb.querySelector('.cire');s.focus({preventScroll:true});
    s.onclick=()=>{
      if(busy)return;busy=true;const c=prPick(b,m.r&&dxLine(m.r).flat());
      prState().c[m.id]=c?c.id:1;if(!c)HUB.coins+=PR_PLEIN;saveHub();if(c)prGrant(c);else updCoins();
      const box=lb.querySelector('.pc'),el=c&&cardEl(c);if(el){el.querySelectorAll('.front img').forEach(i=>i.loading='eager');box.appendChild(el)}else box.innerHTML=`<div class="pli-p">+${PR_PLEIN} 🪙</div>`;
      lb.querySelector('.pli').classList.add('casse');lb.querySelector('.pli-m').textContent='';lb.querySelector('.pli-a').innerHTML='';sndSeal();haptic('charge');
      const calm=CALM(),at=(ms,f)=>setTimeout(()=>{if(lb.isConnected)f()},calm?0:ms),fin=()=>{
        if(c){el.classList.add('flipped');beep(SND[c.t]||SND.r);el.onclick=()=>openLB([c],0,[],false)}else beep([784,1047,1319]);
        const r=n-1;lb.querySelector('.pli-m').innerHTML=c?`<b>${esc(c.nm)}</b><span>${esc(c.id)} · ${prGot(b)} / ${GAMES.pk.SETS[b.k].ids.length} dans le tiroir</span>`:'<b>Le tiroir est déjà complet</b><span>Le pli contenait des pièces.</span>';
        lb.querySelector('.pli-a').innerHTML=`${r?`<button class="gold" data-n>Pli suivant (${r})</button>`:''}<button data-x>Ranger</button>`;
        const g=lb.querySelector('[data-n]');if(g)g.onclick=next;lb.querySelector('[data-x]').onclick=shut;(g||lb.querySelector('[data-x]')).focus({preventScroll:true});
      };
      at(420,()=>{lb.querySelector('.pli').classList.add('ouvert');sndPage()});at(900,()=>{lb.querySelector('.pli').classList.add('sorti');sndSlide(.3)});at(1900,fin);
    };
  };
  next();
}
/* ---- l'onglet des tiroirs ---- */
let prK='',prF='all';
const prSealHtml=ok=>`<i class="sc${ok?' ko':''}"></i>`;
function prLineHtml(b,[r,L]){
  return `<button class="pr-l" data-prd="${L.find(n=>!prHas(b,n))||r}"><b>${L.map(n=>`<span class="dx-im"${prHas(b,n)?` data-pri="${n}"`:''}>${prHas(b,n)?'':dxShape(n)}</span>`).join('')}</b><small>${L.filter(n=>prHas(b,n)).length} / ${L.length}</small></button>`;
}
function prHtml(){
  prCount();const o=prState().o;if(!PR_B[prK])prK=(PR_BL.find(b=>prD.includes(b.k)||o[b.k]&&prReady(b).length)||PR_BL.find(b=>o[b.k])||PR_BL.map(b=>[b,prSeals(b).reduce((a,[x,y])=>a+Math.min(1,x/y),0)]).sort((x,y)=>y[1]-x[1])[0][0]).k;
  const b=PR_B[prK],ids=GAMES.pk.SETS[b.k].ids,S0=prSeals(b),all=S0.every(([x,y])=>x>=y);
  const face=PR_BL.map(x=>{const T=prSeals(x),op=!!o[x.k],n=op?prReady(x).length:0;return `<button class="pr-dr${x===b?' on':''}${op?' op':''}" data-prk="${x.k}"${x===b?' aria-current="page"':''}><span class="et"><b>${esc(x.nm)}</b><small>${prGot(x)} / ${GAMES.pk.SETS[x.k].ids.length} promos</small></span><i class="po"></i><span class="ci">${op?(n?`<em>${n} pli${n>1?'s':''}</em>`:'<small>Ouvert</small>'):T.map(([p,q])=>prSealHtml(p>=q)).join('')+`<span class="lu">${T.filter(([p,q])=>p>=q).length} sceaux brisés sur 3</span>`}</span></button>`}).join('');
  let body;
  if(!o[b.k])body=`<div class="pr-in"><h3>Tiroir scellé</h3><p>Trois sceaux de cire. Chacun se brise quand sa condition est remplie, avec les cartes de boosters du bloc ${esc(b.nm)}.</p>
    <ul class="pr-c">${S0.map(([x,y,t])=>`<li class="${x>=y?'ok':''}">${prSealHtml(x>=y)}<div><b>${Math.min(x,y)} / ${y}</b> ${t}<i class="j" style="--p:${Math.min(100,x/y*100).toFixed(0)}%"></i></div></li>`).join('')}</ul>${all?`<button class="gold" data-pro="${b.k}">Ouvrir le tiroir</button>`:''}</div>`;
  else{
    const rdy=prReady(b),c=prState().c,near=b.lin.map(l=>[l,l[1].filter(n=>!prHas(b,n)).length]).filter(([l,m])=>m&&m<l[1].length).sort((x,y)=>x[1]-y[1]||y[0][1].length-x[0][1].length).slice(0,6).map(x=>x[0]);
    const ex=b.ext.map(k=>[k,trPart(k)]).filter(([,p])=>p>0&&p<1).map(([k,p])=>{const s=Math.floor(p*4+1e-9)+1,T=GAMES.pk.SETS[k].ids.length;return [k,p,s,Math.ceil(T*s/4-1e-9)-Math.round(p*T)]}).sort((x,y)=>x[3]-y[3]).slice(0,4);
    const V=ids.map(i=>GAMES.pk.CARD[i]).filter(x=>prF==='all'||isOwnedBase(x.id)===(prF==='own'));
    body=`<div class="pr-in"><div class="pr-pl" id="prPl"><i class="mini"></i><div><b>${rdy.length?`${rdy.length} pli${rdy.length>1?'s':''} à ouvrir`:'Aucun pli pour le moment'}</b><small>${rdy.length?`Chaque pli contient une promo que tu n'as pas.`:'Accomplis une mission ci-dessous pour en recevoir un.'}</small></div>${rdy.length?`<button class="gold" data-pli="${b.k}">Ouvrir un pli</button>`:''}</div>
      <h3>Missions d'archiviste<small>${Object.keys(c).filter(x=>x.startsWith(b.k+':')).length} plis ouverts</small></h3><p>Réunis une lignée avec les boosters du bloc : le pli contient une promo de la famille, s'il en reste une. Chaque quart d'une extension en donne un aussi.</p>
      ${near.length?`<div class="pr-ls">${near.map(l=>prLineHtml(b,l)).join('')}</div>`:''}${ex.length?`<ul class="pr-e">${ex.map(([k,p,s,m])=>`<li><b>${esc(GAMES.pk.SETS[k].pk.short)}</b><small>encore ${m} carte${m>1?'s':''} pour atteindre ${s*25} %</small><i class="j" style="--p:${(p*100).toFixed(0)}%"></i></li>`).join('')}</ul>`:''}
      <h3>Dans le tiroir<small>${prGot(b)} / ${ids.length}</small></h3><div class="tr-bar">${[['all','Toutes'],['own','Obtenues'],['miss','Manquantes']].map(([k,l])=>`<button data-prf="${k}"${k===prF?' class="on" aria-pressed="true"':''}>${l}</button>`).join('')}</div>
      <div class="pr-g">${V.map(x=>isOwnedBase(x.id)?`<button data-prc="${esc(x.id)}" title="${esc(x.nm)}"><small>${esc(x.id)}</small><b>${esc(x.nm)}</b></button>`:`<span class="v"><small>${esc(x.id)}</small></span>`).join('')||'<div class="tr-vide">Aucune promo ici pour l\'instant.</div>'}</div></div>`;
  }
  return `<div class="pr-cab">${face}</div>${body}`;
}
function prAfter(box){                                    // images posées une fois la page écrite
  const b=PR_B[prK];if(trTab!=='pr'||!b)return;
  box.querySelectorAll('[data-pri]').forEach(s=>dxImg(s,b.by[s.dataset.pri].filter(c=>isOwnedBase(c.id)).sort((x,y)=>dxScore(y)-dxScore(x))[0]));
  box.querySelectorAll('[data-prc]').forEach(s=>{const c=GAMES.pk.CARD[s.dataset.prc],i=document.createElement('img');i.alt='';i.loading='lazy';i.decoding='async';i.referrerPolicy='no-referrer';s.prepend(i);loadImg(i,c,()=>i.remove())});
}
/* ---- les Coffrets Dresseur d'Élite ---- (ET et etRun servent au moteur dès le démarrage, avant ce fichier : d'où var et function) */
var ET=Object.fromEntries(DATA.coffrets.map(([k,i,n,p])=>[k,{k,i,n,p,sl:TR.sleeves.find(s=>s[2]===k)}]));
const ET_PLUS=600,ET_BIS=200;                             // en plus du prix des boosters : premier coffret (sleeve et promo), puis les suivants
const etState=()=>{const e=HUB.et=HUB.et||{};e.n=e.n||{};return e};
const etPrix=e=>GAMES.pk.cfg.packCost*e.n+(trState().sl[e.sl[0]]?ET_BIS:ET_PLUS),etImg=e=>`images/coffrets/${e.i}.webp`,etNom=e=>GAMES.pk.SETS[e.k].pk.short;
const etBloc=k=>PR_BL.find(b=>b.ext.includes(k));
const etPrizes=()=>HUB.prizes.filter(p=>p.et);
function etHtml(){
  const N=etState().n,L=etPrizes();
  return `<div class="tr-bar"><span>Des boosters, la sleeve de l'extension et une promo, dans une seule boîte.</span></div>${L.length?`<div class="et-w">${L.map(p=>`<div><img src="${etImg(ET[p.k])}" alt=""><span><b>${esc(etNom(ET[p.k]))}</b><small>${p.n} boosters t'attendent</small></span><button class="gold" data-etp="${HUB.prizes.indexOf(p)}">Ouvrir</button></div>`).join('')}</div>`:''}${PR_BL.map(b=>{const E=b.ext.map(k=>ET[k]).filter(Boolean);return `<h3>${esc(b.nm)}<small>${E.filter(e=>N[e.k]).length} / ${E.length}</small></h3><div class="et-g">${E.map(e=>{const op=setOpen('pk',e.k);return `<button class="et-b${op?'':' lk'}" data-et="${e.k}"><img src="${etImg(e)}" alt="" loading="lazy" decoding="async"><b>${esc(etNom(e))}</b><small>${e.n} boosters${N[e.k]?` · ouvert ${N[e.k]} fois`:''}</small><span>${op?`${etPrix(e).toLocaleString('fr-FR')} 🪙`:'🔒 Extension verrouillée'}</span></button>`}).join('')}</div>`}).join('')}`;
}
function etOpen(k){                                       // la fiche d'un coffret, puis son ouverture dans la même fenêtre
  const e=ET[k];if(!e||$('etLB'))return;const pr=etPrix(e),op=setOpen('pk',k),c=e.p&&GAMES.pk.CARD[e.p],has=!!trState().sl[e.sl[0]],back=document.activeElement;
  const lb=document.createElement('div');lb.id='etLB';lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label',`Coffret Dresseur d'Élite ${etNom(e)}`);document.body.appendChild(lb);
  const shut=prKeys(lb,()=>{prCount();if(document.body.dataset.view==='hub'){renderNotif();trDraw();const f=$('hubTr').querySelector(`[data-et="${k}"]`);if(f)f.focus({preventScroll:true})}else if(back&&back.isConnected)back.focus({preventScroll:true})});
  lb.innerHTML=`<div class="et-f"><img class="bx" src="${etImg(e)}" alt=""><div><h2>${esc(etNom(e))}</h2><p>Coffret Dresseur d'Élite</p><ul><li><b>${e.n} boosters</b></li><li><b>Sleeve ${esc(e.sl[1])}</b>${has?'<small>déjà dans ta collection, le prix en tient compte</small>':''}</li><li><b>${c?`Promo ${esc(c.nm)}`:'Une promo du bloc'}</b>${c?(isOwnedBase(c.id)?'<small>tu en auras un exemplaire de plus</small>':''):'<small>le vrai coffret n\'en avait pas : celle-ci vient de l’hermine</small>'}</li></ul>
    <div class="ac">${op?`<button class="gold" data-ok${HUB.coins<pr?' disabled':''}>Acheter · ${pr.toLocaleString('fr-FR')} 🪙</button>`:'<button class="gold" data-go>Voir l\'extension</button>'}<button data-x>Fermer</button></div><small class="po">${op?(HUB.coins<pr?`Il te manque ${(pr-HUB.coins).toLocaleString('fr-FR')} 🪙.`:`Il t'en restera ${(HUB.coins-pr).toLocaleString('fr-FR')} 🪙.`):'Débloque d\'abord cette extension pour acheter son coffret.'}</small></div></div>`;
  lb.onclick=x=>{if(x.target===lb&&lb.querySelector('.et-f'))shut()};lb.querySelector('[data-x]').onclick=shut;lb.querySelector('[data-x]').focus({preventScroll:true});
  const go=lb.querySelector('[data-go]');if(go)go.onclick=()=>{shut();enterGame('pk',()=>{sel.value=k;sel.dispatchEvent(new Event('change'))})};
  const ok=lb.querySelector('[data-ok]');if(ok)ok.onclick=()=>{
    if(ok.dataset.fait||HUB.coins<pr)return;ok.dataset.fait=1;
    const b=etBloc(k),card=c||prPick(b)||rnd(GAMES.pk.SETS[b.k].ids.map(i=>GAMES.pk.CARD[i])),prize={g:'pk',k,n:e.n,et:1,label:`Coffret ${etNom(e)} (${e.n} boosters)`};
    HUB.coins-=pr;etState().n[k]=(HUB.et.n[k]||0)+1;if(!has)trState().sl[e.sl[0]]=Date.now();HUB.prizes.push(prize);saveHub();const neuf=prGrant(card);renderNotif();
    beep([659,880,1109]);etScene(lb,e,card,neuf,has,shut,()=>etPlay(prize));
  };
}
function etScene(lb,e,card,neuf,has,shut,play){           // tout est déjà rangé : la scène ne fait que montrer
  const src=packSrc('pk',e.k)||'images/pk-back.webp',nb=Math.min(e.n,10);
  lb.innerHTML=`<div class="et-s"><h2>${esc(etNom(e))}</h2><div class="sc"><div class="ob"><figure class="fa"><img src="${trImg('sleeves',e.sl[0])}" alt=""><figcaption><b>Sleeve ${esc(e.sl[1])}</b><small>${has?'déjà rangée':'nouvelle'}</small></figcaption></figure><figure class="fb"><div class="pc"></div><figcaption>&nbsp;</figcaption></figure><figure class="fc"><div class="ev">${Array.from({length:nb},(_,i)=>`<img src="${esc(src)}" alt="" style="--r:${((i-(nb-1)/2)*7).toFixed(1)}deg">`).join('')}</div><figcaption><b>${e.n} boosters</b><small>à ouvrir sur le tapis</small></figcaption></figure></div><button class="bx" aria-label="Ouvrir le coffret"><img src="${etImg(e)}" alt=""></button></div><div class="pli-m" aria-live="polite">${COARSE?'Touche':'Clique sur'} le coffret pour l'ouvrir</div><div class="pli-a"></div></div>`;
  const q=s=>lb.querySelector(s),el=cardEl(card),bx=q('.bx'),calm=CALM();el.querySelectorAll('.front img').forEach(i=>i.loading='eager');q('.pc').appendChild(el);bx.focus({preventScroll:true});let done=0;
  bx.onclick=()=>{
    if(done)return;done=1;const at=(ms,f)=>setTimeout(()=>{if(lb.isConnected)f()},calm?0:ms);
    q('.et-s').classList.add('sec');q('.pli-m').textContent='';sndSeal();haptic('charge');
    at(520,()=>{q('.et-s').classList.add('ou');flash();sndSlide(.35);beep([392,523,659],.09)});at(1500,()=>{q('.et-s').classList.add('fi')});
    at(2300,()=>{el.classList.add('flipped');beep(SND[card.t]||SND.r);el.onclick=()=>openLB([card],0,[],false);q('.fb figcaption').innerHTML=`<b>${esc(card.nm)}</b><small>${neuf?'nouvelle promo':'un exemplaire de plus'}</small>`;
      q('.pli-a').innerHTML=`<button class="gold" data-go>Ouvrir les ${e.n} boosters</button><button data-x>Les garder pour plus tard</button>`;
      q('[data-x]').onclick=()=>{shut();toast('Tes boosters t\'attendent dans tes lots')};q('[data-go]').onclick=()=>{shut();play()};q('[data-go]').focus({preventScroll:true})});
  };
}
const etBusy=()=>!!(S.pending&&S.pending.packs&&S.pending.packs.length||laid);
function etPlay(p){                                       // les boosters d'un coffret, sur le tapis ; jamais par-dessus une ouverture en cours
  const i=HUB.prizes.indexOf(p);if(i<0)return;
  if(etBusy()){enterGame('pk');toast('Termine d\'abord l\'ouverture en cours : le coffret t\'attend dans tes lots');return}
  HUB.prizes.splice(i,1);etState().run={k:p.k,n:p.n};saveHub();openPrize(p);
}
function etRun(k,n){const r=HUB&&HUB.et&&HUB.et.run;return !!(ET&&ET[k])&&!!(r&&r.k===k&&r.n===n||HUB.prizes.some(p=>p.et&&p.k===k&&p.n===n))}
function etDisp(k,n,o){                                   // à la place de la display : le coffret, avec ses boosters qui dépassent ; mêmes classes, le comptoir s'en sert
  const e=ET[k],src=packSrc('pk',k)||'images/pk-back.webp',w=Math.min(n,o.few||n);
  return `<span class="dsp etb ${o.cls||''}${o.closed?' closed':''}" role="img" aria-label="${esc(`Coffret ${etNom(e)}`)}"><span class="dsp-in">${Array.from({length:w},(_,i)=>`<span class="dsp-p${i<(o.out||0)?' out':''}" style="left:${(13+i*(w>1?58/(w-1):0)).toFixed(1)}%;top:${(2+Math.abs(i-(w-1)/2)*.7).toFixed(1)}%;width:19%;height:38%;transform:rotate(${((i-(w-1)/2)*2.2).toFixed(1)}deg)"><img src="${esc(src)}" alt="" draggable="false"></span>`).join('')}</span><img class="bt" src="${etImg(e)}" alt="" draggable="false"><span class="dsp-pl">${o.pl||`${n} boosters`}</span><span class="dsp-seal"></span></span>`;
}
const PR_CLICK={
  prk:v=>{prK=v;noise('lowpass',420,.2,.16);const b=PR_B[v],l=prState().o[v]?'tiroir':'scelle';trSay(l);return `[data-prk="${v}"]`},
  prf:v=>{prF=v;return `[data-prf=${v}]`},
  pro:v=>{const b=PR_B[v];if(!prSeals(b).every(([x,y])=>x>=y))return '';prState().o[v]=Date.now();saveHub();sndSeal();setTimeout(()=>noise('lowpass',320,.5,.22),160);beep([330,440,554,659,880]);trSay('ouvert');toast(`Tiroir ouvert : ${b.nm}`);return '[data-pli]'},
  prd:v=>{dxFile(+v);return null},pli:v=>{prOpenPli(PR_B[v]);return null},
  prc:v=>{const L=GAMES.pk.SETS[prK].ids.filter(isOwnedBase).map(i=>GAMES.pk.CARD[i]);openLB(L,L.findIndex(c=>c.id===v),[],false);return null},
  et:v=>{etOpen(v);return null},etp:v=>{const p=HUB.prizes[+v];if(p&&p.et)etPlay(p);return null}
};
