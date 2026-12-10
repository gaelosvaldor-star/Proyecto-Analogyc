#!/usr/bin/env python3
"""
Valida la lógica de colas de TaxisTaha_animado.alp.
Las pruebas nativas están registradas en TaxisTaha/RESULTADOS_ANYLOGIC.txt.

1. Que el archivo sea XML bien formado y tenga los bloques, conectores,
   parámetros, variables, funciones y experimentos esperados.
2. Que todos los nombres usados en el código Java existan (bloques, variables,
   parámetros, funciones).
3. Extrae las funciones y las acciones de la logica de colas del .alp, las
   inserta en un "arnés" que imita el comportamiento de Source, SelectOutput y
   Service, lo compila con `javac` y lo ejecuta para los 3 escenarios,
   comparando los indicadores con los valores exactos de Taha.

Requiere un JDK (javac/java) en el PATH.

Uso:
    python3 anylogic/validar_alp.py
    python3 anylogic/validar_alp.py ruta/al/modelo.alp
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

AQUI = os.path.dirname(os.path.abspath(__file__))
ALP = os.path.join(AQUI, "TaxisTaha", "TaxisTaha_animado.alp")
if len(sys.argv) > 1:  # permite validar otra variante: validar_alp.py ruta/al/modelo.alp
    ALP = os.path.abspath(sys.argv[1])

TAHA = {  # Wq (min), Lq, Ws (min), Ls, % perdidos
    "E1_CompaniaIndividual": (21.36, 2.844, 33.36, 4.444, 0.0),
    "E2_Consolidada": (8.94, 2.386, 20.94, 5.586, 0.0),
    "E3_ListaLimitada": (4.4886, 1.15421, 16.4886, 4.23984, 3.574),
}


def fallar(msg: str) -> None:
    print("ERROR:", msg)
    sys.exit(1)


def main() -> None:
    raiz = ET.parse(ALP).getroot()
    print("1) XML bien formado:", raiz.tag, raiz.attrib.get("AnyLogicVersion"))
    clases = {c.findtext("Name"): c for c in raiz.iter("ActiveObjectClass") if c.find("Id") is not None}
    for c in ("Main", "Cliente", "Taxi"):
        if c not in clases:
            fallar(f"falta el agente {c}")
    main_ = clases["Main"]

    bloques = {eo.findtext("Name"): eo for eo in main_.find("EmbeddedObjects")}
    esperado = {"fuente": "Source", "filtroLimite": "SelectOutput", "tmsLlegada": "TimeMeasureStart",
                "servicioTaxis": "Service", "tmeSalida": "TimeMeasureEnd", "sinkAtendidos": "Sink",
                "sinkPerdidos": "Sink", "taxis": "ResourcePool"}
    for n, cls in esperado.items():
        if n not in bloques or bloques[n].findtext("ActiveObjectClass/ClassName") != cls:
            fallar(f"bloque {n} ({cls}) ausente o con otra clase")
    print("   bloques:", ", ".join(f"{n}:{c}" for n, c in esperado.items()))

    conns = {(c.findtext("SourceEmbeddedObjectReference/ItemName"), c.findtext("SourceConnectableItemReference/ItemName"),
              c.findtext("TargetEmbeddedObjectReference/ItemName"), c.findtext("TargetConnectableItemReference/ItemName"))
             for c in main_.find("Connectors")}
    req = {("fuente", "out", "filtroLimite", "in"), ("filtroLimite", "outT", "tmsLlegada", "in"),
           ("filtroLimite", "outF", "sinkPerdidos", "in"), ("tmsLlegada", "out", "servicioTaxis", "in"),
           ("servicioTaxis", "out", "tmeSalida", "in"), ("tmeSalida", "out", "sinkAtendidos", "in")}
    if conns != req:
        fallar(f"conectores distintos a lo esperado: {conns ^ req}")
    print("   conectores: 6/6 correctos")

    ids = [e.text for e in raiz.iter("Id")]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        fallar(f"Ids duplicados: {dup}")
    print(f"   {len(ids)} Ids únicos")

    # --- extraer variables, parámetros, funciones y acciones ---
    params, variables = [], []
    for v in main_.find("Variables"):
        nombre, tipo = v.findtext("Name"), v.findtext("Properties/Type")
        valor = v.findtext("Properties/DefaultValue/Code") or v.findtext("Properties/InitialValue/Code")
        (params if v.get("Class") == "Parameter" else variables).append((nombre, tipo, valor))
    funciones = []
    for f in main_.find("Functions"):
        ps = ", ".join(f"{p.findtext('Type')} {p.findtext('Name')}" for p in f.findall("Parameter"))
        funciones.append((f.findtext("Name"), f.findtext("ReturnType"), ps, f.findtext("Body")))

    def accion(bloque: str, nombre: str) -> str:
        for p in bloques[bloque].find("Parameters"):
            if p.findtext("Name") == nombre:
                return p.findtext("Value/Code") or ""
        fallar(f"{bloque}.{nombre} no definido")

    acc = {
        "condicion": accion("filtroLimite", "condition"),
        "filtroOnEnter": accion("filtroLimite", "onEnter"),
        "filtroOnExitTrue": accion("filtroLimite", "onExitTrue"),
        "filtroOnExitFalse": accion("filtroLimite", "onExitFalse"),
        "servOnEnterDelay": accion("servicioTaxis", "onEnterDelay"),
        "servOnExit": accion("servicioTaxis", "onExit"),
    }
    llegadas_expr = accion("fuente", "interarrivalTime")
    servicio_expr = accion("servicioTaxis", "delayTime")
    capacidad_expr = accion("taxis", "capacity")
    print(f"   Source: {llegadas_expr} h | Service: {servicio_expr} min | ResourcePool: {capacidad_expr}")

    exps = {}
    for e in raiz.find("Model/Experiments"):
        if e.findtext("Name") not in TAHA: continue
        # AnyLogic guarda también los parámetros sin valor (= valor por defecto): se omiten
        exps[e.findtext("Name")] = {p.findtext("ParameterName"): p.findtext("ParameterValue/Code")
                                    for p in e.find("Parameters")
                                    if (p.findtext("ParameterValue/Code") or "").strip()}
    print("   experimentos:", exps)

    # El arnes ejecuta la logica DES extraida; la presentacion se prueba en AnyLogic.
    unidad = next(p for p in bloques['servicioTaxis'].find('Parameters') if p.findtext('Name') == 'delayTime').findtext('Value/Unit')
    if unidad != 'MINUTE':
        fallar(f"Service.delayTime debe usar MINUTE, encontrado: {unidad!r}")
    print("   Unidad del servicio: MINUTE (verificada en el .alp)")
    cliente_campos = "\n".join(
        f"{v.findtext('Properties/Type')} {v.findtext('Name')} = {v.findtext('Properties/InitialValue/Code')};"
        for v in clases['Cliente'].find('Variables'))
    # --- arnes Java ---
    campos = "\n".join(f"    {t} {n} = {v};" for n, t, v in params + variables)
    metodos = "\n".join(f"    {rt} {n}({ps}) {{\n{body}\n    }}" for n, rt, ps, body in funciones)
    asignar = "\n".join(f"        m.{n} = Main.parse{t.capitalize() if t != 'int' else 'Int'}(args, \"{n}\", m.{n});"
                        for n, t, _ in params)
    java = f"""
import java.util.*;

class Cliente {{ {cliente_campos} }}

public class Main {{
{campos}

    double reloj = 0;
    Random rng = new Random(12345);
    double time() {{ return reloj; }}
    double exponential(double tasa) {{ return -Math.log(1 - rng.nextDouble()) / tasa; }}

{metodos}

    // ---- acciones tomadas del .alp ----
    void filtroOnEnter(Cliente agent) {{ {acc['filtroOnEnter']} }}
    boolean condicion(Cliente agent) {{ return {acc['condicion']}; }}
    void filtroOnExitTrue(Cliente agent) {{ {acc['filtroOnExitTrue']} }}
    void filtroOnExitFalse(Cliente agent) {{ {acc['filtroOnExitFalse']} }}
    void servOnEnterDelay(Cliente agent) {{ {acc['servOnEnterDelay']} }}
    void servOnExit(Cliente agent) {{ {acc['servOnExit']} }}

    // ---- imitación de Source -> SelectOutput -> Service(ResourcePool) -> Sink ----
    double interllegada() {{ return {llegadas_expr}; }}             // horas
    double servicioHoras(Cliente agent) {{ return ({servicio_expr}) / 60.0; }}   // minutos -> horas
    int capacidad() {{ return {capacidad_expr}; }}

    void correr(double fin) {{
        PriorityQueue<double[]> ev = new PriorityQueue<>((a, b) -> Double.compare(a[0], b[0]));
        Map<Integer, Cliente> enViaje = new HashMap<>();
        ArrayDeque<Cliente> cola = new ArrayDeque<>();
        int ocupados = 0, sec = 0;
        ev.add(new double[]{{interllegada(), 0, -1}});
        while (!ev.isEmpty()) {{
            double[] e = ev.poll();
            if (e[0] > fin) break;
            reloj = e[0];
            if (e[1] == 0) {{                       // llegada
                ev.add(new double[]{{reloj + interllegada(), 0, -1}});
                Cliente a = new Cliente();
                filtroOnEnter(a);
                if (condicion(a)) {{
                    filtroOnExitTrue(a);
                    if (ocupados < capacidad()) {{
                        ocupados++; servOnEnterDelay(a);
                        enViaje.put(++sec, a); ev.add(new double[]{{reloj + servicioHoras(a), 1, sec}});
                    }} else cola.add(a);
                }} else filtroOnExitFalse(a);
            }} else {{                              // fin de viaje
                Cliente a = enViaje.remove((int) e[2]);
                servOnExit(a);
                if (!cola.isEmpty()) {{
                    Cliente b = cola.poll(); servOnEnterDelay(b);
                    enViaje.put(++sec, b); ev.add(new double[]{{reloj + servicioHoras(b), 1, sec}});
                }} else ocupados--;
            }}
        }}
        reloj = fin;
        actualizarIndicadores();
    }}

    static int parseInt(String[] a, String n, int d) {{
        for (String s : a) if (s.startsWith(n + "=")) return Integer.parseInt(s.substring(n.length() + 1));
        return d;
    }}
    static double parseDouble(String[] a, String n, double d) {{
        for (String s : a) if (s.startsWith(n + "=")) return Double.parseDouble(s.substring(n.length() + 1));
        return d;
    }}

    public static void main(String[] args) {{
        Main m = new Main();
{asignar}
        m.correr(Main.parseDouble(args, "horas", 20050));
        System.out.printf(Locale.US, "%.4f %.5f %.4f %.5f %.4f %.4f %.4f %.4f %.5f %.4f %.4f %.4f%n",
            m.WqMin, m.LqProm, m.WsMin, m.LsProm, m.perdidosPct, m.utilizacionPct, m.lambdaEf,
            m.teorico(0), m.teorico(1), m.teorico(2), m.teorico(3), m.teorico(5));
    }}
}}
"""
    if not shutil.which("javac"):
        fallar("no se encontró javac; instala un JDK para la prueba 3")
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "Main.java"), "w", encoding="utf-8") as fh:
            fh.write(java)
        r = subprocess.run(["javac", "-encoding", "UTF-8", "Main.java"], cwd=tmp, capture_output=True, text=True)
        if r.returncode != 0:
            print(java)
            fallar("el código Java del modelo no compila:\n" + r.stderr)
        print("\n2) Código Java del .alp compilado con javac: OK")

        print("\n3) Ejecución del código del modelo (20 000 h después de 50 h de calentamiento):")
        print(f"   {'experimento':24s}{'Wq min':>9s}{'Taha':>8s}{'Lq':>8s}{'Taha':>8s}{'Ws min':>9s}{'Taha':>8s}"
              f"{'Ls':>8s}{'Taha':>8s}{'%perd':>7s}{'Taha':>7s}  teorico(k) vs Taha")
        todo_ok = True
        for nombre, vals in exps.items():
            argv = [f"{k}={v}" for k, v in vals.items()]
            r = subprocess.run(["java", "-cp", tmp, "Main", *argv], capture_output=True, text=True)
            if r.returncode != 0:
                fallar(r.stderr)
            x = [float(t) for t in r.stdout.split()]
            wq, lq, ws, ls, perd, util, lam, t_wq, t_lq, t_ws, t_ls, t_perd = x
            tb = TAHA[nombre]
            err_sim = max(abs(wq - tb[0]) / tb[0], abs(lq - tb[1]) / tb[1], abs(ws - tb[2]) / tb[2],
                          abs(ls - tb[3]) / tb[3])
            err_teo = max(abs(t_wq - tb[0]) / tb[0], abs(t_lq - tb[1]) / tb[1], abs(t_ws - tb[2]) / tb[2],
                          abs(t_ls - tb[3]) / tb[3], abs(t_perd - tb[4]) / 100)
            ok = err_sim < 0.06 and err_teo < 0.005
            todo_ok &= ok
            print(f"   {nombre:24s}{wq:9.2f}{tb[0]:8.2f}{lq:8.3f}{tb[1]:8.3f}{ws:9.2f}{tb[2]:8.2f}"
                  f"{ls:8.3f}{tb[3]:8.3f}{perd:7.2f}{tb[4]:7.2f}  error {err_teo * 100:.2f} %"
                  f"  {'OK' if ok else 'REVISAR'}")
        print("\nRESULTADO:", "OK — el modelo es consistente con Taha" if todo_ok else "hay diferencias, revisar")
        sys.exit(0 if todo_ok else 1)


if __name__ == "__main__":
    main()

