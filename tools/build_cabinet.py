#!/usr/bin/env python3
"""Génère cabinet/index.html (version réelle, locale et chiffrée) à partir de index.html (prototype).
Relancer après chaque modification du prototype : python3 tools/build_cabinet.py"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / 'index.html').read_text()
s = src

def rep(old, new, count=1, must=True):
    global s
    if must and old not in s:
        sys.exit(f'Introuvable : {old[:90]}')
    s = s.replace(old, new, count)

# En-tête : titre, manifeste, icônes
rep('<title>Suivi ergothérapie</title>', '<title>Cabinet · Suivi ergothérapie</title>')
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', '', s)
rep('<link rel="manifest" href="manifest.webmanifest">', '<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="../icon-192.png">')
rep('<link rel="apple-touch-icon" href="apple-touch-icon.png">', '<link rel="apple-touch-icon" href="../apple-touch-icon.png">')

# Le script principal devient une fonction lancée une fois le coffre déverrouillé
rep('<script>\n{\n', '<script>\nwindow.__startApp=function(__DATA){\n')
rep('go();\n}\n</script>', 'go();\n};\n</script>')

# Données : vides au départ, puis celles du fichier
rep("let S;try{S=JSON.parse(localStorage.getItem('lea-proto-v1'))}catch(e){}\nif(!S||!S.patients)S=seed();",
    "let S=(__DATA&&__DATA.patients)?__DATA:(()=>{const b=seed();for(const k of ['patients','presc','outils','objs','seances','exos','docs','msgs','slots','attente','rappels','journal','corrections'])b[k]=[];"
    "Object.assign(b,{v:5,acquis:{},recurs:[],rdv:[],rdvSkip:[],cabinet:{},factures:[],factSeq:{},categories:['Informatique','Motricité fine','Graphisme','Autonomie']});return b})();")
rep("const save=()=>{if(S.transfere)return;try{localStorage.setItem('lea-proto-v1',JSON.stringify(S))}catch(e){}};",
    "const save=()=>{if(S.transfere)return;window.__persist(S)};")
s = s.replace("try{localStorage.setItem('lea-proto-v1',JSON.stringify(S))}catch(e){}", "window.__persist(S,true);")

# Pas d'espace famille ni de messagerie en local : l'onglet Messages devient Factures
rep("""<a href="#messages" class="${r==='messages'?'on':''}">${ic('messages')}<span>Messages</span>${c.messages?'<i class="dot"></i>':''}</a>""",
    """<a href="#factures" class="${r==='factures'?'on':''}">${ic('factures')}<span>Factures</span>${c.factures?'<i class="dot"></i>':''}</a>""")
rep("const NAV=[", "const NAV0=[")
rep("['reglages','Paramètres']];", "['reglages','Paramètres']];const NAV=NAV0.filter(([k])=>k!=='messages');")
# Page publique « premier rendez-vous » : les demandes arrivent par e-mail via le site
rep('<div class="card" style="margin-top:14px"><h2>Lien pour votre page web</h2>',
    '<div class="card" style="margin-top:14px"><h2>Demandes des nouveaux patients</h2><p class="mut" style="margin-top:2px">Elles arrivent par e-mail depuis votre site. Créez ensuite la fiche dans Patients.</p></div><div class="card" style="display:none"><h2>Lien pour votre page web</h2>')
# Pas de données fictives à réinitialiser
rep('<div class="card" style="margin-top:14px"><h2>Données de démonstration</h2>', '<div class="card" style="display:none"><h2>Données de démonstration</h2>')

# Sauvegardes chiffrées : on remplace les fonctions d'export / import / transfert
OVERRIDE = r"""
function exportData(transfert){window.__downloadBackup(transfert?'transfert':'sauvegarde')}
function importData(file){window.__importFile(file,data=>modal(`<h2>Importer ce fichier ?</h2><p>${data.patients.length} patients, ${(data.factures||[]).length} factures.</p><p class="mut">Les données actuellement dans l’appli seront remplacées.</p><div class="row" style="margin-top:14px"><button class="p" id="iok">Importer</button><button data-close>Annuler</button></div>`,m=>m.querySelector('#iok').onclick=()=>{S=data;delete S.transfere;save();closeM();toast('Données importées');location.hash='accueil';go()}))}
"""
rep('\ngo();\n};\n</script>', '\n' + OVERRIDE + 'go();\n};\n</script>')

# Écran de verrouillage + coffre chiffré, chargés avant le script principal
vault = (ROOT / 'tools' / 'vault.html').read_text()
rep('<div id="pop"></div>', '<div id="pop"></div>\n' + vault)
rep('<body>', '<body class="locked">')

out = ROOT / 'cabinet'
out.mkdir(exist_ok=True)
(out / 'index.html').write_text(s)
(out / 'manifest.webmanifest').write_text('''{
  "name": "Cabinet · Suivi ergothérapie",
  "short_name": "Cabinet",
  "start_url": "./",
  "scope": "./",
  "display": "standalone",
  "background_color": "#f6f1e8",
  "theme_color": "#fbbf2c",
  "icons": [
    {"src": "../icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "../icon-512.png", "sizes": "512x512", "type": "image/png"}
  ]
}
''')
print('cabinet/index.html généré')
