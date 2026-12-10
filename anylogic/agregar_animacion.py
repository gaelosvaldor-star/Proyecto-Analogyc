#!/usr/bin/env python3
"""Genera la animación 2D de taxis a partir del modelo base guardado en AnyLogic.

Uso: python anylogic/agregar_animacion.py [--output ruta.alp]
Conserva el modelo base; la salida predeterminada es TaxisTaha/TaxisTaha_animado.alp.
Usa lxml (requirements.txt). Los movimientos consumen el servicio ya sorteado.
"""
from pathlib import Path
from lxml import etree as E
import argparse, copy

AQUI=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=AQUI/'TaxisTaha'/'TaxisTaha_animado.alp')
OUT=parser.parse_args().output
BASE=AQUI/'TaxisTaha'/'TaxisTaha.alp'
tree=E.parse(str(BASE),E.XMLParser(strip_cdata=False))
root=tree.getroot(); model=root.find('Model')
classes={c.findtext('Name'):c for c in model.find('ActiveObjectClasses')}
main=classes['Main']; cli=classes['Cliente']; taxi=classes['Taxi']
counter=max(int(x.text) for x in root.iter('Id'))+10000

def el(parent,tag,value=None,**attrs):
    x=E.SubElement(parent,tag,**attrs)
    if value is not None:x.text=str(value)
    return x
def setv(parent,tag,value,code=False):
    x=parent.find(tag)
    if x is None:x=el(parent,tag)
    x.text=E.CDATA(str(value)) if code else str(value)
    return x
def ident(parent,name,x=0,y=0,draw='SHAPE_DRAW_2D3D'):
    global counter
    counter+=1
    el(parent,'Id',counter);el(parent,'Name').text=E.CDATA(name)
    el(parent,'X',x);el(parent,'Y',y)
    lab=el(parent,'Label');el(lab,'X',10);el(lab,'Y',0)
    el(parent,'PublicFlag','true');el(parent,'PresentationFlag','true')
    el(parent,'ShowLabel','false');el(parent,'DrawMode',draw)
    return parent
def color(s):
    n=int(s.lstrip('#'),16)|0xff000000
    return n-(1<<32)
INK='#172738'; MUTED='#607385'; BLUE='#1688C9'; YELLOW='#FFC544'; WHITE='#FFFFFF'
def shape(parent,tag,name,x,y):
    a=ident(el(parent,tag),name,x,y);el(a,'EmbeddedIcon','false');el(a,'Z',0)
    return a
def rect(parent,name,x,y,w,h,fill,stroke=None,z=0,depth=0):
    a=shape(parent,'Rectangle',name,x,y)
    setv(a,'Z',z);el(a,'LineColor',color(stroke) if stroke else None)
    el(a,'FillColor',color(fill));el(a,'LineWidth',1)
    el(a,'LineStyle','SOLID');el(a,'LineMaterial','null');el(a,'FillMaterial','null')
    el(a,'Width',w);el(a,'Height',h);el(a,'Rotation',0);el(a,'ZHeight',depth)
    return a
def oval(parent,name,x,y,rx,ry,fill,z=0,depth=0):
    a=shape(parent,'Oval',name,x,y);setv(a,'Z',z)
    el(a,'LineColor');el(a,'FillColor',color(fill));el(a,'LineWidth',1)
    el(a,'LineStyle','SOLID');el(a,'LineMaterial','null');el(a,'FillMaterial','null')
    el(a,'RadiusX',rx);el(a,'RadiusY',ry);el(a,'Rotation',0);el(a,'ZHeight',depth)
    return a
def text(parent,name,x,y,copy,size=14,fill=INK,bold=False,expr=None):
    a=shape(parent,'Text',name,x,y);el(a,'Rotation',0);el(a,'Color',color(fill))
    el(a,'Text').text=E.CDATA(copy)
    f=el(a,'Font');el(f,'Name','SansSerif');el(f,'Size',size);el(f,'Style',1 if bold else 0)
    el(a,'Alignment','LEFT')
    if expr:el(a,'TextCode').text=E.CDATA(expr)
    return a
def group(parent,name,x=0,y=0,xc=None,yc=None,visible=None):
    a=shape(parent,'Group',name,x,y);el(a,'Rotation',0)
    if xc:el(a,'XCode').text=E.CDATA(xc)
    if yc:el(a,'YCode').text=E.CDATA(yc)
    if visible:el(a,'VisibleCode').text=E.CDATA(visible)
    return el(a,'Presentation')
def variable(c,name,t,initial):
    vs=c.find('Variables')
    if vs is None:vs=el(c,'Variables')
    a=ident(el(vs,'Variable',Class='PlainVariable'),name,1100,30)
    setv(a,'PresentationFlag','false')
    p=el(a,'Properties',SaveInSnapshot='true',Constant='false',AccessType='public',StaticVariable='false')
    el(p,'Type').text=E.CDATA(t)
    el(el(p,'InitialValue',Class='CodeValue'),'Code').text=E.CDATA(initial)
def function(c,name,ret,body,params=()):
    fs=c.find('Functions')
    if fs is None:fs=el(c,'Functions')
    f=ident(el(fs,'Function',AccessType='public',StaticFunction='false'),name,1100,70)
    setv(f,'PresentationFlag','false');el(f,'ReturnModificator','RETURNS_VALUE' if ret != 'void' else 'RETURNS_VOID');el(f,'ReturnType').text=E.CDATA(ret)
    for pn,pt in params:
        p=el(f,'Parameter');el(p,'Name').text=E.CDATA(pn);el(p,'Type').text=E.CDATA(pt)
    el(f,'Body').text=E.CDATA(body)
    return f
def param(block,name,code,append=False):
    b=next(b for b in main.find('EmbeddedObjects') if b.findtext('Name')==block)
    p=next(p for p in b.find('Parameters') if p.findtext('Name')==name)
    old=p.findtext('Value/Code') or ''
    v=p.find('Value')
    if v is None:v=el(p,'Value',Class='CodeValue')
    # Keep CodeUnitValue and its Unit, especially Service.delayTime in minutes.
    setv(v,'Code',old+'\n'+code if append else code,True)
def point(parent,name,x,y):
    a=ident(el(parent,'PointNode'),name,x,y);el(a,'Z',0);el(a,'FakeNode','false')
    el(a,'Lock','false');el(a,'Color',color(BLUE));el(a,'Radius',3)
    return a
def node(parent,name,x,y,w,h,n):
    a=ident(el(parent,'RectangleNode'),name,x,y);el(a,'Z',0)
    el(a,'LineColor',color('#C2D8E5'));el(a,'FillColor');el(a,'LineWidth',1)
    el(a,'LineStyle','DASHED');el(a,'LineMaterial','null');el(a,'FillMaterial','null')
    el(a,'AttractorsLayout','arranged')
    p=el(a,'Presentation')
    for i in range(n):
        # AnyLogic stores absolute design coordinates, then subtracts the node origin.
        at=ident(el(p,'Attractor'),f'{name}_{i+1}',x+(i+.5)*w/n,y+h/2)
        el(at,'Z',0);el(at,'Rotation',0)
    el(a,'Width',w);el(a,'Height',h);el(a,'Rotation',0)
    return a

# Preserve the DES, its experiments and both plots. Reorganize the runtime presentation.
level=main.find('Presentation/Level'); scene=level.find('Presentation')
plots=[c for c in scene if c.tag=='TimePlot']
for c in list(scene):scene.remove(c)
setv(model,'Name','TaxisTaha_Animacion',True)
setv(model,'JavaPackageName','taxistaha_animacion',True)
# References to this model's agents must follow the new package.
for p in root.iter('PackageName'):
    if p.text=='taxistaha':p.text=E.CDATA('taxistaha_animacion')
frame=model.find('Frame');setv(frame,'Width',1180);setv(frame,'Height',940)
for b in main.find('EmbeddedObjects'):setv(b,'PresentationFlag','false')
for v in main.find('Variables'):setv(v,'PresentationFlag','false')
for f in main.find('Functions'):setv(f,'PresentationFlag','false')
for con in main.find('Connectors'):setv(con,'PresentationFlag','false')

rect(scene,'fondo',0,0,1160,900,'#F3F7FA')
rect(scene,'cabecera',0,0,1160,85,INK)
text(scene,'titulo',32,20,'CENTRAL DE TAXIS',25,WHITE,True)
text(scene,'subtitulo',32,55,'Taha 18.6-5 / 18.6-6  |  Llegadas Poisson y servicio exponencial de 12 min',13,'#C7D9E7')
text(scene,'escenario',820,27,'ESCENARIO',15,YELLOW,True,
     'numTaxis == 2 ? "E1 · 2 taxis" : (limiteSistema == 0 ? "E2 · 4 taxis" : "E3 · 4 taxis / lista ≤ 6")')
text(scene,'tiempo',820,55,'Tiempo',13,WHITE,False,'String.format(java.util.Locale.US,"Reloj: %.2f h", time())')
for i,(label,expr) in enumerate([
 ('CLIENTES EN ESPERA','"" + servicioTaxis.queueSize()'),
 ('TAXIS OCUPADOS','taxis.busy() + " / " + numTaxis'),
 ('ESPERA MEDIA','String.format(java.util.Locale.US,"%.2f min", WqMin)'),
 ('LLAMADAS PERDIDAS','String.format(java.util.Locale.US,"%.2f %%", perdidosPct)')]):
    x=30+i*283
    rect(scene,f'card{i}',x,102,265,90,WHITE,'#D6E3EB')
    text(scene,f'label{i}',x+16,116,label,11,MUTED,True)
    text(scene,f'valor{i}',x+16,142,'0',25,INK,True,expr)

rect(scene,'panelAnimacion',30,210,1100,390,WHITE,'#D6E3EB')
text(scene,'tituloEscena',50,224,'Operación en vivo',17,INK,True)
text(scene,'leyenda',540,228,'Azul: cliente en espera    Amarillo: taxi    Verde: pasajero a bordo',12,MUTED)
# Routes are illustrative; they consume no additional service time.
rect(scene,'calleSuperior',110,320,900,55,'#526476')
rect(scene,'calleInferior',110,480,900,55,'#526476')
rect(scene,'calleDerecha',955,320,55,215,'#526476')
rect(scene,'calleIzquierda',110,320,55,215,'#526476')
for j in range(16):
    rect(scene,f'rayaArriba{j}',175+j*47,345,24,3,'#EBF0F4')
    rect(scene,f'rayaAbajo{j}',175+j*47,505,24,3,'#EBF0F4')
rect(scene,'isla',185,390,730,65,'#E9F3EC')
text(scene,'ciudad',640,406,'ZONA DE VIAJE',17,'#59836A',True)
text(scene,'avisoTiempo',640,433,'Movimiento ilustrativo dentro del servicio',11,MUTED)
text(scene,'lblCola',190,266,'LISTA DE ESPERA · FIFO',12,BLUE,True)
text(scene,'lblLimite',540,266,'Capacidad',12,MUTED,False,
     'limiteSistema == 0 ? "Sin límite (E1/E2)" : "Máximo: 6 clientes (E3)"')
point(scene,'nodoEntrada',80,300)
point(scene,'nodoDesvio',80,560)
point(scene,'zonaViaje',800,420)
node(scene,'zonaEspera',190,285,420,35,6)
node(scene,'baseTaxis',200,540,380,32,4)
text(scene,'lblBase',200,575,'BASE · taxis libres',12,MUTED,True)
text(scene,'lblLlamadas',48,280,'Llamadas',11,MUTED)
text(scene,'lblPerdidos',48,543,'Otra central',11,'#C45C48')
text(scene,'conteoPerdidos',48,575,'0',11,'#C45C48',False,'"Rechazos: " + rechazadosVisuales')
text(scene,'notaCola',50,607,'E1/E2: si la cola supera 6 clientes, los lugares se reutilizan; el contador muestra el total.',11,MUTED)

for i,p in enumerate(plots):
    setv(p,'X',30+i*560);setv(p,'Y',650);setv(p,'Width',540);setv(p,'Height',220)
    setv(p.find('ChartArea'),'Width',460);setv(p.find('ChartArea'),'Height',130)
    scene.append(p)
text(scene,'tituloGraficas',30,628,'Comportamiento y convergencia',15,INK,True)
text(scene,'notaCalentamiento',30,884,'Indicadores estadísticos después de 50 h de calentamiento. Las trayectorias no agregan tiempo ni sorteos aleatorios.',11,MUTED)

variable(main,'siguientePlaza','int','0')
variable(main,'rechazadosVisuales','int','0')
variable(main,'viajesVisuales','int','0')
variable(main,'liberacionesVisuales','int','0')
variable(main,'colaMaxima','int','0')
ind=next(f for f in main.find('Functions') if f.findtext('Name')=='actualizarIndicadores')
setv(ind,'Body','colaMaxima = Math.max(colaMaxima, nCola);\n'+(ind.findtext('Body') or ''),True)
for n,t,d in [('enViaje','boolean','false'),('inicioViaje','double','0'),('duracionViaje','double','1')]:variable(cli,n,t,d)
variable(taxi,'plaza','int','0');variable(taxi,'pasajero','Cliente','null')
function(main,'sortearViaje','double',
    'double d = exponential(1.0 / mediaViajeMin);\nagent.inicioViaje = time();\nagent.duracionViaje = d / 60.0;\nreturn d;', [('agent','Cliente')])
function(taxi,'coordenada','double','''// Posición del taxi (eje 0 = x, eje 1 = y) sobre el circuito de calles.
// Ruta de un solo sentido, siempre por el centro de las calles (no cruza la isla):
// base -> calle inferior -> calle izquierda -> calle superior -> calle derecha
//      -> calle inferior -> base
// El avance es proporcional a la distancia recorrida (velocidad constante) y dura
// exactamente el tiempo de servicio sorteado, así que no altera las estadísticas.
double bx = 247.5 + 95.0 * plaza;   // lugar del taxi en la base
double yBase = 556;                 // centro de la base
double yInf = 507.5;                // centro de la calle inferior   (480-535)
double ySup = 347.5;                // centro de la calle superior   (320-375)
double xIzq = 137.5;                // centro de la calle izquierda  (110-165)
double xDer = 982.5;                // centro de la calle derecha    (955-1010)
if (pasajero == null) return eje == 0 ? bx : yBase;
double[] xs = {bx, bx, xIzq, xIzq, xDer, xDer, bx, bx};
double[] ys = {yBase, yInf, yInf, ySup, ySup, yInf, yInf, yBase};
int tramos = xs.length - 1;
double[] largo = new double[tramos];
double total = 0;
for (int i = 0; i < tramos; i++) {
    largo[i] = Math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]);
    total += largo[i];
}
double p = Math.max(0, Math.min(1, (time() - pasajero.inicioViaje) / Math.max(1e-12, pasajero.duracionViaje)));
double d = p * total;
for (int i = 0; i < tramos; i++) {
    if (d <= largo[i] || i == tramos - 1) {
        double f = largo[i] > 0 ? Math.min(1, d / largo[i]) : 1;
        return eje == 0 ? xs[i] + f * (xs[i + 1] - xs[i]) : ys[i] + f * (ys[i + 1] - ys[i]);
    }
    d -= largo[i];
}
return eje == 0 ? bx : yBase;''',[('eje','int')])

# Native figures also have extrusion heights, so they can be viewed in 3D.
for c in [cli,taxi]:
    lv=c.find('Presentation/Level'); pp=lv.find('Presentation')
    if pp is not None:lv.remove(pp)
    pp=el(lv,'Presentation')
    if c is cli:
        g=group(pp,'persona',visible='!enViaje')
        oval(g,'cabeza',0,-8,5,5,'#E4B58D',z=16,depth=5)
        rect(g,'cuerpo',-6,-2,12,13,BLUE,z=5,depth=12)
        rect(g,'pierna1',-5,11,4,7,INK,depth=5);rect(g,'pierna2',1,11,4,7,INK,depth=5)
    else:
        g=group(pp,'automovil',xc='coordenada(0) - getX()',yc='coordenada(1) - getY()')
        rect(g,'rueda1',-16,-13,9,5,INK,z=1,depth=5);rect(g,'rueda2',7,-13,9,5,INK,z=1,depth=5)
        rect(g,'rueda3',-16,8,9,5,INK,z=1,depth=5);rect(g,'rueda4',7,8,9,5,INK,z=1,depth=5)
        rect(g,'carroceria',-23,-10,46,20,YELLOW,'#CA991E',z=4,depth=10)
        rect(g,'techo',-10,-8,19,16,'#FFE59A',z=14,depth=7)
        rect(g,'parabrisas',10,-7,7,14,'#5095AC',z=14,depth=3)
        text(g,'taxiRotulo',-10,-5,'TAXI',7,INK,True)
        pa=oval(g,'indicadorPasajero',0,0,4,4,'#2FB477',z=22,depth=4)
        el(pa,'VisibleCode').text=E.CDATA('pasajero != null')

param('fuente','locationType','self.LOCATION_NODE')
param('fuente','locationNode','nodoEntrada')
param('servicioTaxis','entityLocationQueue','zonaEspera')
param('servicioTaxis','entityLocationDelay','zonaViaje')
param('servicioTaxis','delayTime','sortearViaje((Cliente)agent)')
param('taxis','homeNodes','{ baseTaxis }')
param('taxis','onNewUnit','unit.plaza = siguientePlaza++;')
param('taxis','onSeize','unit.pasajero = (Cliente) agent;\n((Cliente)agent).enViaje = true;\nviajesVisuales++;')
param('taxis','onRelease','unit.pasajero = null;\nliberacionesVisuales++;')
param('filtroLimite','onExitFalse','rechazadosVisuales++;',True)

# Three fast experiments for statistics and one slow experiment for the presentation.
experiments=model.find('Experiments')
for ex in experiments:
    if ex.find('PresentationProperties') is None:continue
    setv(ex.find('PresentationProperties'),'RealTimeScale','0.1')
    setv(ex.find('PresentationProperties'),'ExecutionMode','virtualTime',True)
    setv(ex,'AfterSimulationRunCode','''root.actualizarIndicadores();
traceln(String.format(java.util.Locale.US,
    "RESULTADO %s | t=%.1f h | Wq=%.4f min | Ws=%.4f min | Lq=%.5f | Ls=%.5f | Util=%.4f %% | Perdidos=%.4f %% | ColaMax=%d | Viajes=%d | Regresos=%d",
    getName(), root.time(), root.WqMin, root.WsMin, root.LqProm, root.LsProm,
    root.utilizacionPct, root.perdidosPct, root.colaMaxima, root.viajesVisuales, root.liberacionesVisuales));''',True)
demo=copy.deepcopy(next(e for e in experiments if e.findtext('Name')=='E3_ListaLimitada'))
for idel in demo.iter('Id'):
    counter+=1;idel.text=str(counter)
setv(demo,'Name','Demo_Animacion',True)
setv(demo.find('PresentationProperties'),'ExecutionMode','realTimeScaled',True)
setv(demo.find('PresentationProperties'),'Title','Central de taxis · Animación E3',True)
experiments.append(demo)
OUT.parent.mkdir(parents=True,exist_ok=True)
tree.write(str(OUT),encoding='UTF-8',xml_declaration=True,pretty_print=True)
print(OUT.resolve())
