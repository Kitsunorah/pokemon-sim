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
  const REVERSE=new Set(['C','U','R','H']);
  const pickRar=(k,opts,sw)=>{""")
rep("""    t.slots.forEach(opts=>{
      const pool=byRar[k+'|'+pickRar(k,opts)]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);""", """    t.slots.forEach((opts,si)=>{
      const r=pickRar(k,opts,t.w&&t.w[si]),pool=byRar[k+'|'+r]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);if(si===t.rev&&REVERSE.has(r))out.rev=c.id;""")
rep("const items=drawRaw(k).map(card=>({card,bonus:false}));\n      if(wantBonus){const alt=drawRaw(k)",
    "const raw=drawRaw(k),items=raw.map(card=>({card,bonus:false,...(raw.rev===card.id?{variant:'reverse'}:{})}));\n      if(wantBonus){const alt=drawRaw(k)")
rep("t.slots.forEach(opts=>{const w=wOpts(k,opts),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]",
    "t.slots.forEach((opts,si)=>{const w=wSlot(k,opts,t.w&&t.w[si]),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]")
rep("""      t.slots.forEach(opts=>{
        const w=wOpts(k,opts),tot=""", """      t.slots.forEach((opts,si)=>{
        const w=wSlot(k,opts,t.w&&t.w[si]),tot=""")
rep("variant:pickVariantForCard(it.card,{scale:scaleFor(i)})}))", "variant:it.variant||pickVariantForCard(it.card,{scale:scaleFor(i)})}))")
rep("const VARIANTS=[\n", "const VARIANTS=[\n  ['reverse','Reverse','#9fd8ff',1.5,2],\n")
rep("[data-variant=holo]{--vc:#7fe3ff}", "[data-variant=reverse]{--vc:#9fd8ff}[data-variant=holo]{--vc:#7fe3ff}")
rep("[data-variant=holo] .vfx{mix-blend-mode", """[data-variant=reverse] .vfx{mix-blend-mode:screen;opacity:.55;background:linear-gradient(115deg,rgba(255,120,160,.35),rgba(255,230,120,.35) 25%,rgba(120,255,190,.35) 50%,rgba(120,190,255,.4) 75%,rgba(210,140,255,.35))}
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
HORS = ('SOUL', 'ACH', 'VIS', 'FLIP', 'END', 'CAUSE', 'CR_HAB', 'CR_JOUR')                    # pas des constantes du moteur : branchées plus bas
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
# couleurs : la palette bleue de la tenue « velvet » devient celle de l'appli
t = re.sub(r'^body(:not\(\[data-theme\]\))?\[data-skin=(?!velvet)\w+\]\{[^\n]*\n', '', t, flags=re.M)
t = t.replace('body[data-skin=velvet]{--decor:url(images/boutique-velvet-pc.webp)}', '').replace('body[data-skin=velvet]{--decor:url(images/boutique-velvet-tel.webp)}', '').replace('body[data-skin=velvet]{--bord:url(images/comptoir/bord-velvet.webp)}', '')
t = t.replace('[data-skin=velvet]', '[data-skin]')
# mots de l'interface ; l'apostrophe courbe est sans danger dans les chaînes du code
for x, y in (('La Boutique du Lièvre', 'Les Archives de l’Hermine'), ('Le démon lièvre', 'L’hermine'), ('Le lièvre', 'L’hermine'), ('du lièvre', 'de l’hermine'),
             ('Le démon croupier', 'L’hermine'), ('du démon croupier', 'de l’hermine'), ('Le croupier', 'L’hermine'), ('le croupier', 'l’hermine'), ('du croupier', 'de l’hermine'), ('au croupier', 'à l’hermine'),
             ('Le démon', 'L’hermine'), ('le démon', 'l’hermine'), ('du démon', 'de l’hermine'), ('au démon', 'à l’hermine'), ('petite âme', 'pensionnaire'),
             ('Contrat de l\'âme', 'Registre des boosters'), ('contrat de l\'âme', 'registre des boosters'), ('Journal de l\'âme', 'Journal'), ('journal de l\'âme', 'journal')): t = t.replace(x, y)
# 2. aucune clé, base ni code de sauvegarde en commun avec booster-sim (même adresse = même stockage)
t = t.replace('booster_sim_', 'pokemon_sim_').replace('BSIM1:', 'PSIM1:').replace('BSIM0:', 'PSIM0:')
# 3. données : Pokémon seul
pk = json.load(open(os.path.join(H, 'pk.json'), encoding='utf-8'))
if os.path.exists(os.path.join(H, 'images', 'pk-back.webp')): pk['meta']['backImg'] = 'images/pk-back.webp'
art = os.path.join(H, 'packs', 'pk')
data = {'ws': {}, 'kc': None, 'mlp': None, 'games': {'pk': pk}, 'packArt': {'pk': sorted(f[:-5] for f in os.listdir(art) if f.endswith('.webp'))}}
rep('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
t = re.sub(r'<title>.*?</title>', '<title>Les Archives de l’Hermine — Pokémon</title>', t, count=1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(t)
# 4. service worker : caches à son nom, et il n'efface que les siens
s = open(os.path.join(R, 'sw.js'), encoding='utf-8').read()
s = re.sub(r"booster-sim-v\d+", 'pokemon-sim-v1', s).replace('booster-sim-', 'pokemon-sim-')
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
