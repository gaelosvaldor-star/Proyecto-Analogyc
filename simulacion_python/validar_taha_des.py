#!/usr/bin/env python3
"""
Simulación 2 (Prof. Ricardo Medel, IPN) — Proyecto: Compañía de taxis
=====================================================================

Simulación de eventos discretos (DES) de líneas de espera con varios
servidores, validada contra Taha, *Investigación de Operaciones*, 9a. ed.:

  * Ejemplo 18.6-5 (pág. 625, Figura 18.7)
      - Escenario 1: compañía individual     (M/M/2):(GD/inf/inf), lambda=8,  mu=5
      - Escenario 2: compañía consolidada    (M/M/4):(GD/inf/inf), lambda=16, mu=5
  * Ejemplo 18.6-6 (pág. 629, Figura 18.8)
      - Escenario 3: consolidada con límite  (M/M/4):(GD/10/inf),  lambda=16, mu=5

Solo usa la biblioteca estándar (heapq, random, statistics, math) para el
motor de simulación; matplotlib se usa para las gráficas.

Cobertura del temario:
  * Unidad 2   -> validación: simulado vs. analítico (fórmulas) vs. libro (TORA)
  * Unidad 3.1 -> estado transitorio vs. estado estable (curvas de Welch)
  * Unidad 3.2 -> replicación/eliminación con intervalos de confianza al 95 %
  * Unidad 3.3 -> gráficas en el tiempo de Lq, Wq y utilización
  * Unidad 3.4 -> comparación de sistemas alternativos (IC de diferencias
                  con números aleatorios comunes)

Uso:
    python3 simulacion_python/validar_taha_des.py               # corrida completa
    python3 simulacion_python/validar_taha_des.py --rapido      # corrida corta de prueba
    python3 simulacion_python/validar_taha_des.py --replicas 50 --horizonte 2000
"""

from __future__ import annotations

import argparse
import csv
import heapq
import math
import os
import random
import statistics
import sys
from collections import deque
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_DOCS = os.path.join(RAIZ, "docs")
DIR_GRAFICAS = os.path.join(DIR_DOCS, "graficas")

# ---------------------------------------------------------------------------
# Escenarios y valores exactos del libro (Figuras 18.7 y 18.8, salida TORA)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Escenario:
    clave: str
    nombre: str
    notacion: str
    c: int            # número de taxis (servidores)
    lam: float        # llamadas por hora
    mu: float         # viajes por hora por taxi
    N: int | None     # límite del sistema (None = infinito)
    libro: dict = field(default_factory=dict)


ESCENARIOS = [
    Escenario(
        "E1", "Compañía individual", "(M/M/2):(GD/inf/inf)", 2, 8.0, 5.0, None,
        {"p0": 0.110, "Ls": 4.444, "Ws": 0.556, "Lq": 2.844, "Wq": 0.356,
         "lam_eff": 8.00},
    ),
    Escenario(
        "E2", "Consolidada", "(M/M/4):(GD/inf/inf)", 4, 16.0, 5.0, None,
        {"p0": 0.027, "Ls": 5.586, "Ws": 0.349, "Lq": 2.386, "Wq": 0.149,
         "lam_eff": 16.00},
    ),
    Escenario(
        "E3", "Consolidada, lista de espera <= 6", "(M/M/4):(GD/10/inf)", 4, 16.0, 5.0, 10,
        {"p0": 0.03121, "Ls": 4.23984, "Ws": 0.27481, "Lq": 1.15421,
         "Wq": 0.07481, "lam_eff": 15.42815, "p10": 0.03574},
    ),
]

# Probabilidades de estado del Escenario 3 tal como aparecen en la Figura 18.8.
# (p5 no se transcribió en el enunciado del proyecto; se calcula analíticamente.)
PN_LIBRO_E3 = {0: 0.03121, 1: 0.09986, 2: 0.15977, 3: 0.17043, 4: 0.13634,
               6: 0.08726, 7: 0.06981, 8: 0.05584, 9: 0.04468, 10: 0.03574}

# Valor t de Student (dos colas, 95 %) para gl = 1..30; para gl > 30 se usa 1.96
T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228,
       2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086,
       2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]


def t95(gl: int) -> float:
    if gl <= 0:
        return float("nan")
    return T95[gl - 1] if gl <= 30 else 1.96


# ---------------------------------------------------------------------------
# Solución analítica exacta (Taha, sección 18.6)
# ---------------------------------------------------------------------------


def analitico(c: int, lam: float, mu: float, N: int | None = None) -> dict:
    """Medidas de desempeño exactas de (M/M/c):(GD/N/inf).

    N = None corresponde a (M/M/c):(GD/inf/inf) (requiere rho/c < 1).
    """
    rho = lam / mu
    if N is None:
        if rho / c >= 1:
            raise ValueError("Sistema inestable: rho/c >= 1")
        suma = sum(rho ** n / math.factorial(n) for n in range(c))
        suma += rho ** c / (math.factorial(c) * (1 - rho / c))
        p0 = 1 / suma
        lq = rho ** (c + 1) / (math.factorial(c - 1) * (c - rho) ** 2) * p0
        lam_eff = lam
        p = {n: _pn(n, c, rho, p0) for n in range(0, 21)}
        p_perdida = 0.0
    else:
        # p_n sin normalizar, n = 0..N
        sin_norm = [_pn(n, c, rho, 1.0) for n in range(N + 1)]
        p0 = 1 / sum(sin_norm)
        p = {n: v * p0 for n, v in enumerate(sin_norm)}
        lq = sum((n - c) * p[n] for n in range(c + 1, N + 1))
        p_perdida = p[N]
        lam_eff = lam * (1 - p[N])
    wq = lq / lam_eff
    ws = wq + 1 / mu
    ls = lq + lam_eff / mu
    return {
        "p0": p0, "Lq": lq, "Wq": wq, "Ls": ls, "Ws": ws,
        "lam_eff": lam_eff, "util": lam_eff / (c * mu),
        "p_perdida": p_perdida, "pn": p,
    }


def _pn(n: int, c: int, rho: float, p0: float) -> float:
    if n <= c:
        return rho ** n / math.factorial(n) * p0
    return rho ** n / (math.factorial(c) * c ** (n - c)) * p0


# ---------------------------------------------------------------------------
# Motor de simulación de eventos discretos (heapq)
# ---------------------------------------------------------------------------

LLEGADA, SALIDA = 0, 1


def simular(esc: Escenario, horizonte: float, calentamiento: float, semilla: int,
            rejilla: list[float] | None = None, max_clientes_traza: int = 0) -> dict:
    """Simula una réplica del sistema de taxis.

    Flujo (idéntico al diagrama de flujo y al modelo de AnyLogic):
      llamada llega -> ¿sistema lleno (n >= N)? -> sí: cliente perdido (Sink perdidos)
                    -> no: entra; si hay taxi libre lo toma (Wq = 0),
                           si no, espera en cola FIFO
      fin de viaje  -> el taxi atiende al primero de la cola o queda libre.

    Las estadísticas de estado estable solo se acumulan para t > calentamiento
    (método de replicación/eliminación). Si se pasa `rejilla`, además se
    muestrean Lq(t), Ls(t) y taxis ocupados en esos instantes (para las curvas
    de estado transitorio), y se guarda Wq de los primeros `max_clientes_traza`
    clientes en orden de llegada.

    Se usan dos generadores independientes (llegadas y servicios) para poder
    aplicar números aleatorios comunes al comparar escenarios (Unidad 3.4).
    """
    rng_lleg = random.Random(semilla * 2 + 1)
    rng_serv = random.Random(semilla * 2 + 2)
    c, lam, mu, N = esc.c, esc.lam, esc.mu, esc.N

    eventos: list[tuple[float, int, int]] = []
    sec = 0  # desempate estable en el heap
    heapq.heappush(eventos, (rng_lleg.expovariate(lam), sec, LLEGADA))

    t_ant = 0.0
    n_sis = 0          # clientes en el sistema (Ls instantánea)
    ocupados = 0       # taxis ocupados
    cola: deque[tuple[float, int]] = deque()  # (instante de llegada, id cliente)

    # acumuladores (después del calentamiento)
    area_ls = area_lq = area_ocup = 0.0
    tiempo_en_estado: dict[int, float] = {}
    llegadas = perdidos = 0
    sum_wq = sum_ws = 0.0
    atendidos = 0

    # trazas para el análisis transitorio
    muestras_lq, muestras_ls, muestras_ocup = [], [], []
    idx_rejilla = 0
    wq_por_cliente: list[float] = []
    id_cliente = 0

    def acumular(t_ini: float, t_fin: float) -> None:
        nonlocal area_ls, area_lq, area_ocup
        a = max(t_ini, calentamiento)
        if t_fin <= a:
            return
        dt = t_fin - a
        area_ls += n_sis * dt
        area_lq += len(cola) * dt
        area_ocup += ocupados * dt
        tiempo_en_estado[n_sis] = tiempo_en_estado.get(n_sis, 0.0) + dt

    def iniciar_servicio(t: float, t_llegada: int | float, cid: int) -> None:
        nonlocal sec, sum_wq, sum_ws, atendidos
        servicio = rng_serv.expovariate(mu)
        sec += 1
        heapq.heappush(eventos, (t + servicio, sec, SALIDA))
        wq = t - t_llegada
        if t_llegada > calentamiento:
            sum_wq += wq
            sum_ws += wq + servicio
            atendidos += 1
        if cid < max_clientes_traza:
            wq_por_cliente[cid] = wq

    if max_clientes_traza:
        wq_por_cliente = [float("nan")] * max_clientes_traza

    while eventos:
        t, _, tipo = heapq.heappop(eventos)
        if t > horizonte:
            acumular(t_ant, horizonte)
            break

        # muestreo de la rejilla (estado vigente justo antes del evento)
        if rejilla is not None:
            while idx_rejilla < len(rejilla) and rejilla[idx_rejilla] < t:
                muestras_lq.append(len(cola))
                muestras_ls.append(n_sis)
                muestras_ocup.append(ocupados)
                idx_rejilla += 1

        acumular(t_ant, t)
        t_ant = t

        if tipo == LLEGADA:
            sec += 1
            heapq.heappush(eventos, (t + rng_lleg.expovariate(lam), sec, LLEGADA))
            cuenta = t > calentamiento
            if cuenta:
                llegadas += 1
            # SelectOutput: verificación del límite del sistema (Escenario 3)
            if N is not None and n_sis >= N:
                if cuenta:
                    perdidos += 1
                continue
            cid = id_cliente
            id_cliente += 1
            n_sis += 1
            if ocupados < c:
                ocupados += 1
                iniciar_servicio(t, t, cid)
            else:
                cola.append((t, cid))
        else:  # SALIDA: el taxi termina el viaje y regresa a la base
            n_sis -= 1
            if cola:
                t_lleg, cid = cola.popleft()   # disciplina FIFO
                iniciar_servicio(t, t_lleg, cid)
            else:
                ocupados -= 1

    if rejilla is not None:
        while idx_rejilla < len(rejilla):
            muestras_lq.append(len(cola))
            muestras_ls.append(n_sis)
            muestras_ocup.append(ocupados)
            idx_rejilla += 1

    duracion = horizonte - calentamiento
    total_estado = sum(tiempo_en_estado.values()) or 1.0
    return {
        "Lq": area_lq / duracion,
        "Ls": area_ls / duracion,
        "Wq": sum_wq / atendidos if atendidos else float("nan"),
        "Ws": sum_ws / atendidos if atendidos else float("nan"),
        "lam_eff": (llegadas - perdidos) / duracion,
        "util": area_ocup / (c * duracion),
        "p_perdida": perdidos / llegadas if llegadas else 0.0,
        "pn": {n: v / total_estado for n, v in sorted(tiempo_en_estado.items())},
        "traza_lq": muestras_lq, "traza_ls": muestras_ls, "traza_ocup": muestras_ocup,
        "traza_wq": wq_por_cliente,
    }


# ---------------------------------------------------------------------------
# Estadística de réplicas (Unidad 3.2)
# ---------------------------------------------------------------------------

METRICAS = ["Lq", "Wq", "Ls", "Ws", "lam_eff", "util", "p_perdida"]


def resumen(valores: list[float]) -> tuple[float, float]:
    """Media e intervalo de confianza (semiancho) al 95 % con t de Student."""
    n = len(valores)
    media = statistics.fmean(valores)
    if n < 2:
        return media, float("nan")
    s = statistics.stdev(valores)
    return media, t95(n - 1) * s / math.sqrt(n)


def error_pct(simulado: float, referencia: float) -> float:
    if referencia == 0:
        return 0.0 if abs(simulado) < 1e-12 else float("inf")
    return abs(simulado - referencia) / abs(referencia) * 100.0


# ---------------------------------------------------------------------------
# Gráficas (Unidades 3.1, 3.3 y 3.4)
# ---------------------------------------------------------------------------

COLORES = {"E1": "#2a6fdb", "E2": "#e07b00", "E3": "#1a9e5a"}


def media_movil(x: list[float], ventana: int) -> list[float]:
    """Suavizado de Welch: media móvil centrada con ventana 2w+1."""
    out = []
    for i in range(len(x)):
        w = min(ventana, i, len(x) - 1 - i)
        seg = x[i - w:i + w + 1]
        out.append(sum(seg) / len(seg))
    return out


def grafica_transitorio(analiticos: dict, args) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    horas = args.horas_transitorio
    paso = 0.1  # 6 minutos
    rejilla = [i * paso for i in range(1, int(horas / paso) + 1)]
    n_cli = args.clientes_transitorio

    fig, ejes = plt.subplots(2, 2, figsize=(13, 9))
    (ax_lq, ax_wq), (ax_util, ax_acum) = ejes

    for esc in ESCENARIOS:
        a = analiticos[esc.clave]
        acum_lq = [0.0] * len(rejilla)
        acum_ocup = [0.0] * len(rejilla)
        acum_wq = [0.0] * n_cli
        cnt_wq = [0] * n_cli
        for r in range(args.replicas_transitorio):
            res = simular(esc, horas, 0.0, 10_000 + r, rejilla=rejilla,
                          max_clientes_traza=n_cli)
            for i, v in enumerate(res["traza_lq"]):
                acum_lq[i] += v
            for i, v in enumerate(res["traza_ocup"]):
                acum_ocup[i] += v
            for i, v in enumerate(res["traza_wq"]):
                if not math.isnan(v):
                    acum_wq[i] += v
                    cnt_wq[i] += 1
        R = args.replicas_transitorio
        lq_t = [v / R for v in acum_lq]
        util_t = [v / (R * esc.c) for v in acum_ocup]
        wq_i = [acum_wq[i] / cnt_wq[i] * 60 if cnt_wq[i] else float("nan")
                for i in range(n_cli)]
        col = COLORES[esc.clave]
        etiqueta = f"{esc.clave} {esc.notacion}"

        ax_lq.plot(rejilla, lq_t, color=col, lw=1.4, label=etiqueta)
        ax_lq.axhline(a["Lq"], color=col, ls="--", lw=1)
        ax_util.plot(rejilla, util_t, color=col, lw=1.4, label=etiqueta)
        ax_util.axhline(a["util"], color=col, ls="--", lw=1)
        ax_wq.plot(range(1, n_cli + 1), media_movil(wq_i, 10), color=col, lw=1.4,
                   label=etiqueta)
        ax_wq.axhline(a["Wq"] * 60, color=col, ls="--", lw=1)

        # Promedio acumulado de Wq en una sola corrida larga (convergencia)
        largo = simular(esc, args.horizonte, 0.0, 77, max_clientes_traza=40_000)
        wq = [v for v in largo["traza_wq"] if not math.isnan(v)]
        acum, s = [], 0.0
        for k, v in enumerate(wq, 1):
            s += v
            acum.append(s / k * 60)
        ax_acum.plot(range(1, len(acum) + 1), acum, color=col, lw=1.2, label=etiqueta)
        ax_acum.axhline(a["Wq"] * 60, color=col, ls="--", lw=1)

    ax_lq.axvline(args.calentamiento_sugerido, color="gray", ls=":", lw=1.2)
    ax_lq.set(title=f"Lq(t): promedio de {args.replicas_transitorio} réplicas desde sistema vacío",
              xlabel="Tiempo (horas)", ylabel="Clientes en espera")
    ax_util.axvline(args.calentamiento_sugerido, color="gray", ls=":", lw=1.2)
    ax_util.set(title="Utilización de taxis u(t)", xlabel="Tiempo (horas)",
                ylabel="Fracción de taxis ocupados", ylim=(0, 1.05))
    ax_wq.set(title="Wq por número de cliente, promedio de réplicas (Welch, ventana 10)",
              xlabel="Cliente atendido n", ylabel="Wq (minutos)")
    ax_acum.set(title="Promedio acumulado de Wq en una corrida larga",
                xlabel="Clientes atendidos", ylabel="Wq acumulado (minutos)",
                xscale="log")
    for ax in ejes.flat:
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.suptitle("Unidad 3.1 / 3.3 — Estado transitorio vs. estado estable\n"
                 "(líneas punteadas = valor analítico de estado estable, Taha Fig. 18.7 y 18.8;"
                 " línea gris = fin del calentamiento sugerido)", fontsize=11)
    fig.tight_layout()
    ruta = os.path.join(DIR_GRAFICAS, "transitorio_vs_estable.png")
    fig.savefig(ruta, dpi=130)
    plt.close(fig)
    return ruta


def grafica_comparacion(resultados: dict, analiticos: dict) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    paneles = [
        ("Wq", "Wq (minutos)", 60), ("Ws", "Ws (minutos)", 60),
        ("Lq", "Lq (clientes)", 1), ("Ls", "Ls (clientes)", 1),
        ("util", "Utilización (%)", 100), ("p_perdida", "Clientes perdidos (%)", 100),
    ]
    fig, ejes = plt.subplots(2, 3, figsize=(14, 8))
    claves = [e.clave for e in ESCENARIOS]
    x = range(len(claves))
    ancho = 0.38
    for ax, (m, titulo, f) in zip(ejes.flat, paneles):
        sim = [resultados[k][m][0] * f for k in claves]
        ic = [resultados[k][m][1] * f for k in claves]
        ana = [analiticos[k][m] * f for k in claves]
        ax.bar([i - ancho / 2 for i in x], ana, ancho, color="#9aa5b1", label="Analítico / Taha")
        ax.bar([i + ancho / 2 for i in x], sim, ancho, yerr=ic, capsize=4,
               color=[COLORES[k] for k in claves], label="Simulado (IC 95 %)")
        for i, v in enumerate(sim):
            ax.text(i + ancho / 2, v + ic[i], f"{v:.2f}", ha="center", va="bottom", fontsize=8)
        ax.set_xticks(list(x), [f"{e.clave}\nc={e.c}, N={e.N or '∞'}" for e in ESCENARIOS])
        ax.set_title(titulo)
        ax.grid(axis="y", alpha=0.3)
    ejes.flat[0].legend(fontsize=8)
    fig.suptitle("Unidad 3.4 — Comparación de sistemas alternativos (Taha, Ej. 18.6-5 y 18.6-6)")
    fig.tight_layout()
    ruta = os.path.join(DIR_GRAFICAS, "comparacion_escenarios.png")
    fig.savefig(ruta, dpi=130)
    plt.close(fig)
    return ruta


def grafica_pn_e3(pn_sim: dict, pn_ana: dict) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = list(range(11))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([i - 0.27 for i in n], [pn_ana[i] for i in n], 0.27, color="#9aa5b1", label="Analítico")
    ax.bar(n, [PN_LIBRO_E3.get(i, float("nan")) for i in n], 0.27, color="#5b6b7b",
           label="Taha Fig. 18.8")
    ax.bar([i + 0.27 for i in n], [pn_sim.get(i, 0.0) for i in n], 0.27,
           color=COLORES["E3"], label="Simulado")
    ax.set(xticks=n, xlabel="n (clientes en el sistema)", ylabel="p_n",
           title="Escenario 3 (M/M/4):(GD/10/∞) — probabilidades de estado")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    ruta = os.path.join(DIR_GRAFICAS, "probabilidades_estado_E3.png")
    fig.savefig(ruta, dpi=130)
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--replicas", type=int, default=30)
    ap.add_argument("--horizonte", type=float, default=1000.0, help="horas por réplica")
    ap.add_argument("--calentamiento", type=float, default=50.0, help="horas eliminadas")
    ap.add_argument("--replicas-transitorio", type=int, default=300)
    ap.add_argument("--horas-transitorio", type=float, default=40.0)
    ap.add_argument("--clientes-transitorio", type=int, default=250)
    ap.add_argument("--calentamiento-sugerido", type=float, default=20.0)
    ap.add_argument("--tolerancia", type=float, default=5.0,
                    help="error %% máximo aceptado contra el libro")
    ap.add_argument("--rapido", action="store_true", help="corrida corta de prueba")
    ap.add_argument("--sin-graficas", action="store_true")
    args = ap.parse_args()
    if args.rapido:
        args.replicas, args.horizonte = 8, 300.0
        args.replicas_transitorio = 60

    os.makedirs(DIR_GRAFICAS, exist_ok=True)

    # ---- 1. Solución analítica y verificación de las tablas del libro -------
    analiticos = {e.clave: analitico(e.c, e.lam, e.mu, e.N) for e in ESCENARIOS}
    print("=" * 78)
    print("1) Fórmulas analíticas vs. valores impresos en Taha (TORA)")
    print("=" * 78)
    for e in ESCENARIOS:
        a = analiticos[e.clave]
        print(f"\n{e.clave} {e.nombre} {e.notacion}  c={e.c} λ={e.lam} μ={e.mu}")
        for m, v_libro in e.libro.items():
            v = a["p_perdida"] if m == "p10" else a[m]
            print(f"   {m:8s} analítico={v:9.5f}   libro={v_libro:9.5f}   "
                  f"dif={error_pct(v, v_libro):5.2f} %")
    print("\n   p_n del Escenario 3 (analítico vs. Figura 18.8):")
    for n in range(11):
        libro = PN_LIBRO_E3.get(n)
        txt = f"{libro:.5f}" if libro is not None else "  (no transcrito)"
        print(f"     p{n:<2d} = {analiticos['E3']['pn'][n]:.5f}   libro = {txt}")

    # ---- 2. Simulación por replicación/eliminación (Unidad 3.2) -------------
    print("\n" + "=" * 78)
    print(f"2) Simulación DES: {args.replicas} réplicas × {args.horizonte:g} h, "
          f"calentamiento {args.calentamiento:g} h")
    print("=" * 78)
    crudos: dict[str, list[dict]] = {}
    resultados: dict[str, dict] = {}
    for e in ESCENARIOS:
        corridas = [simular(e, args.horizonte, args.calentamiento, semilla=r)
                    for r in range(args.replicas)]
        crudos[e.clave] = corridas
        resultados[e.clave] = {m: resumen([c[m] for c in corridas]) for m in METRICAS}

    filas_csv = []
    todo_ok = True
    for e in ESCENARIOS:
        a, s = analiticos[e.clave], resultados[e.clave]
        print(f"\n{e.clave} {e.nombre} {e.notacion}")
        print(f"   {'métrica':10s}{'simulado':>11s}{'± IC95':>10s}{'analítico':>11s}"
              f"{'libro':>10s}{'error %':>9s}  ¿IC cubre?")
        for m in METRICAS:
            media, semi = s[m]
            ref = a[m]
            clave_libro = "p10" if m == "p_perdida" else m
            libro = e.libro.get(clave_libro)
            err = error_pct(media, libro if libro is not None else ref)
            cubre = (media - semi) <= ref <= (media + semi) if not math.isnan(semi) else False
            # p_perdida en E1/E2 es 0 exacto: no aplica el criterio de error relativo
            if ref == 0:
                err, cubre = 0.0, True
            ok = err <= args.tolerancia
            todo_ok &= ok
            print(f"   {m:10s}{media:11.5f}{semi:10.5f}{ref:11.5f}"
                  f"{(f'{libro:10.5f}' if libro is not None else '         -')}"
                  f"{err:8.2f} %  {'sí' if cubre else 'no'}{'' if ok else '  <-- REVISAR'}")
            filas_csv.append({
                "escenario": e.clave, "modelo": e.notacion, "metrica": m,
                "simulado_media": f"{media:.6f}", "ic95_semiancho": f"{semi:.6f}",
                "analitico": f"{ref:.6f}",
                "taha_libro": "" if libro is None else f"{libro:.6f}",
                "error_pct": f"{err:.3f}", "ic_cubre_analitico": cubre,
            })

    # p_n simulado del escenario 3 (promedio de réplicas)
    pn_sim_e3 = {n: statistics.fmean(c["pn"].get(n, 0.0) for c in crudos["E3"])
                 for n in range(11)}
    print("\n   p_n Escenario 3 — simulado vs. analítico:")
    for n in range(11):
        print(f"     p{n:<2d} sim={pn_sim_e3[n]:.5f}  analítico={analiticos['E3']['pn'][n]:.5f}")

    # ---- 3. Comparación de alternativas (Unidad 3.4) ------------------------
    print("\n" + "=" * 78)
    print("3) Comparación de sistemas alternativos (IC 95 % de la diferencia)")
    print("=" * 78)
    comparaciones = []

    def comparar(k1: str, k2: str, m: str, pareado: bool) -> None:
        x = [c[m] for c in crudos[k1]]
        y = [c[m] for c in crudos[k2]]
        if pareado:  # números aleatorios comunes: IC t pareado
            d = [a - b for a, b in zip(x, y)]
            media, semi = resumen(d)
            metodo = "t pareado (NAC)"
        else:        # Welch (varianzas distintas, réplicas independientes)
            vx, vy = statistics.variance(x), statistics.variance(y)
            nx, ny = len(x), len(y)
            se = math.sqrt(vx / nx + vy / ny)
            gl = (vx / nx + vy / ny) ** 2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
            media = statistics.fmean(x) - statistics.fmean(y)
            semi = t95(int(gl)) * se
            metodo = "Welch"
        signif = not (media - semi <= 0 <= media + semi)
        conclusion = (f"{k1} > {k2}" if media > 0 else f"{k1} < {k2}") if signif else "sin diferencia"
        print(f"   {m:4s} {k1}-{k2}: {media * 60:8.3f} ± {semi * 60:6.3f} min  [{metodo}]  -> {conclusion}")
        comparaciones.append((m, k1, k2, media, semi, metodo, conclusion))

    comparar("E1", "E2", "Wq", pareado=False)
    comparar("E2", "E3", "Wq", pareado=True)
    comparar("E1", "E3", "Wq", pareado=False)
    comparar("E2", "E3", "Ws", pareado=True)
    red_12 = 1 - analiticos["E2"]["Wq"] / analiticos["E1"]["Wq"]
    red_23 = 1 - analiticos["E3"]["Wq"] / analiticos["E2"]["Wq"]
    print(f"\n   Reducción analítica de Wq E1->E2: {red_12 * 100:.1f} %  "
          f"(el libro dice 'más del 50 %')")
    print(f"   Reducción analítica de Wq E2->E3: {red_23 * 100:.1f} %  "
          f"a costa de perder {analiticos['E3']['p_perdida'] * 100:.2f} % de las llamadas")

    # ---- 4. Archivos de salida ---------------------------------------------
    ruta_csv = os.path.join(DIR_DOCS, "resultados_validacion.csv")
    with open(ruta_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas_csv[0].keys()))
        w.writeheader()
        w.writerows(filas_csv)
    escribir_reporte_md(args, analiticos, resultados, pn_sim_e3, comparaciones, red_12, red_23)

    if not args.sin_graficas:
        print("\nGenerando gráficas…")
        print("  ", grafica_comparacion(resultados, analiticos))
        print("  ", grafica_pn_e3(pn_sim_e3, analiticos["E3"]["pn"]))
        print("  ", grafica_transitorio(analiticos, args))

    print(f"\nCSV: {ruta_csv}")
    print(f"Reporte: {os.path.join(DIR_DOCS, 'resultados_validacion.md')}")
    print("\nVALIDACIÓN:", "OK — todos los errores <= "
          f"{args.tolerancia:g} %" if todo_ok else "hay métricas fuera de tolerancia")
    return 0 if todo_ok else 1


def escribir_reporte_md(args, analiticos, resultados, pn_sim_e3, comparaciones, red_12, red_23):
    nombres = {"Lq": "Lq (clientes)", "Wq": "Wq (h)", "Ls": "Ls (clientes)", "Ws": "Ws (h)",
               "lam_eff": "λ efectiva (1/h)", "util": "Utilización", "p_perdida": "% perdidos (p10)"}
    L = ["# Resultados de validación (generado por `validar_taha_des.py`)", "",
         f"Configuración: **{args.replicas} réplicas** × **{args.horizonte:g} h**, "
         f"calentamiento eliminado **{args.calentamiento:g} h**, IC al 95 % (t de Student).", ""]
    for e in ESCENARIOS:
        a, s = analiticos[e.clave], resultados[e.clave]
        L += [f"## {e.clave} — {e.nombre} `{e.notacion}` (c={e.c}, λ={e.lam:g}, μ={e.mu:g})", "",
              "| Métrica | Simulado ± IC95 | Analítico | Taha | Error % vs. Taha |",
              "|---|---|---|---|---|"]
        for m in METRICAS:
            media, semi = s[m]
            libro = e.libro.get("p10" if m == "p_perdida" else m)
            ref = libro if libro is not None else a[m]
            err = 0.0 if a[m] == 0 else error_pct(media, ref)
            L.append(f"| {nombres[m]} | {media:.4f} ± {semi:.4f} | {a[m]:.4f} | "
                     f"{'' if libro is None else f'{libro:.4f}'} | {err:.2f} |")
        L.append("")
    L += ["## Probabilidades de estado, Escenario 3", "",
          "| n | Simulado | Analítico | Taha Fig. 18.8 |", "|---|---|---|---|"]
    for n in range(11):
        lb = PN_LIBRO_E3.get(n)
        L.append(f"| {n} | {pn_sim_e3[n]:.5f} | {analiticos['E3']['pn'][n]:.5f} | "
                 f"{'—' if lb is None else f'{lb:.5f}'} |")
    L += ["", "## Comparación de alternativas (Unidad 3.4)", "",
          "| Métrica | Diferencia | Media (min) | IC95 (min) | Método | Conclusión |",
          "|---|---|---|---|---|---|"]
    for m, k1, k2, media, semi, metodo, concl in comparaciones:
        L.append(f"| {m} | {k1} − {k2} | {media * 60:.3f} | ± {semi * 60:.3f} | {metodo} | {concl} |")
    L += ["", f"- Reducción analítica de Wq al consolidar (E1→E2): **{red_12 * 100:.1f} %**.",
          f"- Reducción adicional al limitar la lista a 6 (E2→E3): **{red_23 * 100:.1f} %**, "
          f"perdiendo **{analiticos['E3']['p_perdida'] * 100:.2f} %** de las llamadas.", "",
          "Gráficas: `docs/graficas/transitorio_vs_estable.png`, "
          "`docs/graficas/comparacion_escenarios.png`, `docs/graficas/probabilidades_estado_E3.png`.", ""]
    with open(os.path.join(DIR_DOCS, "resultados_validacion.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))


if __name__ == "__main__":
    sys.exit(main())
