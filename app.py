import random
import html
import streamlit as st

st.set_page_config(page_title='CHEMUNO', page_icon='⚗️', layout='wide')
FAMILIES = {
'Alcalinos':('#b52e3e','Li:3:Litio Na:11:Sodio K:19:Potasio Rb:37:Rubidio Cs:55:Cesio Fr:87:Francio'),
'Alcalinotérreos':('#ad561b','Be:4:Berilio Mg:12:Magnesio Ca:20:Calcio Sr:38:Estroncio Ba:56:Bario Ra:88:Radio'),
'Transición':('#8a7015','Sc:21:Escandio Ti:22:Titanio V:23:Vanadio Cr:24:Cromo Mn:25:Manganeso Fe:26:Hierro Co:27:Cobalto Ni:28:Níquel Cu:29:Cobre Zn:30:Zinc Y:39:Itrio Zr:40:Circonio Nb:41:Niobio Mo:42:Molibdeno Tc:43:Tecnecio Ru:44:Rutenio Rh:45:Rodio Pd:46:Paladio Ag:47:Plata Cd:48:Cadmio Hf:72:Hafnio Ta:73:Tantalio W:74:Wolframio Re:75:Renio Os:76:Osmio Ir:77:Iridio Pt:78:Platino Au:79:Oro Hg:80:Mercurio Rf:104:Rutherfordio Db:105:Dubnio Sg:106:Seaborgio Bh:107:Bohrio Hs:108:Hassio Mt:109:Meitnerio Ds:110:Darmstatio Rg:111:Roentgenio Cn:112:Copernicio'),
'Postransición':('#147c83','Al:13:Aluminio Ga:31:Galio In:49:Indio Sn:50:Estaño Tl:81:Talio Pb:82:Plomo Bi:83:Bismuto Nh:113:Nihonio Fl:114:Flerovio Mc:115:Moscovio Lv:116:Livermorio'),
'Metaloides':('#7544aa','B:5:Boro Si:14:Silicio Ge:32:Germanio As:33:Arsénico Sb:51:Antimonio Te:52:Telurio'),
'No metales':('#267b49','H:1:Hidrógeno C:6:Carbono N:7:Nitrógeno O:8:Oxígeno P:15:Fósforo S:16:Azufre Se:34:Selenio'),
'Halógenos':('#245ba9','F:9:Flúor Cl:17:Cloro Br:35:Bromo I:53:Yodo At:85:Astato Ts:117:Teneso'),
'Gases nobles':('#a63f78','He:2:Helio Ne:10:Neón Ar:18:Argón Kr:36:Kriptón Xe:54:Xenón Rn:86:Radón Og:118:Oganesón'),
'Lantánidos':('#776342','La:57:Lantano Ce:58:Cerio Pr:59:Praseodimio Nd:60:Neodimio Pm:61:Prometio Sm:62:Samario Eu:63:Europio Gd:64:Gadolinio Tb:65:Terbio Dy:66:Disprosio Ho:67:Holmio Er:68:Erbio Tm:69:Tulio Yb:70:Iterbio Lu:71:Lutecio'),
'Actínidos':('#505b79','Ac:89:Actinio Th:90:Torio Pa:91:Protactinio U:92:Uranio Np:93:Neptunio Pu:94:Plutonio Am:95:Americio Cm:96:Curio Bk:97:Berkelio Cf:98:Californio Es:99:Einstenio Fm:100:Fermio Md:101:Mendelevio No:102:Nobelio Lr:103:Lawrencio')}
ROWS = [[1]+[None]*16+[2],[3,4]+[None]*10+list(range(5,11)),[11,12]+[None]*10+list(range(13,19)),list(range(19,37)),list(range(37,55)),[55,56,57]+list(range(72,87)),[87,88,89]+list(range(104,119))]
GROUP = {n:g for row in ROWS for g,n in enumerate(row,1) if n is not None and n not in (57,89)}
ACTIONS={'reverse':('⇌','Reacción reversible'),'skip':('⊘','Gas inerte'),'draw2':('+2','Reacción en cadena'),'wild':('⚗','Transmutación'),'draw4':('+4','Reacción explosiva')}
NAMES=['Tú','Marie','Dmitri','Lavoisier']
FLASK='''<svg viewBox="0 0 100 100" width="66" height="66" aria-label="Matraz Erlenmeyer"><path d="M39 12H61 M43 12V39L18 82Q15 90 26 90H74Q85 90 82 82L57 39V12" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><path d="M33 61H67L78 82Q79 85 73 85H27Q21 85 23 82Z" fill="#62e7c5"/><circle cx="47" cy="69" r="4" fill="white"/><circle cx="59" cy="77" r="3" fill="white"/></svg>'''

def make_deck():
    d=[]
    for f,(_,elements) in FAMILIES.items():
        for item in elements.split():
            s,n,name=item.split(':'); n=int(n)
            d.append(dict(kind='element',family=f,symbol=s,num=n,name=name,group=GROUP.get(n)))
        for k in ('reverse','skip','draw2'):
            d.append(dict(kind=k,family=f,symbol=ACTIONS[k][0],name=ACTIONS[k][1],group=None,num=None))
    for k in ('wild','draw4'):
        for _ in range(4):
            d.append(dict(kind=k,family=None,symbol=ACTIONS[k][0],name=ACTIONS[k][1],group=None,num=None))
    random.shuffle(d); return d

def new_game():
    d=make_deck(); hands=[[d.pop() for _ in range(7)] for _ in NAMES]
    i=next(i for i,c in enumerate(d) if c['kind']=='element'); first=d.pop(i)
    st.session_state.game=dict(deck=d,hands=hands,pile=[first],family=first['family'],turn=0,direction=1,winner=None,log=['¡Comienza el experimento!'],atom=False,drawn=None)

def log(g,msg):
    g['log'].insert(0,msg); g['log']=g['log'][:20]

def take(g,p,n=1):
    count=0
    for _ in range(n):
        if not g['deck'] and len(g['pile'])>1:
            g['deck']=g['pile'][:-1]; g['pile']=g['pile'][-1:]; random.shuffle(g['deck'])
        if not g['deck']: break
        g['hands'][p].append(g['deck'].pop()); count+=1
    return count

def legal(g,c,p):
    top=g['pile'][-1]
    if c['kind']=='draw4':
        return not any(x['family']==g['family'] for x in g['hands'][p])
    if c['kind']=='wild': return True
    return (c['family']==g['family'] or (c['kind']==top['kind']=='element' and c['group'] is not None and c['group']==top['group']) or (c['kind']==top['kind'] and c['kind']!='element'))

def advance(g,p,steps=1): return (p+steps*g['direction'])%len(NAMES)

def play(g,p,i,family=None):
    if g['winner'] is not None or g['turn']!=p or not legal(g,g['hands'][p][i],p): return
    c=g['hands'][p].pop(i); g['pile'].append(c); g['family']=c['family'] or family; g['drawn']=None
    log(g,f"{NAMES[p]}: {c['symbol']} — {c['name']}")
    if c['family'] is None: log(g,'Nueva familia: '+g['family'])
    if len(g['hands'][p])==1:
        if p==0 and not g['atom']:
            take(g,p,2); log(g,'Olvidaste ¡ÁTOMO! Recibes dos cartas.')
        else: log(g,f'{NAMES[p]}: ¡ÁTOMO!')
    g['atom']=False
    if c['kind']=='reverse': g['direction']*=-1
    nxt=advance(g,p)
    if c['kind'] in ('draw2','draw4'):
        count=take(g,nxt,2 if c['kind']=='draw2' else 4); log(g,f'{NAMES[nxt]} recoge {count} y pierde el turno.'); nxt=advance(g,nxt)
    elif c['kind']=='skip': log(g,f'{NAMES[nxt]} pierde el turno.'); nxt=advance(g,nxt)
    if not g['hands'][p]: g['winner']=p
    g['turn']=nxt

def bots(g):
    for _ in range(200):
        p=g['turn']
        if p==0 or g['winner'] is not None: return
        choices=[i for i,c in enumerate(g['hands'][p]) if legal(g,c,p)]
        if not choices:
            count=take(g,p); log(g,f'{NAMES[p]} recoge {count} carta(s).')
            i=len(g['hands'][p])-1
            if count and legal(g,g['hands'][p][i],p): choices=[i]
        if choices:
            i=random.choice(choices); c=g['hands'][p][i]
            f=max(FAMILIES,key=lambda f:sum(x['family']==f for x in g['hands'][p])) if c['family'] is None else None
            play(g,p,i,f)
        else: g['turn']=advance(g,p)

def card(c):
    color=FAMILIES[c['family']][0] if c['family'] else '#263b46'
    top=str(c['num']) if c['num'] else 'ACCIÓN'
    bottom=('Grupo '+str(c['group']) if c['group'] else 'Bloque f') if c['kind']=='element' else (c['family'] or 'Comodín')
    return f'<div class="chemcard" style="background:{color}"><div class="atomic">{top}</div><div class="symbol">{html.escape(c["symbol"])}</div><div class="element">{html.escape(c["name"])}</div><div class="family">{html.escape(bottom)}</div></div>'

st.markdown('''<style>
.stApp{background-color:#aa794b;background-image:radial-gradient(#4b2c142b 1px,transparent 1px),radial-gradient(#f7d5a44d 1px,transparent 1px),repeating-linear-gradient(115deg,#9e6e4033 0px,#bb8e5c44 2px,#b4825033 5px);background-size:7px 9px,11px 13px,19px 23px;color:#21180e}
[data-testid="stHeader"]{background:transparent}.block-container{max-width:1200px;padding-top:2rem}.chemcard{border:4px solid #fff5db;border-radius:13px;min-height:154px;max-width:150px;margin:auto;color:white;padding:9px;box-shadow:3px 5px 8px #0005;display:flex;flex-direction:column;justify-content:space-between;text-align:center}.atomic{text-align:left;font-size:12px;font-weight:700}.symbol{font-size:43px;font-weight:900;line-height:1.15}.element{font-size:13px;font-weight:700;overflow-wrap:anywhere}.family{font-size:11px;opacity:.9}.back{background:repeating-linear-gradient(45deg,#163b39,#163b39 8px,#1b4744 8px,#1b4744 16px);border:4px solid #fff5db;border-radius:13px;height:154px;max-width:150px;margin:auto;display:flex;align-items:center;justify-content:center;flex-direction:column;color:white;box-shadow:5px 5px #59432f,9px 9px #e1cda9}.hero{background:#203b35;color:#fff8e4;border:2px solid #e4cba1;border-radius:16px;padding:20px;text-align:center;box-shadow:0 5px 12px #0004}.hero h1{font-size:42px;margin:0;letter-spacing:5px;color:#fff8e4}.hero p{margin:4px}.opponent{background:#fff3dccc;border-radius:12px;padding:12px;text-align:center;color:#30251b;border:1px solid #76502e}.stButton button{border-radius:9px;font-weight:700}.boardnote{background:#fff1d9dd;padding:10px;border-radius:9px;text-align:center;color:#30251b;font-weight:700}
</style>''',unsafe_allow_html=True)
if 'game' not in st.session_state: new_game()
g=st.session_state.game
st.markdown('<div class="hero"><h1>⚗ CHEMUNO</h1><p>THE PERIODIC CARD GAME · by Worldgineer</p></div>',unsafe_allow_html=True)
with st.sidebar:
    st.header('Laboratorio')
    if st.button('Nueva partida',use_container_width=True): new_game(); st.rerun()
    st.markdown('**Reglas:** juega por familia, grupo o símbolo de acción. Roba una carta si quieres; solo esa carta se puede jugar después de robar. Sin acumulación de +2/+4. +4 solo si no tienes la familia activa. Pulsa ¡ÁTOMO! antes de jugar tu penúltima carta. Los lantánidos y actínidos coinciden por familia, no por grupo.')
    st.caption('Las reacciones especiales son metáforas de juego, no instrucciones de laboratorio.')
    for f,(color,_) in FAMILIES.items(): st.markdown(f'<span style="color:{color}">●</span> {f}',unsafe_allow_html=True)
    with st.expander('Registro de reacciones'):
        for msg in g['log']: st.write(msg)
if g['turn']!=0 and g['winner'] is None: bots(g)
cols=st.columns(3)
for p,col in enumerate(cols,1):
    with col: st.markdown(f'<div class="opponent">🧪 <b>{NAMES[p]}</b><br>{len(g["hands"][p])} cartas<br>▰ ▰ ▰</div>',unsafe_allow_html=True)
st.write('')
a,b,c=st.columns([1,1,2])
with a:
    st.markdown(f'<div class="back">{FLASK}<b>CHEMUNO</b><small>{len(g["deck"])} cartas</small></div>',unsafe_allow_html=True)
    st.caption('Mazo de laboratorio')
with b:
    st.markdown(card(g['pile'][-1]),unsafe_allow_html=True); st.caption('Última carta jugada')
with c:
    color=FAMILIES[g['family']][0]
    st.markdown(f'<div class="boardnote">Familia activa: <span style="color:{color}">{g["family"]}</span><br>Dirección: {"↻" if g["direction"]==1 else "↺"}<br>{g["log"][0]}</div>',unsafe_allow_html=True)
    chosen=st.selectbox('Familia para comodines',list(FAMILIES),key='wild_family')
if g['winner'] is not None:
    if g['winner']==0: st.success('¡Ganaste el experimento!'); st.balloons()
    else: st.warning(f'{NAMES[g["winner"]]} ganó la partida.')
else:
    a,b,c=st.columns(3)
    with a:
        if st.button('⚗ Robar carta',disabled=g['drawn'] is not None,use_container_width=True):
            count=take(g,0); g['atom']=False
            if count: g['drawn']=len(g['hands'][0])-1; log(g,'Robaste una carta.')
            else: g['drawn']=-1; log(g,'El mazo está vacío.')
            st.rerun()
    with b:
        if st.button('¡ÁTOMO!',disabled=len(g['hands'][0])!=2 or g['atom'],use_container_width=True): g['atom']=True; st.rerun()
    with c:
        if st.button('Pasar turno',disabled=g['drawn'] is None,use_container_width=True):
            g['drawn']=None; g['atom']=False; g['turn']=advance(g,0); bots(g); st.rerun()
    if g['atom']: st.success('¡ÁTOMO! Activado para esta jugada.')
st.subheader(f'Tu mano · {len(g["hands"][0])} cartas')
for start in range(0,len(g['hands'][0]),6):
    cols=st.columns(6)
    for i,col in zip(range(start,min(start+6,len(g['hands'][0]))),cols):
        with col:
            item=g['hands'][0][i]; st.markdown(card(item),unsafe_allow_html=True)
            enabled=g['winner'] is None and g['turn']==0 and legal(g,item,0) and (g['drawn'] is None or g['drawn']==i)
            if st.button('Jugar',key=f'play_{i}',disabled=not enabled,use_container_width=True):
                play(g,0,i,chosen); bots(g); st.rerun()
