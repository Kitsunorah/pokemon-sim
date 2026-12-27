/* ---------- les trésors de l'hermine : sleeves et médaillier ----------
   build.py place ce fichier dans le moteur, juste avant les jauges de l'accueil. DATA.tresors vient de tresors.json (images faites par outils/gen_tresors.py) :
   sleeves = [id, nom, extension liée ou '', famille], pieces = [id, nom, bloc].
   Une sleeve liée à une extension est offerte quand TR_PART des cartes de l'extension sont réunies ; toutes s'achètent.
   HUB.tr = {sl: {sleeve: date}, eq: sleeve portée ou '', pc: {pièce: date}, co: pièce lancée, j: jour du dernier lancer, f: lancers perdus de suite, b: boosters depuis la dernière pièce, vu: 1 après la première visite}. */
const TR=DATA.tresors,TR_SL=Object.fromEntries(TR.sleeves.map(s=>[s[0],s])),TR_PC=Object.fromEntries(TR.pieces.map(p=>[p[0],p]));
const TR_PART=.3,TR_PRIX={ext:800,centre:1200,pocket:1500},TR_BOOST=30,TR_GAIN=50,TR_LOT=25,TR_DOUBLE=150;   // part des cartes, prix, boosters par pièce glissée, gains du lancer
const trState=()=>{const t=HUB.tr=HUB.tr||{};t.sl=t.sl||{};t.pc=t.pc||{};if(!TR_SL[t.eq]||!t.sl[t.eq])t.eq='';if(!Object.keys(t.pc).length)t.pc[TR.depart]=Date.now();if(!t.pc[t.co])t.co=TR.depart in t.pc?TR.depart:Object.keys(t.pc)[0];t.b=+t.b||0;t.f=+t.f||0;return t};
const trImg=(d,id)=>`images/${d}/${id}.webp`,trPrix=s=>TR_PRIX[s[2]?'ext':s[3]];
const trBack=()=>{const e=HUB&&HUB.tr&&HUB.tr.eq;return e&&TR_SL[e]?trImg('sleeves',e):''};               // dos des cartes : appelé par backHtml
const trPart=k=>{const s=GAMES.pk.SETS[k];return s?s.ids.filter(isOwnedBase).length/s.ids.length:0};
const trReady=()=>!!(HUB&&HUB.pact)&&trState().j!==todayStr();
const trSay=k=>{const l=pickLine(HERMINE.TR[k]);if(document.body.dataset.view==='hub'&&hubPage==='tr')say(l[0],'',l[1])};
function trSync(quiet){                                  // sleeves méritées par la collection
  const t=trState(),N=TR.sleeves.filter(s=>s[2]&&!t.sl[s[0]]&&trPart(s[2])>=TR_PART);if(!N.length)return;
  N.forEach(s=>t.sl[s[0]]=Date.now());saveHub();
  if(!quiet)toast(N.length>1?`${N.length} sleeves offertes : va voir les Trésors`:`Sleeve offerte : ${N[0][1]}`);
}
function trCoin(){                                       // une pièce qui manque au médaillier, ou rien s'il est plein
  const t=trState(),L=TR.pieces.filter(p=>!t.pc[p[0]]);if(!L.length)return null;
  const p=pickLine(L);t.pc[p[0]]=Date.now();return p;
}
function trPackDone(){                                   // un booster est fini : sleeves méritées, et une pièce glissée tous les TR_BOOST boosters
  const t=trState();trSync();prPackDone();
  if(++t.b>=TR_BOOST){t.b=0;const p=trCoin();if(p){setTimeout(()=>{toast(`Une pièce est tombée du booster : ${p[1]}`);beep([1319,1760,2093],.09,.06)},900)}}
  saveHub();
}
function trWear(id){
  const t=trState();t.eq=id;saveHub();
  if(id&&lsGet(BACK_KEY)&&lsGet(BACK_KEY)!=='auto'){lsSet(BACK_KEY,'auto');applyLook()}                     // un dos choisi dans les Options cacherait la sleeve
  if(!queue.length)resetStage();
}
/* ---- la page ---- */
let trTab='sl',trF='all',trHi=null,trSel='',trBusy=false;
function trOpen(){trSync(true);trHi=pickLine(HERMINE.TR.hi);trSel='';if(!trState().vu){HUB.tr.vu=1;saveHub()}}
const trFam=s=>s[2]?GAMES.pk.blocs.find(([,ks])=>ks.includes(s[2]))[0]:s[3]==='pocket'?'Pokémon TCG Pocket':'Pokémon Center';
function trSleeve(s){
  const t=trState(),own=!!t.sl[s[0]],on=t.eq===s[0],pr=trPrix(s),p=s[2]?Math.min(1,trPart(s[2])/TR_PART):0,ext=s[2]?GAMES.pk.SETS[s[2]].name.replace(/ \([^)]*\)$/,''):'';
  return `<article class="tr-s${own?' own':''}${on?' on':''}"><span class="im"><img src="${trImg('sleeves',s[0])}" alt="" loading="lazy" decoding="async">${on?'<b class="tag">Portée</b>':''}</span><h4>${esc(s[1])}</h4>
    <p>${ext?esc(ext):esc(trFam(s))}</p>${own?`<button data-trw="${on?'':s[0]}" class="${on?'':'gold'}">${on?'Retirer':'Porter'}</button>`:
    `${s[2]?`<i class="j" style="--p:${(p*100).toFixed(0)}%" role="img" aria-label="${Math.floor(p*100)} % du chemin vers la sleeve offerte"></i><small>${Math.floor(trPart(s[2])*100)} % sur ${TR_PART*100} % requis</small>`:''}<button data-trb="${s[0]}"${HUB.coins<pr?' disabled':''}>${pr.toLocaleString('fr-FR')} 🪙</button>`}</article>`;
}
function trSleevesHtml(){
  const t=trState(),fam=[...new Set(TR.sleeves.map(trFam))],ok=s=>trF==='all'||!!t.sl[s[0]]===(trF==='own');
  const body=fam.map(f=>{const L=TR.sleeves.filter(s=>trFam(s)===f),V=L.filter(ok);return V.length?`<h3>${esc(f)}<small>${L.filter(s=>t.sl[s[0]]).length} / ${L.length}</small></h3><div class="tr-g">${V.map(trSleeve).join('')}</div>`:''}).join('');
  return `<div class="tr-bar">${[['all','Toutes'],['own','Obtenues'],['miss','Manquantes']].map(([k,l])=>`<button data-trf="${k}"${k===trF?' class="on" aria-pressed="true"':''}>${l}</button>`).join('')}<span>Réunis ${TR_PART*100} % d'une extension et sa sleeve est offerte.</span></div>${body||'<div class="tr-vide">Aucune sleeve ici pour l\'instant.</div>'}`;
}
function trCoinsHtml(){
  const t=trState(),n=Object.keys(t.pc).filter(k=>TR_PC[k]).length,rdy=trReady(),c=TR_PC[t.co],s=TR_PC[trSel];
  return `<div class="tr-jeu" id="trPf"><div class="tr-scene"><div class="tr-coin" id="trCoin"><img src="${trImg('pieces',c[0])}" alt="Face : ${esc(c[1])}"><img class="p" src="${trImg('pieces','pile')}" alt=""></div><i class="om"></i></div>
    <div><h3>Pile ou face du jour</h3><p id="trMsg" aria-live="polite">${rdy?`Gagné : une pièce qui te manque et ${TR_GAIN} 🪙. Perdu : ${TR_LOT} 🪙.${t.f>=2?' Cette fois, la pièce est assurée.':''}`:'Le lancer du jour est fait. Le prochain est pour demain.'}</p>
    <div class="ac"><button class="gold" data-trp="0"${rdy?'':' disabled'}>Face</button><button class="gold" data-trp="1"${rdy?'':' disabled'}>Pile</button></div>
    <small>Pièce lancée : ${esc(c[1])}. Une pièce se glisse aussi dans un booster sur ${TR_BOOST} (dans ${TR_BOOST-t.b} booster${TR_BOOST-t.b>1?'s':''}).</small></div></div>
    <div class="tr-med"><h3>Le médaillier<small>${n} / ${TR.pieces.length}</small></h3>${GAMES.pk.blocs.map(([b])=>{const L=TR.pieces.filter(p=>p[2]===b);return `<div class="tr-pl"><h4>${esc(b)}<small>${L.filter(p=>t.pc[p[0]]).length} / ${L.length}</small></h4><div class="tr-p">${L.map(p=>t.pc[p[0]]?`<button data-trc="${p[0]}" class="${p[0]===trSel?'on':''}" title="${esc(p[1])}" aria-label="${esc(p[1])}"><img src="${trImg('pieces',p[0])}" alt="" loading="lazy" decoding="async"></button>`:'<span class="v" aria-label="Emplacement vide"></span>').join('')}</div></div>`}).join('')}
    ${s?`<div class="tr-fi"><img src="${trImg('pieces',s[0])}" alt=""><div><b>${esc(s[1])}</b><small>${esc(s[2])} · rangée le ${new Date(t.pc[s[0]]).toLocaleDateString('fr-FR')}</small>${s[0]===t.co?'<small>C\'est la pièce que l’hermine lance.</small>':`<button data-trl="${s[0]}">La confier pour le lancer</button>`}</div></div>`:''}</div>`;
}
function trDraw(){
  if(trBusy)return;trSync(true);const t=trState(),box=$('hubTr');
  box.innerHTML=`<div class="tr"><div class="tr-top"><h2>Trésors</h2>${[['sl',`Sleeves · ${Object.keys(t.sl).filter(k=>TR_SL[k]).length} / ${TR.sleeves.length}`],['pc',`Médaillier · ${Object.keys(t.pc).filter(k=>TR_PC[k]).length} / ${TR.pieces.length}`],['pr',`Promos · ${PR_BL.reduce((a,b)=>a+prGot(b),0)} / ${PR_BL.reduce((a,b)=>a+GAMES.pk.SETS[b.k].ids.length,0)}`],['et','Coffrets']].map(([k,l])=>`<button data-trt="${k}"${k===trTab?' class="on" aria-current="page"':''}>${l}</button>`).join('')}</div>${({sl:trSleevesHtml,pc:trCoinsHtml,pr:prHtml,et:etHtml})[trTab]()}</div>`;prAfter(box);
}
function trFlip(ch){                                     // le résultat est tiré et enregistré avant l'animation : recharger la page n'y change rien
  if(trBusy||!trReady())return;
  const t=trState(),plein=TR.pieces.every(p=>t.pc[p[0]]),win=t.f>=2||Math.random()<.5,side=win?ch:1-ch;
  let p=null,gain=TR_LOT;t.j=todayStr();
  if(win){p=trCoin();gain=p?TR_GAIN:TR_DOUBLE;t.f=0}else if(!plein)t.f++;
  HUB.coins+=gain;saveHub();if(S)updCoins();renderNotif();
  const el=$('trCoin'),fin=()=>{
    trBusy=false;const on=hubPage==='tr'&&trTab==='pc'&&document.body.dataset.view==='hub';
    toast(p?`Pièce gagnée : ${p[1]}`:`${side?'Pile':'Face'} : +${gain} 🪙`);if(!on)return;
    if(p)trSel=p[0];trDraw();$('trMsg').innerHTML=`<b>${side?'Pile' :'Face'} !</b> ${p?`${esc(p[1])} rejoint le médaillier, avec ${gain} 🪙.`:`Voilà ${gain} 🪙.`}`;
    if(p){const b=$('hubTr').querySelector(`[data-trc="${p[0]}"]`);if(b)b.classList.add('neuf')}
    trSay(plein?'plein':win?'gagne':'perdu');beep(win?[784,1047,1319]:[330,262],.12,.07);
  };
  trBusy=true;$('hubTr').querySelectorAll('[data-trp]').forEach(b=>b.disabled=true);$('trMsg').textContent='La pièce tourne…';
  if(CALM()||!el){fin();return}
  beep([2093,2637],.05,.05);const a=1800+(side?180:0);
  el.animate([{transform:'translateY(0) rotateX(0)'},{transform:`translateY(-120px) scale(1.12) rotateX(${a*.55}deg)`,offset:.45,easing:'ease-in'},{transform:`translateY(0) rotateX(${a}deg)`,offset:.86},{transform:`translateY(-9px) rotateX(${a}deg)`,offset:.93},{transform:`translateY(0) rotateX(${a}deg)`}],{duration:1700,easing:'ease-out',fill:'forwards'});
  setTimeout(()=>noise('bandpass',2600,.07,.2,0,3),1460);setTimeout(fin,2300);
}
$('hubTr').addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b||trBusy)return;const d=b.dataset,t=trState();let foc='';
  if(d.trt){trTab=d.trt;foc=`[data-trt=${trTab}]`}
  else if(d.trf){trF=d.trf;foc=`[data-trf=${trF}]`}
  else if(d.trw!==undefined){const old=t.eq;trWear(d.trw);noise('bandpass',1700,.2,.12);if(d.trw)trSay('porte');foc=`[data-trw="${d.trw?'':old}"]`}
  else if(d.trb){
    const s=TR_SL[d.trb],pr=trPrix(s);if(t.sl[s[0]])return;if(HUB.coins<pr){toast(`Il te manque ${(pr-HUB.coins).toLocaleString('fr-FR')} 🪙`);return}
    if(!b.dataset.sur){b.dataset.sur=1;b.textContent=`Confirmer ${pr.toLocaleString('fr-FR')} 🪙`;b.classList.add('gold');setTimeout(()=>{if(b.isConnected){delete b.dataset.sur;b.textContent=`${pr.toLocaleString('fr-FR')} 🪙`;b.classList.remove('gold')}},4000);return}
    HUB.coins-=pr;t.sl[s[0]]=Date.now();saveHub();if(S)updCoins();beep([659,880,1109]);toast(`Sleeve achetée : ${s[1]}`);trSay('achat');foc=`[data-trw="${s[0]}"]`;
  }else if(Object.keys(PR_CLICK).some(k=>d[k]!==undefined)){foc=PR_CLICK[Object.keys(PR_CLICK).find(k=>d[k]!==undefined)](Object.values(d)[0]);if(foc===null)return
  }else if(d.trp!==undefined){trFlip(+d.trp);return}
  else if(d.trc){trSel=trSel===d.trc?'':d.trc;foc=`[data-trc="${d.trc}"]`;noise('bandpass',2400,.05,.14,0,3)}
  else if(d.trl){t.co=d.trl;saveHub();foc=`[data-trc="${d.trl}"]`}
  else return;
  trDraw();const f=foc&&$('hubTr').querySelector(foc);if(f)f.focus({preventScroll:true});
});
