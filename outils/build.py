"""Construit le PROTOTYPE de l'appli jumelle Pokémon à partir du template.html de booster-sim (moteur commun), sans toucher à booster-sim.
Usage : python3 outils/build.py DOSSIER_BOOSTER_SIM DOSSIER_SORTIE   (pk.json doit exister : gen_pk.py)
Chaque modification du moteur est un remplacement vérifié : si template.html change à cet endroit, le script s'arrête au lieu de mal faire.
Rien n'est publié. L'hôte est l'hermine : textes dans hermine.js, images de gen_hermine.py et gen_decor.py."""
import json, os, re, shutil, sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(R, 'template.html'), encoding='utf-8').read()


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, f'{t.count(a)} fois au lieu de {n} : {a[:70]}'
    t = t.replace(a, b)


# 1. tirage : poids propres à chaque emplacement (types[].w = probabilité par rareté) et emplacement reverse (types[].rev)
rep("const pickRar=(k,opts)=>{\n    if(opts.length===1)return opts[0];\n    const w=wOpts(k,opts),",
    "const pickRar=(k,opts,sw)=>{\n    if(opts.length===1)return opts[0];\n    const w=wSlot(k,opts,sw),")
rep("  const pickRar=(k,opts,sw)=>{", """  const wSlot=(k,opts,sw)=>{if(!sw)return wOpts(k,opts);const mi=Math.min(...opts.map(r=>TIERS.indexOf(tierKC(r))));return opts.map(r=>(byRar[k+'|'+r]||[]).length?(sw[r]||0)*effM(k,r,mi):0)};
  const REVERSE=new Set(['C','U','R','H']),MOTIF={'Poké Ball':'pokeball','Master Ball':'masterball','Énergie':'energie','Love Ball':'loveball','Copain Ball':'friendball','Rapide Ball':'quickball','Sombre Ball':'duskball','Team Rocket':'rocket','Reverse':'reverse'};      // motifs : fausses raretés, tirées parmi les cartes de d.motifs
  const slotVar=(t,si,r)=>MOTIF[r]||([].concat(t.rev===undefined?[]:t.rev).includes(si)&&REVERSE.has(r)?'reverse':'');
  const pickRar=(k,opts,sw)=>{""")
rep("""    t.slots.forEach(opts=>{
      const pool=byRar[k+'|'+pickRar(k,opts)]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);""", """    t.slots.forEach((opts,si)=>{
      const r=pickRar(k,opts,t.w&&t.w[si]),pool=byRar[k+'|'+r]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);(out.v=out.v||[]).push(slotVar(t,si,r));""")
rep("const items=drawRaw(k).map(card=>({card,bonus:false}));\n      if(wantBonus){const alt=drawRaw(k)",
    "const raw=drawRaw(k),items=raw.map((card,i)=>({card,bonus:false,...(raw.v[i]?{variant:raw.v[i]}:{})}));\n      if(wantBonus){const alt=drawRaw(k)")
rep("t.slots.forEach(opts=>{const w=wOpts(k,opts),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]",
    "t.slots.forEach((opts,si)=>{const w=wSlot(k,opts,t.w&&t.w[si]),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]")
rep("""      t.slots.forEach(opts=>{
        const w=wOpts(k,opts),tot=""", """      t.slots.forEach((opts,si)=>{
        const w=wSlot(k,opts,t.w&&t.w[si]),tot=""")
# box scellé : le reflet de l'emplacement (reverse ou motif) est gardé avec la carte, « id~reflet »
rep("const c=take(r);if(c)packs[idxs[j]].push(c.id)})", "const c=take(r),v=slotVar(t,si,r);if(c)packs[idxs[j]].push(c.id+(v?'~'+v:''))})")
rep("return cs.packs[cs.i++].map(id=>G.CARD[id]).filter(Boolean);", "return cs.packs[cs.i++].map(x=>{const [id,variant]=x.split('~');return {card:G.CARD[id],bonus:false,...(variant?{variant}:{})}}).filter(x=>x.card);")
rep("items=casePack(k).map(card=>({card,bonus:false}));", "items=casePack(k);")
rep("cs.packs[j].forEach(id=>{const c=G.CARD[id];", "cs.packs[j].forEach(id=>{const c=G.CARD[id.split('~')[0]];")
rep("    SETS[k]={k,name:d.name,n:d.name,ids,", "    Object.entries(d.motifs||{}).forEach(([m,l])=>{byRar[k+'|'+m]=l.map(n=>CARD[k+'-'+n])});\n    SETS[k]={k,name:d.name,n:d.name,ids,")
# liste des extensions rangée par bloc
rep("cfg,groups:false,\n    caseSize:Math.max(", "cfg,groups:false,blocs:M.blocs,\n    caseSize:Math.max(")
rep("  }else G.setKeys.forEach(k=>add(sel,k));", "  }else if(G.blocs)G.blocs.forEach(([l,ks])=>{const g=document.createElement('optgroup');g.label=l;ks.forEach(k=>add(g,k));sel.appendChild(g)});\n  else G.setKeys.forEach(k=>add(sel,k));")
# fusion de reflets : les motifs n'existent que dans certaines extensions, ils ne s'obtiennent pas par fusion
rep("const TOP_VARIANTS=[", "const FUSE_V=ALL_VARIANTS.filter(v=>!/ball$|^energie$|^rocket$/.test(v));\nconst TOP_VARIANTS=[")
rep("need=C.fuseB,i=ALL_VARIANTS.indexOf(v);\n  if(i<0||i>=ALL_VARIANTS.length-1)return;", "need=C.fuseB,i=FUSE_V.indexOf(v);\n  if(i<0||i>=FUSE_V.length-1)return;")
rep("taken.map(x=>x.card)),ALL_VARIANTS[i+1],", "taken.map(x=>x.card)),FUSE_V[i+1],")
rep("...ALL_VARIANTS.map(v=>{const q=ownedMap[v]||0;return {key:v,label", "...ALL_VARIANTS.filter(v=>FUSE_V.includes(v)||ownedMap[v]>0).map(v=>{const q=ownedMap[v]||0;return {key:v,label")   # fiche : un motif ne s'affiche que s'il est possédé
rep("  ALL_VARIANTS.slice(0,-1).forEach(v=>{", "  FUSE_V.slice(0,-1).forEach(v=>{")
rep("VLABEL[ALL_VARIANTS[ALL_VARIANTS.indexOf(v)+1]]", "VLABEL[FUSE_V[FUSE_V.indexOf(v)+1]]")
# les succès « tous les reflets » ne comptent pas les motifs, propres à quelques extensions
rep("const T=G.txt,nV=ALL_VARIANTS.length;", "const T=G.txt,nV=FUSE_V.length;"); rep("`Obtenir les ${ALL_VARIANTS.length} reflets au moins une fois, tous jeux confondus`,n:ALL_VARIANTS.length", "`Obtenir ${FUSE_V.length} reflets différents au moins une fois`,n:FUSE_V.length")
rep("const MID_VARIANTS=['cosmos',", "const MID_VARIANTS=['masterball','cosmos',")
rep("variant:pickVariantForCard(it.card,{scale:scaleFor(i)})}))", "variant:it.variant||pickVariantForCard(it.card,{scale:scaleFor(i)})}))")
rep("const VARIANTS=[\n", "const VARIANTS=[\n  ['reverse','Reverse','#9fd8ff',1.5,2],\n  ['energie','Motif énergie','#ffe08a',1.5,2],\n  ['pokeball','Poké Ball','#ff6b6b',2,4],\n  ['loveball','Love Ball','#ff9ad0',2,4],\n  ['friendball','Copain Ball','#8fe07a',2,4],\n  ['quickball','Rapide Ball','#6fc3ff',2,4],\n  ['duskball','Sombre Ball','#5fc08a',2,4],\n  ['rocket','Team Rocket','#ff5a5a',3,6],\n")
rep("  ['cosmos','Cosmos',", "  ['masterball','Master Ball','#b98cff',6,30],\n  ['cosmos','Cosmos',")
rep("[data-variant=holo]{--vc:#7fe3ff}", "[data-variant=reverse]{--vc:#9fd8ff}[data-variant=pokeball]{--vc:#ff6b6b}[data-variant=masterball]{--vc:#b98cff}[data-variant=energie]{--vc:#ffe08a}[data-variant=loveball]{--vc:#ff9ad0}[data-variant=friendball]{--vc:#8fe07a}[data-variant=quickball]{--vc:#6fc3ff}[data-variant=duskball]{--vc:#5fc08a}[data-variant=rocket]{--vc:#ff5a5a}[data-variant=holo]{--vc:#7fe3ff}")
# reverse et motifs : dessinés en CSS, donc gardés quand reflets.js (qui ne les connaît pas) dessine les autres reflets
NOS = ':not([data-variant=reverse],[data-variant=pokeball],[data-variant=masterball],[data-variant=energie],[data-variant=loveball],[data-variant=friendball],[data-variant=quickball],[data-variant=duskball],[data-variant=rocket])'
rep(".fx .vfx,.fx .front::before", f".fx{NOS} .vfx,.fx .front::before"); rep("#lbBox.fx #lbVfx,", f"#lbBox.fx{NOS} #lbVfx,")


def balle(haut, m='', disque=False):
    """motif répété : une balle vue de face, en SVG dans le CSS"""
    corps = f"<circle r='13' fill='{haut}' fill-opacity='.7'/>{m}<circle r='13' fill='none' stroke='#fff' stroke-opacity='.8'/>" if disque else (
        f"<circle r='13' fill='#fff' fill-opacity='.5'/><path d='M-13 0a13 13 0 0 1 26 0z' fill='{haut}' fill-opacity='.75'/>{m}"
        "<path d='M-13 0h26' stroke='#1a1a2a' stroke-opacity='.6' stroke-width='2'/><circle r='13' fill='none' stroke='#fff' stroke-opacity='.8'/><circle r='4' fill='#fff' stroke='#1a1a2a' stroke-opacity='.6' stroke-width='1.6'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='44' height='76' viewBox='0 0 44 76'><defs><g id='b'>{corps}</g></defs>"
           "<use href='#b' x='22' y='19'/><use href='#b' y='57'/><use href='#b' x='44' y='57'/></svg>")
    return 'url("data:image/svg+xml,' + svg.replace('%', '%25').replace('#', '%23').replace('<', '%3C').replace('>', '%3E') + '")'


# les balles brillent par bandes : un reflet qui suit la souris (ou défile, sur téléphone) les découvre
ETOILE = "<path d='M0-10 2.6-4.5 8.7-5 5.2 0 8.7 5 2.6 4.5 0 10-2.6 4.5-8.7 5-5.2 0-8.7-5-2.6-4.5z' fill='#fff' fill-opacity='.9'/>"
for nom, haut, m, teinte in (('energie', '#d8a020', ETOILE, '255,225,150'), ('rocket', '#c01a24', "<path d='M-4 7v-14h4.5a4 4 0 0 1 0 8h-4.5m4.5 0 4.5 6' fill='none' stroke='#fff' stroke-width='3'/>", '255,140,140'),
                             ('loveball', '#ff5fa8', "<path d='M0-4.500-3.600-8a2 2 0 0 1 3.600-2.200A2 2 0 0 1 3.600-8z' fill='#fff'/>", '255,175,215'), ('friendball', '#4fb83a', "<path d='M-8-8.500l4 4M8-8.500l-4 4' stroke='#ff5a3a' stroke-width='3'/>", '170,240,150'),
                             ('quickball', '#2a8af0', "<path d='M-9-9.200 0-4 9-9.200' fill='none' stroke='#ffe14a' stroke-width='3.500'/>", '150,210,255'), ('duskball', '#1f5a3a', "<path d='M-11-6h7M11-6h-7' stroke='#ff8a3a' stroke-width='3'/>", '140,220,170'),
                             ('pokeball', '#ff3b3b', '', '255,170,170'), ('masterball', '#8a3ff0', "<path d='M-4.5-4.5v-5l4.5 3.5 4.5-3.5v5' fill='none' stroke='#fff' stroke-width='1.6'/><circle cx='-8.5' cy='-5' r='2.4' fill='#ff7ad9'/><circle cx='8.5' cy='-5' r='2.4' fill='#ff7ad9'/>", '205,160,255')):
    rep("[data-variant=holo] .vfx{mix-blend-mode", f"""[data-variant={nom}] .vfx{{overflow:hidden;box-shadow:inset 0 0 0 2px rgba({teinte},.75),inset 0 0 18px rgba({teinte},.4)}}
[data-variant={nom}] .vfx::before{{content:'';position:absolute;inset:0;background:{balle(haut, m, nom in ('energie', 'rocket'))} center/17% auto;clip-path:HORS_IMAGE;opacity:.42;-webkit-mask:linear-gradient(115deg,#0005 20%,#000 45% 55%,#0005 80%) var(--mx,40%) 0/260% 100%;mask:linear-gradient(115deg,#0005 20%,#000 45% 55%,#0005 80%) var(--mx,40%) 0/260% 100%}}
[data-variant={nom}] .vfx::after{{content:'';position:absolute;inset:0;mix-blend-mode:screen;background:linear-gradient(115deg,transparent 30%,rgba({teinte},.45) 46%,rgba(255,255,255,.5) 50%,rgba({teinte},.45) 54%,transparent 70%);background-size:280% 100%;background-position:var(--mx,40%) 0}}
[data-variant=holo] .vfx{{mix-blend-mode""")
rep("[data-variant=holo] .vfx{mix-blend-mode", """[data-variant=reverse] .vfx{overflow:hidden;mix-blend-mode:hard-light;box-shadow:inset 0 0 0 2px rgba(190,230,255,.6)}
[data-variant=reverse] .vfx::before{content:'';position:absolute;inset:0;clip-path:HORS_IMAGE;opacity:.5;background:repeating-linear-gradient(115deg,rgba(255,255,255,.22) 0 2px,transparent 2px 7px),linear-gradient(115deg,#ff9ac0 5%,#ffe79a 22%,#a5ffd0 40%,#fff 50%,#9acbff 62%,#d6a5ff 80%,#ff9ac0);background-size:auto,220% 100%;background-position:0 0,var(--mx,40%) 0}
[data-variant=holo] .vfx{mix-blend-mode""")
# 3 bis. l'hermine à la place du lièvre : ses répliques (hermine.js), ses couleurs, ses archives
def fin(i):
    """fin de la valeur qui commence en i : la première virgule ou le premier point-virgule hors crochets, chaînes et commentaires"""
    d = 0
    while True:
        c = t[i]
        if c in '\'"`':
            q = c; i += 1
            while t[i] != q: i += 2 if t[i] == '\\' else 1
        elif t[i:i + 2] == '//': i = t.index('\n', i)
        elif t[i:i + 2] == '/*': i = t.index('*/', i) + 1
        elif c in '([{': d += 1
        elif c in ')]}': d -= 1
        elif c in ',;' and not d: return i
        i += 1


def constante(nom, valeur):
    global t
    m = re.findall(r'(?:const |^  )' + nom + '=', t, re.M); assert len(m) == 1, (nom, m)
    i = t.index(m[0]) + len(m[0]); t = t[:i] + valeur + t[fin(i):]


h = open(os.path.join(H, 'hermine.js'), encoding='utf-8').read()
HORS = ('SOUL', 'ACH', 'VIS', 'FLIP', 'END', 'CAUSE', 'CR_HAB', 'CR_JOUR', 'DEX', 'TR')                    # pas des constantes du moteur : branchées plus bas
for nom in re.findall(r'^([A-Z_]+):', h, re.M):
    if nom not in HORS: constante(nom, 'HERMINE.' + nom)
constante('SKINS', '[]'); constante('THEMES', '[]'); constante('SEASONAL', '[]'); constante('CROUPIER', '[]')   # tenues, collections et cartes promo de la boutique : à elle seule
constante('EVENT_DAYS', "[{md:'02-27',name:'Journée Pokémon (sortie des premiers jeux, 1996)',g:'pk'}]")
rep('const soulNext=', "SOUL_TIERS.forEach(x=>x.line=HERMINE.SOUL[x.n]);\nconst soulNext=")
rep('const croupierSays=', """for(let i=HUB_ACH.length;i--;){const a=HUB_ACH[i];if(a.rw.card){delete a.rw.card}   // succès qui demandent plusieurs jeux ou des cartes promo de la boutique : retirés
  if(a.cat==='voyage'||/^(excl|touche|biblio(5|10)$|stars5$)/.test(a.id))HUB_ACH.splice(i,1);else if(a.line)a.line=HERMINE.ACH[a.id]}
const croupierSays=""")
rep("const viPos=", "Object.keys(VISITORS).forEach(k=>Object.assign(VISITORS[k],HERMINE.VIS[k]));\nconst viPos=")
rep("  {id:'games',n:3,txt:'Ouvrir des boosters dans 3 jeux différents',m:()=>Object.keys(HUB.wk.g).length,abs:1},\n", '')
rep("if(b.l>4&&!HUB.excl[CR_CARD.id])", "if(false)")                 # carte promo du lièvre
a = t.index("  if(p[0][1]>=20&&p[0][1]>=soul*.35)L.push("); b = t.index("  return L;\n}", a)     # ce qu'elle remarque d'après la sauvegarde
t = t[:a] + """  const T=HERMINE.CR_HAB,say=(k,m,x)=>L.push([T[k].replace(/\\bX\\b/g,x),m]);
  if(p[0][1]>=20)say('jeu','charmant');
  if(h<5)say('nuit','calcul');else if(h<9)say('tot','charmant');
  if((HUB.dry||0)>=8)say('sec','calcul',HUB.dry);
  if(!HUB.trades&&soul>=100)say('echange','triste');
  if(d.full>0)say('cinq','agace');
  if(d.n>=5&&d.lost>d.n/2)say('loin','arrogant');
  if(d.n>=5&&d.cash>d.n/2)say('tot2','calcul');
  if((HUB.pet||0)>=30)say('mains','triste');
  if(HUB.timer.charges>=10)say('plein','charmant');
  if(HUB.coins>=5000)say('riche','calcul');
""" + t[b:]
rep("['Voilà ta ration du jour. Reviens demain… tu reviendras, je le sais.','seducteur']", "[HERMINE.CR_JOUR,'arrogant']")
# réactions pendant et après un booster
rep('function bunnyFlip(', """const hTxt=(l,v)=>bPick(l).replace(/\\b[NRKB]\\b/g,k=>k in v?v[k]:k).replace(/\\(s\\)/g,v.K>1?'s':'');
function bunnyFlip(""")
a = t.index("  if(cur.wished===c.id)tell("); b = t.index('\n}\n', a)
t = t[:a] + """  if(c.t==='top')tell([hTxt(HERMINE.FLIP.top,{N:nm})],'surpris');
  else if(item.variant&&TOP_VARIANTS.includes(item.variant))tell([hTxt(HERMINE.FLIP.v,{R:esc(VLABEL[item.variant])})],'surpris');""" + t[b:]
a = t.index("  if(cur.isGodPack){t=bPick(['Un God Pack"); b = t.index("  if(!cur.isGodPack&&!sgC&&(best===4", a)
t = t[:a] + """  const E=HERMINE.END,v={N:nm,K:nv,B:B.n};
  if(cur.isGodPack){t=hTxt(E.god,v);m='surpris'}
  else if(best===4){t=hTxt(nv?E.topv:E.top,v);m='heureux'}
  else if(topV){t=hTxt(E.rare,v);m='heureux'}
  else if(best===3){t=hTxt(E.mid,v);m='arrogant'}
  else if(B.n>=Math.ceil(its.length/2)){t=hTxt(E.neuf,v);m='charmant'}
  else{t=hTxt(E.rien,v);m='triste'}
""" + t[b:]
# phrases écrites directement dans le moteur
for x, y in (
    ("Un booster mystère, c'est ${MYSTERY_COST} 🪙. Reviens quand ta bourse sera plus lourde.", "Un booster mystère, c'est ${MYSTERY_COST} 🪙. Le tarif est affiché. Ta bourse, non."),
    ("Ferme les yeux… tends la main… <b>", "Pli scellé, contenu inconnu. Signe. Ouvre : <b>"),
    ("Mission accomplie : <b>${esc(x.txt)}</b>.", "Mission validée, tampon à l'appui : <b>${esc(x.txt)}</b>."),
    (" Et comme tu as tout fini, voilà deux boosters reflet en prime.", " Semaine complète : deux boosters reflet. Tu peux sourire. Brièvement."),
    ("Tout le set… Ton âme brille presque autant que tes cartes.", "Extension complète. Je… il y a de la poussière, ici. Dans mes yeux."),
    ("Me revoilà. Tu m\\'avais manqué ?", "Reprise du service. Tu t\\'ennuyais ? C\\'est noté."),
    ("Un plaisir de faire affaire avec toi. Tes doublons iront… quelque part. Ne pose pas de questions.", "Échange enregistré. Tes doublons partent en réserve. Ils y seront bien, je borde les étagères."),
    ("J\\'attends ta première merveille. J\\'ai déjà taillé la plume. Ouvre donc un booster.", "Page prête, plume taillée. Il manque une pièce majeure. Va me la chercher."),
    ("Je laisse toujours un peu de place. On ne sait jamais ce qu\\'un booster nous réserve.", "Page blanche, volontairement. C\\'est écrit nulle part, donc je l\\'écris."),
    ("Rien à résumer. C\\'est le bilan le plus court de ma carrière.", "Rien à résumer. Le tampon s\\'ennuie."),
    ("Tiens, tiens… une âme qui tremble devant les boosters. Je connais ce regard : tu as besoin de cartes, toujours plus de cartes.<br>Je peux t'en fournir, chaque jour, sans fin. Mon prix ? Presque rien. <i>Ton âme.</i>",
     "Tu es en retard. Bienvenue aux archives.<br>Ici, chaque booster ouvert est compté, daté et classé. Tu ouvres, je consigne. En échange, une ration quotidienne et une chaise.<br><i>Signe ici, et ne souris pas.</i>"),
    ("✍️ Signer le pacte", "✍️ Signer le registre"),
    ("'seducteur');\n    $('hubPact')", "'charmant');\n    $('hubPact')"),
    ("Parfait. Le contrat est scellé… Choisis maintenant ton premier jeu. Un seul, pour commencer : le reste, il faudra le mériter.", "Signature conforme. Voici ton casier. Pousse la grille Pokémon et choisis ton premier booster. Il est offert. Une fois."),
    ("Psst… du nouveau est arrivé dans ma boutique !", "Arrivage. J'ai déballé, vérifié, étiqueté."),
    ("J'ai signé ton bilan ${y}. L'encre sèche encore. Tu viens le lire, ou tu as peur de ce que j'ai écrit ?", "Ton bilan ${y} est tamponné. Viens le lire. J'ai mis une chaise."),
    ("Un God Pack ?! Toutes les cartes brillent… Je… je n'avais jamais vu ça. Ton âme a de la chance, on dirait.", "Un God Pack. J'ai relu la fiche trois fois. J'ai ôté ma casquette. Voilà où nous en sommes."),
    ("Attends… tu as tiré <b>${esc(lb.nm)}</b> ?! ${GAMES[lb.g]?GAMES[lb.g].icon:''} Montre-moi ça. Non, vraiment, montre-moi ça.", "Tu as tiré <b>${esc(lb.nm)}</b> ?! Contrôle immédiat. Montre. Plus près. Encore plus près."),
    ("Pour l'occasion, je t'offre un booster avec un reflet garanti. Ne dis pas que je ne suis pas généreux.", "Le règlement prévoit un booster à reflet garanti. J'ai écrit cet article moi-même."),
    ("Un seul jeu pour commencer, mon âme. Choisis bien : les autres portes s\\'ouvrent avec des clefs… ou beaucoup de pièces.", "La grille est là, et ton premier booster t\\'attend derrière. Pousse. Elle est lourde, c\\'est voulu."),
    ("Une porte de plus s\\'ouvre… Choisis ton premier booster là-bas, c\\'est offert.", "Grille ouverte. Choisis ton premier booster, il est offert. Referme derrière toi."),
    ("Ah, le doux tintement des pièces… Choisis ton premier booster là-bas, c\\'est offert.", "Compte exact. Choisis ton premier booster, il est offert. Referme derrière toi."),
    ("🪙, petite âme.`,'','triste')", "🪙. Je ne fais pas crédit. Je fais des exceptions, mais pas là.`,'','triste')"),
    ("Le tournoi du samedi t\\'attend, et mon sac à mystères aussi. Alors, petite âme, on joue ?", "Salle du fond. Tournoi, plis scellés, jeux de cartes. Rien de tout cela n\\'est très réglementaire. Entre."),
    ("Assieds-toi où tu veux. Non, pas là. Là, c\\'est… non. Ailleurs. Alors, on joue ?", "La salle du fond. Ta chaise est la deuxième. Je l\\'ai fait recouvrir. Alors, on joue ?"),
    ("(Il fixe très fort une étagère.)", "(Elle recompte ses clefs, très fort.)"),
    ("Tu as fini ? Bien. Je te pardonne. Une fois.", "Tu as fini ? Bien. Je classe l\\'incident."),
    ("Hm. Nous dirons que rien ne s\\'est passé.", "Hm. Aucun rapport ne sera rédigé."),
    ("On reprend de zéro. Doucement, cette fois.", "Reprise des visites. Doucement."),
    ("📜 Contrat de l'âme — ${total} % cédé", "📜 Registre des boosters — ${total} % rempli"), ("grignote un peu ton âme", "remplit une ligne de ton registre"),
    ("Qui a pris ton âme ?", "Où sont passés tes boosters ?"), ("Une âme, une plume, un comptoir.", "Une signature, un casier, une chaise."),
    ("Un palier du contrat de l\\'âme est atteint : va voir le démon", "Un palier du registre est atteint : va voir l’hermine"),
    ("nm:'Pacte signé',ds:'Signer le pacte du démon'", "nm:'Admission',ds:'Signer le registre de l’hermine'"),
    ("nm:'La maison gagne toujours'", "nm:'Erreur administrative'"), ("nm:'Bibliothèque infernale I'", "nm:'Première étagère'"),
    ("nm:'L\\'heure du pacte'", "nm:'Après la fermeture'"),
): rep(x, y)
rep('<button data-hp="skin">👔 Garde-robe</button>', '')
# Pokédex : sa page dans les archives (pokedex.js, pokedex.css), un tampon sur chaque Pokémon nouveau pendant l'ouverture
rep('<button data-hp="jour">', '<button data-hp="dex">🧭 Pokédex</button><button data-hp="jour">'); rep('  <div id="hubJour"></div>', '  <div id="hubJour"></div>\n  <div id="hubDex"></div>')
rep('</style>\n</head>', open(os.path.join(H, 'pokedex.css'), encoding='utf-8').read() + '</style>\n</head>')
rep("/* ---------- jauges verticales de l'accueil", open(os.path.join(H, 'pokedex.js'), encoding='utf-8').read() + "/* ---------- jauges verticales de l'accueil")
rep("jour:['hubJour',()=>'']}", "jour:['hubJour',()=>''],dex:['hubDex',()=>'']}"); rep("if(hubPage==='jour')jrDraw();else jrState();", "if(hubPage==='jour')jrDraw();else jrState();if(hubPage==='dex')dxDraw();else dxSync();")
rep("if(p==='jour')jrOpen();", "if(p==='jour')jrOpen();if(p==='dex')dxOpen();")
rep("  }else if(hubPage==='jour'){say(jrHi[0],'',jrHi[1])", "  }else if(hubPage==='dex'){say(dxHi[0],'',dxHi[1])\n  }else if(hubPage==='jour'){say(jrHi[0],'',jrHi[1])")
rep("const info=grantCard(c,variant);item.neuf=info.newBase;", "const info=grantCard(c,variant);item.neuf=info.newBase;dxFlip(item,p);")
rep("const newTag=(el,item)=>{", "const newTag=(el,item)=>{dxTag(el,item);"); rep("    newTag(el,item);\n    bunnyFlip", "    newTag(el,item);if(item.dx)setTimeout(()=>noise('lowpass',240,.13,.28),CALM()?0:430);\n    bunnyFlip")
rep("  visPack(pack);\n", "  visPack(pack);dxPackDone(pack);\n")
rep("delete HUB.jr;", "delete HUB.jr;delete HUB.dx;"); rep("grForget(G.id);bindHub", "grForget(G.id);delete HUB.dx;bindHub")     # partie remplacée ou remise à zéro : le registre se refait d'après la collection
# trésors : sleeves (dos des cartes) et médaillier, avec le pile ou face du jour (tresors.js, tresors.css, tresors.json)
rep('<button data-hp="jour">', '<button data-hp="tr">🗝️ Trésors</button><button data-hp="jour">'); rep('  <div id="hubDex"></div>', '  <div id="hubDex"></div>\n  <div id="hubTr"></div>')
rep('</style>\n</head>', open(os.path.join(H, 'tresors.css'), encoding='utf-8').read() + '</style>\n</head>')
rep("/* ---------- jauges verticales de l'accueil", open(os.path.join(H, 'tresors.js'), encoding='utf-8').read() + "/* ---------- jauges verticales de l'accueil")
rep("dex:['hubDex',()=>'']}", "dex:['hubDex',()=>''],tr:['hubTr',()=>'']}"); rep("if(hubPage==='dex')dxDraw();else dxSync();", "if(hubPage==='dex')dxDraw();else dxSync();if(hubPage==='tr')trDraw();")
rep("if(p==='dex')dxOpen();", "if(p==='dex')dxOpen();if(p==='tr')trOpen();")
rep("  }else if(hubPage==='dex'){say(", "  }else if(hubPage==='tr'){say(trHi[0],'',trHi[1])\n  }else if(hubPage==='dex'){say(")
rep("dxPackDone(pack);\n", "dxPackDone(pack);trPackDone();\n"); rep("delete HUB.jr;delete HUB.dx;", "delete HUB.jr;delete HUB.dx;delete HUB.tr;")
rep('backHtml:()=>M.backImg?`<div class="face back"><img alt="" src="${esc(M.backImg)}"></div>`', 'backHtml:()=>M.backImg?`<div class="face back"><img alt="" src="${esc(trBack()||M.backImg)}"></div>`')
# promos (un tiroir par bloc) et Coffrets Dresseur d'Élite (promos.js, promos.css, promos.json) : deux onglets de plus dans les trésors
rep('</style>\n</head>', open(os.path.join(H, 'promos.css'), encoding='utf-8').read() + '</style>\n</head>')
rep("/* ---------- jauges verticales de l'accueil", open(os.path.join(H, 'promos.js'), encoding='utf-8').read() + "prCount();\n/* ---------- jauges verticales de l'accueil")
rep("delete HUB.dx;delete HUB.tr;", "delete HUB.dx;delete HUB.tr;delete HUB.pr;delete HUB.et;")
rep("  return Object.values(G0.SETS).filter(s=>!s.openable&&/(^|\\b)PR\\b|Promo/i.test(s.k+' '+(s.name||s.n||''))).flatMap(s=>s.ids).map(id=>G0.CARD[id]).filter(Boolean);",
    "  const L=Object.keys((HUB.pr||{}).o||{}).flatMap(k=>G0.SETS[k]?G0.SETS[k].ids:[]).map(id=>G0.CARD[id]),M=L.filter(c=>!isOwnedBase(c.id));return M.length?M:L;   // missions du jour et paliers : tiroirs ouverts seulement, les manquantes d'abord")
rep("Aucun jeu débloqué n\\'a de promos : +500 🪙 à la place", "Aucun tiroir de promos n\\'est encore ouvert : +500 🪙 à la place")
rep("function dispHtml(g,k,n,o={}){", "function dispHtml(g,k,n,o={}){if(etRun(k,n))return etDisp(k,n,o);")
rep("function openPrize(p){\n", "function openPrize(p){\n  if(!p.et)etState().run=null;\n")
rep("p=HUB.prizes[i];if(!p||!GAMES[p.g])return;\n", "p=HUB.prizes[i];if(!p||!GAMES[p.g])return;if(p.et||etBusy()){if(p.et)etPlay(p);else{enterGame(p.g);toast('Termine d\\'abord l\\'ouverture en cours : ton lot t\\'attend')}return}\n")   # un lot ouvert pendant une ouverture interrompue l'effaçait
rep("onclick=e=>{e.stopPropagation();buyDisplay()};stage.appendChild(bd)}", "onclick=e=>{e.stopPropagation();buyDisplay()};stage.appendChild(bd);if(ET&&ET[k]){const b2=document.createElement('button');b2.className='stage-buy';b2.textContent=`Coffret Dresseur d'Élite · ${etPrix(ET[k]).toLocaleString('fr-FR')} 🪙`;b2.onclick=e=>{e.stopPropagation();etOpen(k)};stage.appendChild(b2)}}")
rep("n'est pas un booster.<br>Ces ${set.ids.length} cartes s'obtiennent dans l'onglet <b>Boutique</b> (ou consulte-les dans Collection / Classeur).</div>`;", "ne se vendent pas en booster.<br>Ces ${set.ids.length} cartes dorment dans leur tiroir, aux Trésors.<button class=\"main pr-vers\">Voir le tiroir</button></div>`;$('ratesPanel').classList.add('hidden');stage.querySelector('.pr-vers').onclick=()=>{trTab='pr';prK=k;hubGo('tr')};")
rep("  const miss=set.ids.map(i=>G.CARD[i]).filter(c=>!isOwnedBase(c.id));", "  if(!set.openable){$('buyTitle').textContent=`${set.n} : pas à vendre`;$('buyInfo').textContent='Les promos se gagnent dans les tiroirs des Trésors et dans les Coffrets Dresseur d’Élite.';$('buyGrid').innerHTML='';renderFuse();return}\n  const miss=set.ids.map(i=>G.CARD[i]).filter(c=>!isOwnedBase(c.id));")
rep("  if(tvReady()||$('tournLB'))L.push(", "  if(prD)L.push({k:'pd'+prD,p:'tr',txt:'🗝️ Tiroir descellé',sel:'[data-pro]'});\n  if(prN)L.push({k:'pl'+prN,p:'tr',txt:`🎁 ${prN} pli${prN>1?'s':''} à ouvrir`,sel:'#prPl'});\n  if(tvReady()||$('tournLB'))L.push(")
rep("  if(tvReady()||$('tournLB'))L.push(", "  if(trReady())L.push({k:'pf',p:'tr',txt:'🪙 Pile ou face',sel:'#trPf'});\n  if(tvReady()||$('tournLB'))L.push(")
rep("const x=claimables()[+b.dataset.ni];if(x)hubGo(x.p,x.sel)", "const x=claimables()[+b.dataset.ni];if(x&&x.k==='pf')trTab='pc';if(x&&/^p[dl]/.test(x.k)){trTab='pr';prK=''}if(x)hubGo(x.p,x.sel)")
rep("Le croupier sait. Il ne dira rien.", "L’hermine sait. Elle ne dira rien.")
rep("Confie-lui une carte : il l'examine", "Confie-lui une carte : elle l'examine")
rep("(il garde toujours au moins 1 exemplaire de chaque carte, et tes favoris), il te rend", "(elle te laisse toujours au moins 1 exemplaire de chaque carte, et tes favoris), elle te rend")
rep("Le démon plonge la main dans son sac sans fond : un booster au hasard parmi <b>tous</b> les jeux et tous les sets, même ceux", "L’hermine tire un pli scellé de la réserve : un booster au hasard parmi <b>toutes</b> les extensions, même celles")
rep("encore débloqués. Le set reste verrouillé ensuite", "encore débloquées. L'extension reste verrouillée ensuite")
rep("`:'Contrat',", "`:'Registre',")
rep("linear-gradient(90deg,#5a1230,#7a3a10)", "linear-gradient(90deg,#16246a,#5a4312)")
rep('🏠 Boutique</button>', '🏠 Archives</button>')
rep('images/demon-pixel-fixe.webp', 'images/hermine-pixel-fixe.webp'); rep('images/demon-pixel.webp', 'images/hermine-pixel.webp')
rep('border-radius:12px;background:#2b1023;', 'border-radius:12px;background:#16225c;')
rep("const MOODS=moodSet('demon')", "const MOODS=moodSet('hermine')"); rep('src="images/demon-charmant.webp"', 'src="images/hermine-charmant.webp"')
rep("Le démon croupier à tête de lièvre, en gilet", "L’hermine gardienne, en uniforme bleu")
rep("lsGet('booster_sim_voix_timbre');return Object.hasOwn(VOX_T,t||'')?t:'velours'", "lsGet('booster_sim_voix_timbre');return Object.hasOwn(VOX_T,t||'')?t:'hermine'")
rep("const VOX_T={\n", "const VOX_T={\n  hermine:{l:'Hermine (clair et sec)',f:188,r:.93,wave:'sawtooth',lp:3300,fm:1,body:.3,sh:1.1,br:.04,du:.8,nv:.75},\n")
rep('<script src="repliques.js"', '<script src="hermine.js"')
# passage vers la boutique du lièvre
rep('href="../pokemon-sim/"', 'href="../booster-sim/"'); rep('images/passage-hermine.webp', 'images/passage-lievre.webp')
rep('Passer aux Archives de l’Hermine (Pokémon)', 'Retourner à la boutique', 2)
# la carte sauf la fenêtre de l'illustration, comme sur les vraies reverses
t = t.replace('HORS_IMAGE', 'polygon(evenodd,0 0,100% 0,100% 100%,0 100%,0 0,8% 9.8%,92.5% 9.8%,92.5% 47.3%,8% 47.3%,8% 9.8%)')
# couleurs : la palette bleue de la tenue « velvet » devient celle de l'appli
t = re.sub(r'^body(:not\(\[data-theme\]\))?\[data-skin=(?!velvet)\w+\]\{[^\n]*\n', '', t, flags=re.M)
t = t.replace('body[data-skin=velvet]{--decor:url(images/boutique-velvet-pc.webp)}', '').replace('body[data-skin=velvet]{--decor:url(images/boutique-velvet-tel.webp)}', '').replace('body[data-skin=velvet]{--bord:url(images/comptoir/bord-velvet.webp)}', '')
t = t.replace('[data-skin=velvet]', '[data-skin]')
# mots de l'interface ; l'apostrophe courbe est sans danger dans les chaînes du code
for x, y in (('La Boutique du Lièvre', 'Les Archives de l’Hermine'), ('Le démon lièvre', 'L’hermine'), ('Le lièvre', 'L’hermine'), ('du lièvre', 'de l’hermine'),
             ('Le démon croupier', 'L’hermine'), ('du démon croupier', 'de l’hermine'), ('Le croupier', 'L’hermine'), ('le croupier', 'l’hermine'), ('du croupier', 'de l’hermine'), ('au croupier', 'à l’hermine'),
             ('Le démon', 'L’hermine'), ('le démon', 'l’hermine'), ('du démon', 'de l’hermine'), ('au démon', 'à l’hermine'), ('petite âme', 'pensionnaire'),
             ('Contrat de l\'âme', 'Registre des boosters'), ('contrat de l\'âme', 'registre des boosters'), ('Journal de l\'âme', 'Journal'), ('journal de l\'âme', 'journal')): t = t.replace(x, y)
rep("booster-sim-sauvegarde'", "pokemon-sim-sauvegarde'")                 # fichier d'une seule appli
# 2. aucune clé, base ni code de sauvegarde en commun avec booster-sim (même adresse = même stockage)
t = t.replace('booster_sim_', 'pokemon_sim_').replace('BSIM1:', 'PSIM1:')
# sauvegarde commune : vue d'ici, la jumelle est la boutique (après les remplacements de clés, pour garder les siennes)
constante('JUM', "{nom:'la Boutique du Lièvre',court:'la boutique',ici:'les Archives de l’Hermine (Pokémon)',pre:'BSIM',hub:'booster_sim_hub',meta:'booster_sim_meta',cle:id=>id==='pk'?'':id==='ws'?'ws_sim_v2':id+'_sim_v1'}")
# 3. données : Pokémon seul
pk = json.load(open(os.path.join(H, 'pk.json'), encoding='utf-8')); dex = json.load(open(os.path.join(H, 'dex.json'), encoding='utf-8'))
for k, s in pk['sets'].items(): assert all(len(c) == 5 for c in s['cards']) and any(c[4] for c in s['cards']), (k, 'sans numéros de Pokédex : relancer gen_pk.py')
assert max(n for s in pk['sets'].values() for c in s['cards'] for n in (c[4] if isinstance(c[4], list) else [c[4]])) <= len(dex), 'Pokémon inconnu de dex.json : relancer gen_dex.py'
promos = json.load(open(os.path.join(H, 'promos.json'), encoding='utf-8')); connues = {c[0] for s in promos['sets'].values() for c in s['cards']}
assert max(n for s in promos['sets'].values() for c in s['cards'] for n in (c[4] if isinstance(c[4], list) else [c[4]])) <= len(dex) and {c[0] for c in promos['coffrets']} <= set(pk['sets']) and {c[3] for c in promos['coffrets']} - {''} <= connues
for k, s in promos['sets'].items(): pk['sets'][k] = s; next(ks for b, ks in pk['meta']['blocs'] if b == s['bloc']).append(k)      # hors booster, rangées à la fin de leur bloc
pk['rarities'].update({'PR': {'tier': 'r', 'order': 90, 'foil': 'shimmer', 'name': 'Promo'}, 'PRC': {'tier': 'rr', 'order': 91, 'foil': 'shimmer', 'name': 'Promo de coffret'}, 'PRX': {'tier': 'rr', 'order': 92, 'foil': 'silver', 'name': 'Promo V ou ex'}})
tresors = json.load(open(os.path.join(H, 'tresors.json'), encoding='utf-8')); assert {c[0] for c in promos['coffrets']} <= {s[2] for s in tresors['sleeves']} and {s[2] for s in tresors['sleeves']} - {''} <= set(pk['sets']) and {p[2] for p in tresors['pieces']} <= {b for b, _ in pk['meta']['blocs']}
if os.path.exists(os.path.join(H, 'images', 'pk-back.webp')): pk['meta']['backImg'] = 'images/pk-back.webp'
art = os.path.join(H, 'packs', 'pk')
data = {'ws': {}, 'kc': None, 'mlp': None, 'games': {'pk': pk}, 'dex': dex, 'tresors': tresors, 'coffrets': promos['coffrets'], 'packArt': {'pk': sorted(f[:-5] for f in os.listdir(art) if f.endswith('.webp'))}}
rep('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
t = re.sub(r'<title>.*?</title>', '<title>Les Archives de l’Hermine — Pokémon</title>', t, count=1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(t)
# 4. service worker : caches à son nom, et il n'efface que les siens
s = open(os.path.join(R, 'sw.js'), encoding='utf-8').read()
s = re.sub(r"booster-sim-v\d+", 'pokemon-sim-v9', s).replace('booster-sim-', 'pokemon-sim-')
s = s.replace('ks.filter(k => !GARDES.includes(k))', "ks.filter(k => k.startsWith('pokemon-sim-') && !GARDES.includes(k))")   # sw.js d'avant la v123
assert s.count("k.startsWith('pokemon-sim-') && !GARDES") == 2 and 'booster-sim-' not in s
s, n = re.subn(r"const IMG_HOSTS = \[.*?\];", "const IMG_HOSTS = ['assets.tcgdex.net', 'tcgplayer-cdn.tcgplayer.com'];", s); assert n == 1
open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(s)
m = json.load(open(os.path.join(R, 'manifest.webmanifest'), encoding='utf-8')); m.update(name="Les Archives de l’Hermine", short_name="Pokémon", id='pokemon-sim', background_color='#070b1d', theme_color='#070b1d')
json.dump(m, open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False)
s = open(os.path.join(OUT, 'sw.js'), encoding='utf-8').read(); open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(s.replace('repliques.js', 'hermine.js'))
shutil.copy(os.path.join(R, 'reflets.js'), OUT); shutil.copy(os.path.join(H, 'hermine.js'), OUT)
for f in ('croupier-192.png', 'croupier-512.png', 'croupier-maskable-512.png', 'apple-touch-icon.png'): shutil.copy(os.path.join(H, 'icones', f), OUT)
# images du moteur, sans celles du lièvre ni des autres jeux ; puis celles de l'hermine par-dessus
shutil.rmtree(os.path.join(OUT, 'images'), ignore_errors=True)
shutil.copytree(os.path.join(R, 'images'), os.path.join(OUT, 'images'), ignore=shutil.ignore_patterns('demon-*', 'passage-*', 'boutique-*', 'lumiere', 'promo', 'promo-lc', 'games', 'bord-*', '*-back.webp', '*-logo.*'))
shutil.copytree(os.path.join(R, 'musique'), os.path.join(OUT, 'musique'), dirs_exist_ok=True)
shutil.copytree(os.path.join(H, 'images'), os.path.join(OUT, 'images'), dirs_exist_ok=True); shutil.copy(os.path.join(H, 'icones', 'logo.webp'), os.path.join(OUT, 'images'))
shutil.copytree(os.path.join(H, 'packs'), os.path.join(OUT, 'packs'), dirs_exist_ok=True)
print('prototype construit dans', OUT, os.path.getsize(os.path.join(OUT, 'index.html')) // 1024, 'Ko')
