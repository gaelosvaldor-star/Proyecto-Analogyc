"""Revisa estructura espacial y trayectoria Java. No sustituye la prueba en AnyLogic."""
from pathlib import Path
import xml.etree.ElementTree as E
import subprocess, tempfile, shutil, sys

alp=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'TaxisTaha'/'TaxisTaha_animado.alp'
r=E.parse(alp).getroot()
cl={c.findtext('Name'):c for c in r.findall('.//ActiveObjectClass')}
for node in cl['Main'].findall('.//RectangleNode'):
    x,y,w,h=[float(node.findtext(k)) for k in ('X','Y','Width','Height')]
    ats=node.findall('Presentation/Attractor')
    for a in ats:
        ax,ay=float(a.findtext('X')),float(a.findtext('Y'))
        assert x<=ax<=x+w and y<=ay<=y+h, (node.findtext('Name'),ax,ay)
    print(f"OK: {node.findtext('Name')}, {len(ats)} posiciones dentro del nodo")
for f in r.findall('.//Function'):
    if f.findtext('Name') in ('coordenada','sortearViaje'):
        assert f.findtext('ReturnModificator')=='RETURNS_VALUE'
        assert f.findtext('ReturnType')=='double'
for ch in cl['Main'].findall('.//TimePlot'):
    area=ch.find('ChartArea')
    assert float(area.findtext('XOffset'))+float(area.findtext('Width'))<=float(ch.findtext('Width'))
    assert float(area.findtext('YOffset'))+float(area.findtext('Height'))+float(ch.findtext('Legend/Size'))+20<=float(ch.findtext('Height'))
    print('OK: area de grafica y leyenda:',ch.findtext('Name'))
fn=next(f for f in cl['Taxi'].find('Functions') if f.findtext('Name')=='coordenada')
body=fn.findtext('Body')
java='''public class PruebaTrayecto {
 static class Cliente { double inicioViaje=0,duracionViaje=1; }
 static class Taxi {
  int plaza=0; Cliente pasajero=null; double reloj=0;
  double time(){return reloj;}
  double coordenada(int eje){BODY}
 }
 public static void main(String[] args){
  int cambios=0;
  for(int plaza=0;plaza<4;plaza++){
   Taxi t=new Taxi();t.plaza=plaza;
   double bx=247.5+95*plaza;
   if(t.coordenada(0)!=bx||t.coordenada(1)!=556)throw new AssertionError("base");
   t.pasajero=new Cliente();
   for(int k=0;k<=1000;k++){
    t.reloj=k/1000.0;
    double x=t.coordenada(0),y=t.coordenada(1);
    if(!Double.isFinite(x)||!Double.isFinite(y))throw new AssertionError("no finita");
    boolean calle=(x>=110&&x<=1010&&((y>=320&&y<=375)||(y>=480&&y<=535)))   // calles superior e inferior
                ||(y>=320&&y<=535&&((x>=110&&x<=165)||(x>=955&&x<=1010)))   // calles izquierda y derecha
                ||(y>=535&&y<=572&&Math.abs(x-bx)<1e-9);                      // salida/entrada de la base
    boolean isla=x>185&&x<915&&y>390&&y<455;
    if(!calle||isla)throw new AssertionError("fuera de la calle en ("+x+","+y+")");
    if(Math.abs(y-556)>1)cambios++;
   }
   t.pasajero=null;
   if(t.coordenada(0)!=bx||t.coordenada(1)!=556)throw new AssertionError("regreso");
  }
  if(cambios==0)throw new AssertionError("sin movimiento");
  System.out.println("OK: trayecto de los 4 taxis, posiciones finitas, salida y regreso a la base");
 }
}
'''.replace('BODY',body)
javac=shutil.which('javac');jvm=shutil.which('java')
assert javac and jvm,'Se necesita un JDK en PATH'
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'PruebaTrayecto.java';p.write_text(java,encoding='utf-8')
    subprocess.run([javac,'-encoding','UTF-8',str(p)],check=True)
    subprocess.run([jvm,'-cp',d,'PruebaTrayecto'],check=True)
print('RESULTADO: estructura espacial y trayectoria correctas')
