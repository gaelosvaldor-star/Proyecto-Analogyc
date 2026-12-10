#!/usr/bin/env python3
"""
Agrega animación 2D al modelo guardado por AnyLogic (anylogic/TaxisTaha/TaxisTaha.alp)
y escribe dos variantes, sin modificar el original:

    anylogic/TaxisTaha/TaxisTaha_animado.alp       (variante A: nodos con <Presentation>)
    anylogic/TaxisTaha/TaxisTaha_animado_alt.alp   (variante B: nodos con <Shapes>)

Las dos variantes difieren solo en cómo se guardan los "attractors" dentro de los
nodos, porque ese detalle del formato 8.9 no se pudo verificar sin AnyLogic.
Prueba primero la A; si AnyLogic da error al abrirla, prueba la B.

Qué se agrega
-------------
* Space Markup (sin rutas: los agentes "saltan" entre nodos, no hace falta red):
    - nodoEntrada  (PointNode)        : donde aparece cada llamada
    - zonaEspera   (RectangleNode)    : lista de espera con 6 attractors en fila
    - zonaViaje    (RectangleNode)    : clientes viajando y taxis ocupados
    - baseTaxis    (RectangleNode)    : base de los taxis, 4 attractors
* Figura de los agentes (elementos Text, formato verificado en 8.9):
    - Cliente: "●" azul;  Taxi: "■ TAXI" naranja
* Ubicaciones en los bloques:
    - fuente:        Location of arrival = nodoEntrada
    - servicioTaxis: Agent location (queue) = zonaEspera; (delay) = zonaViaje
    - taxis:         Home location = baseTaxis; al ocuparse el taxi salta a zonaViaje
                     y al liberarse regresa a baseTaxis
* Etiquetas de texto para cada zona.

Uso:
    python3 anylogic/agregar_animacion.py
"""

from __future__ import annotations

import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIGEN = os.path.join(AQUI, "TaxisTaha", "TaxisTaha.alp")

# Geometría de la animación (coordenadas de Main, en píxeles), debajo de las gráficas
Y0 = 570
ENTRADA = (60, Y0 + 45)
ESPERA = dict(x=120, y=Y0 + 20, w=320, h=50, n=6)
VIAJE = dict(x=500, y=Y0, w=240, h=150)
BASE = dict(x=120, y=Y0 + 110, w=240, h=50, n=4)


class Ids:
    def __init__(self, start: int):
        self.n = start

    def __call__(self) -> int:
        self.n += 1
        return self.n


def cd(x: str) -> str:
    return f"<![CDATA[{x}]]>"


def cabecera(ID, nombre: str, x: float, y: float, public: str = "true") -> str:
    return (f"<Id>{ID()}</Id><Name>{cd(nombre)}</Name><X>{x}</X><Y>{y}</Y>"
            f"<Label><X>10</X><Y>0</Y></Label><PublicFlag>{public}</PublicFlag>"
            "<PresentationFlag>true</PresentationFlag><ShowLabel>false</ShowLabel>"
            "<DrawMode>SHAPE_DRAW_2D3D</DrawMode>")


def point_node(ID, nombre: str, x: float, y: float) -> str:
    return (f"<PointNode>{cabecera(ID, nombre, x, y)}<Z>0</Z><FakeNode>false</FakeNode>"
            "<Lock>false</Lock><Color>-14774017</Color><Radius>10</Radius></PointNode>")


def rect_node(ID, nombre: str, g: dict, contenedor: str, layout: str, n_attr: int) -> str:
    attrs = ""
    if n_attr:
        paso = g["w"] / n_attr
        for i in range(n_attr):
            attrs += (f"<Attractor>{cabecera(ID, f'{nombre}_a{i + 1}', round(paso * (i + 0.5), 1), g['h'] / 2)}"
                      "<Z>0</Z><Rotation>0.0</Rotation></Attractor>")
        attrs = f"<{contenedor}>{attrs}</{contenedor}>"
    return (f"<RectangleNode>{cabecera(ID, nombre, g['x'], g['y'])}<Z>0</Z>"
            "<LineColor>-14774017</LineColor><FillColor/><LineWidth>2</LineWidth>"
            "<LineMaterial>null</LineMaterial><FillMaterial>null</FillMaterial>"
            f"<LineStyle>DASHED</LineStyle><AttractorsLayout>{layout}</AttractorsLayout>{attrs}"
            f"<Width>{g['w']}</Width><Height>{g['h']}</Height><Rotation>0.0</Rotation></RectangleNode>")


def texto(ID, nombre: str, x: float, y: float, txt: str, size: int, color: int, bold: bool = False) -> str:
    return (f"<Text>{cabecera(ID, nombre, x, y)}<EmbeddedIcon>false</EmbeddedIcon><Z>0</Z>"
            f"<Rotation>0.0</Rotation><Color>{color}</Color><Text>{cd(txt)}</Text>"
            f"<Font><Name>SansSerif</Name><Size>{size}</Size><Style>{1 if bold else 0}</Style></Font>"
            "<Alignment>LEFT</Alignment></Text>")


def poner_parametro(s: str, bloque: str, nombre: str, codigo: str) -> str:
    """Da valor a un <Parameter> vacío del bloque `bloque` (tal como lo guarda AnyLogic)."""
    ini = s.index(f"<Name><![CDATA[{bloque}]]></Name>")
    fin = s.index("</EmbeddedObject>", ini)
    seg = s[ini:fin]
    patron = re.compile(r"(<Parameter>\s*<Name><!\[CDATA\[" + nombre + r"\]\]></Name>)(\s*)(</Parameter>)")
    if not patron.search(seg):
        raise SystemExit(f"No encontré el parámetro vacío {bloque}.{nombre}")
    valor = f'<Value Class="CodeValue"><Code>{cd(codigo)}</Code></Value>'
    seg = patron.sub(lambda m: m.group(1) + valor + m.group(3), seg, count=1)
    return s[:ini] + seg + s[fin:]


def presentacion_agente(s: str, clase: str, figura: str) -> str:
    """Inserta la figura dentro del Level del agente `clase`."""
    ini = s.index(f"<Name><![CDATA[{clase}]]></Name>")
    pos = s.index("<LevelVisibility>DIM_NON_CURRENT</LevelVisibility>", ini)
    pos += len("<LevelVisibility>DIM_NON_CURRENT</LevelVisibility>")
    return s[:pos] + f"<Presentation>{figura}</Presentation>" + s[pos:]


def construir(contenedor: str) -> str:
    s = open(ORIGEN, encoding="utf-8").read()
    if "zonaEspera" in s:
        raise SystemExit("El modelo de origen ya tiene animación")
    ID = Ids(max(int(x) for x in re.findall(r"<Id>(\d+)</Id>", s)) + 1000)
    azul, naranja, gris = -16776961, -26368, -8355712

    # 1) Markup y etiquetas en Main, al final de la presentación del nivel (después de plotEstable)
    markup = (
        texto(ID, "tituloAnimacion", 40, Y0 - 35, "Animación: llamadas → lista de espera → viaje", 16, -16777216, True)
        + point_node(ID, "nodoEntrada", *ENTRADA)
        + texto(ID, "lblEntrada", ENTRADA[0] - 25, ENTRADA[1] + 15, "Llamadas", 11, gris)
        + rect_node(ID, "zonaEspera", ESPERA, contenedor, "arranged", ESPERA["n"])
        + texto(ID, "lblEspera", ESPERA["x"], ESPERA["y"] - 18, "Lista de espera (FIFO, 6 lugares)", 11, gris)
        + rect_node(ID, "zonaViaje", VIAJE, contenedor, "random", 0)
        + texto(ID, "lblViaje", VIAJE["x"], VIAJE["y"] - 18, "En viaje (cliente + taxi)", 11, gris)
        + rect_node(ID, "baseTaxis", BASE, contenedor, "arranged", BASE["n"])
        + texto(ID, "lblBase", BASE["x"], BASE["y"] + BASE["h"] + 4, "Base de taxis (libres)", 11, gris)
    )
    ini_main = s.index("<Name><![CDATA[plotEstable]]></Name>")
    fin_plot = s.index("</TimePlot>", ini_main) + len("</TimePlot>")
    s = s[:fin_plot] + markup + s[fin_plot:]

    # 2) Figuras de los agentes
    s = presentacion_agente(s, "Cliente", texto(ID, "figuraCliente", -6, -10, "●", 18, azul, True))
    s = presentacion_agente(s, "Taxi", texto(ID, "figuraTaxi", -18, -8, "■ TAXI", 11, naranja, True))

    # 3) Ubicaciones en los bloques
    s = poner_parametro(s, "fuente", "locationType", "self.LOCATION_NODE")
    s = poner_parametro(s, "fuente", "locationNode", "nodoEntrada")
    s = poner_parametro(s, "servicioTaxis", "entityLocationQueue", "zonaEspera")
    s = poner_parametro(s, "servicioTaxis", "entityLocationDelay", "zonaViaje")
    s = poner_parametro(s, "taxis", "homeNodes", "{ baseTaxis }")
    vx, vy = VIAJE["x"], VIAJE["y"]
    bx, by = BASE["x"], BASE["y"]
    s = poner_parametro(s, "taxis", "onSeize",
                        f"unit.jumpTo(uniform({vx + 20}, {vx + VIAJE['w'] - 40}), "
                        f"uniform({vy + 15}, {vy + VIAJE['h'] - 15}));")
    s = poner_parametro(s, "taxis", "onRelease",
                        f"unit.jumpTo(uniform({bx + 15}, {bx + BASE['w'] - 40}), "
                        f"uniform({by + 15}, {by + BASE['h'] - 15}));")
    return s


def main() -> None:
    import xml.etree.ElementTree as ET
    for contenedor, nombre in (("Presentation", "TaxisTaha_animado.alp"),
                               ("Shapes", "TaxisTaha_animado_alt.alp")):
        s = construir(contenedor)
        ET.fromstring(s.encode("utf-8"))  # verifica que el XML sea válido
        ruta = os.path.join(AQUI, "TaxisTaha", nombre)
        with open(ruta, "w", encoding="utf-8") as fh:
            fh.write(s)
        print("Escrito:", ruta)


if __name__ == "__main__":
    main()
