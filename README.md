# Simulación de una compañía de taxis: líneas de espera con varios servidores

**Materia:** Simulación 2 · **Profesor:** Ricardo Medel · **Instituto Politécnico Nacional**
**Herramientas:** AnyLogic (modelo animado) y Python (validación estadística)
**Base:** Hamdy A. Taha, *Investigación de Operaciones*, 9a. ed., Ejemplos **18.6-5** (pág. 625) y **18.6-6** (pág. 629)

> **Avance actual.** El análisis teórico, la validación en Python, las gráficas, el diagrama de flujo
> y la guía técnica están disponibles. El **modelo AnyLogic**
> [`anylogic/TaxisTaha/TaxisTaha.alp`](anylogic/README.md) se abrió, compiló y ejecutó en
> **AnyLogic 8.9.10 Personal Learning Edition**: E1, E2 y E3 terminaron sus 1050 h sin errores visibles.
> Se subió la carpeta guardada desde el programa, con [resultados de las corridas](anylogic/TaxisTaha/RESULTADOS_ANYLOGIC.txt)
> y [captura de E3 finalizado](anylogic/TaxisTaha/evidencias/E3_finalizado.png).
> Siguen pendientes la animación con Space Markup y las réplicas en AnyLogic (ver [§6](#6-estado-y-pendientes-en-anylogic-desktop)).

---

## 1. Objetivos y relación con el temario

| Unidad | Requisito | Dónde se cubre |
|---|---|---|
| **4.2** (principal) | Línea de espera de **varios servidores** con animación en AnyLogic | `anylogic/TaxisTaha/TaxisTaha.alp` (animación pendiente) y `anylogic/guia_implementacion_anylogic.md` |
| **2** | Validación: simulado vs. resultados analíticos exactos del libro | `simulacion_python/validar_taha_des.py` → `docs/resultados_validacion.md` |
| **3.1** | Estado transitorio vs. estado estable | `docs/graficas/transitorio_vs_estable.png` |
| **3.2** | Análisis estadístico de estado estable (replicación/eliminación, IC 95 %) | sección 2 de la salida del script |
| **3.3** | Gráficas de tiempo: `Lq(t)`, `Wq`, utilización | `docs/graficas/transitorio_vs_estable.png` y Time Plots de AnyLogic |
| **3.4** | Comparación de sistemas alternativos | `docs/graficas/comparacion_escenarios.png` y sección 3 del script |

## 2. Enunciados del libro

### Ejemplo 18.6-5 (pág. 625): centrales separadas vs. central consolidada
Dos compañías de taxis prestan servicio a una comunidad. Cada compañía tiene **2 taxis** y ambas se
reparten el mercado por igual. Las llamadas llegan a la oficina de despachos de cada compañía a una
tasa promedio de **8 por hora** (Poisson). El tiempo promedio por viaje es de **12 minutos**
(exponencial, μ = 5 viajes/hora por taxi). Un inversionista compró las dos compañías y las va a
consolidar en una sola oficina de despachos. Desde el punto de vista de colas, **los taxis son los
servidores y el viaje es el servicio**.

### Ejemplo 18.6-6 (pág. 629): central consolidada con lista de espera limitada
No pueden conseguirse fondos para comprar más taxis. Para reducir el tiempo de espera, el despacho
avisa a los clientes nuevos de una demora excesiva **cuando la lista de espera llega a 6 clientes**, y
esos clientes buscan servicio en otra parte. El límite del sistema queda en **N = 6 + 4 = 10**:
modelo `(M/M/4):(GD/10/∞)` con λ = 16 y μ = 5.

## 3. Resultados exactos del libro (salida TORA)

### Figura 18.7: Ejemplo 18.6-5

| Medida | **Escenario 1**: una compañía `(M/M/2):(GD/∞/∞)` | **Escenario 2**: consolidada `(M/M/4):(GD/∞/∞)` |
|---|---|---|
| c | 2 | 4 |
| λ (llamadas/h) | 8.000 | 16.000 |
| μ (viajes/h) | 5.000 | 5.000 |
| λ_efec | 8.00 | 16.00 |
| p0 | 0.110 | 0.027 |
| Ls (clientes en el sistema) | 4.444 | 5.586 |
| Ws (horas) | 0.556 (≈ 33.36 min) | 0.349 (≈ 20.94 min) |
| Lq (clientes en espera) | 2.844 | 2.386 |
| Wq (horas) | 0.356 (≈ 21.36 min) | **0.149 (≈ 8.94 min)**: reducción de más del 50 % |

### Figura 18.8: Ejemplo 18.6-6 (Escenario 3: consolidada con N = 10)

| Medida | Valor |
|---|---|
| c / λ / μ | 4 / 16.00000 / 5.00000 |
| λ_efec | 15.42815 |
| ρ/c | 0.80000 |
| Ls | 4.23984 |
| Ws | 0.27481 h (≈ 16.49 min) |
| Lq | 1.15421 |
| Wq | 0.07481 h (≈ 4.49 min) |

| n | 0 | 1 | 2 | 3 | 4 | 5* | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| p_n | 0.03121 | 0.09986 | 0.15977 | 0.17043 | 0.13634 | 0.10907 | 0.08726 | 0.06981 | 0.05584 | 0.04468 | **0.03574** |

\* `p5` no venía en el resumen del enunciado del proyecto. Se calculó con la fórmula analítica.
`p10 = 0.03574`: el **3.57 % de las llamadas se pierde**.

El script vuelve a calcular todos estos valores con las fórmulas de Taha (sección 18.6) y confirma
que coinciden con lo impreso en el libro (diferencias < 1 %, debidas solo al redondeo de TORA).

## 4. Resultados de la simulación en Python (validación, Unidad 2 y 3.2)

Simulación de eventos discretos propia (`heapq` + `random`, sin librerías de simulación).
**30 réplicas × 1000 h**, eliminando **50 h** de calentamiento, con IC al 95 % (t de Student).
Detalle completo en [`docs/resultados_validacion.md`](docs/resultados_validacion.md).

| Medida | E1 simulado | E1 Taha | E2 simulado | E2 Taha | E3 simulado | E3 Taha |
|---|---|---|---|---|---|---|
| Wq (min) | 21.55 ± 1.01 | 21.36 | 8.93 ± 0.35 | 8.94 | 4.47 ± 0.07 | 4.49 |
| Ws (min) | 33.57 ± 1.03 | 33.36 | 20.94 ± 0.37 | 20.94 | 16.47 ± 0.11 | 16.49 |
| Lq | 2.876 ± 0.139 | 2.844 | 2.379 ± 0.094 | 2.386 | 1.147 ± 0.019 | 1.154 |
| Ls | 4.478 ± 0.144 | 4.444 | 5.573 ± 0.103 | 5.586 | 4.225 ± 0.028 | 4.240 |
| Utilización | 80.1 % | 80.0 % | 79.9 % | 80.0 % | 77.0 % | 77.1 % |
| % perdidos | 0 | 0 | 0 | 0 | 3.63 % ± 0.10 | 3.57 % |
| **Error máx. vs. Taha** | **1.13 %** | | **0.31 %** | | **1.62 %** | |

**Conclusión de la validación:** el error de todas las medidas contra el libro es menor al 2 %. En
20 de 21 casos, el IC al 95 % contiene el valor analítico. La excepción es `λ_efec` en E3, con 0.26 %
de error, lo esperable por azar con un 95 % de confianza.

### Comparación de alternativas (Unidad 3.4)

| Comparación | Diferencia en Wq (IC 95 %) | Conclusión |
|---|---|---|
| E1 − E2 (consolidar) | 12.6 ± 1.0 min | Consolidar reduce Wq **58 %** de forma significativa |
| E2 − E3 (limitar lista a 6) | 4.46 ± 0.30 min (t pareado, números aleatorios comunes) | Limitar reduce Wq otro **50 %**, a costa de perder **3.57 %** de las llamadas |

### Estado transitorio vs. estable (Unidad 3.1 y 3.3)
Partiendo del sistema vacío, **E3 llega al estado estable en ~1–2 h**, mientras que **E1 y E2
(ρ/c = 0.8, sin límite) tardan ~15–20 h**. El límite N = 10 acorta mucho el transitorio. Por eso se
usa un calentamiento de 50 h.

![Transitorio vs estable](docs/graficas/transitorio_vs_estable.png)
![Comparación de escenarios](docs/graficas/comparacion_escenarios.png)
![Probabilidades de estado E3](docs/graficas/probabilidades_estado_E3.png)

## 5. Estructura del proyecto

```
.
├── README.md                              ← este archivo
├── requirements.txt                       ← matplotlib (el motor de simulación solo usa la biblioteca estándar)
├── docs/
│   ├── diagrama_de_flujo.md               ← diagrama Mermaid + explicación paso a paso
│   ├── resultados_validacion.md           ← tablas generadas por el script
│   ├── resultados_validacion.csv          ← mismos resultados en CSV
│   └── graficas/
│       ├── transitorio_vs_estable.png     ← Unidad 3.1 / 3.3
│       ├── comparacion_escenarios.png     ← Unidad 3.4
│       └── probabilidades_estado_E3.png   ← p_n simulado vs. analítico vs. Taha
├── simulacion_python/
│   └── validar_taha_des.py                ← DES con heapq + validación + gráficas
└── anylogic/
    ├── README.md                          ← cómo abrir y correr el modelo
    ├── TaxisTaha/
    │   ├── TaxisTaha.alp                  ← guardado en AnyLogic 8.9.10; E1, E2 y E3 ejecutados
    │   ├── RESULTADOS_ANYLOGIC.txt         ← resultados observados de una corrida por escenario
    │   └── evidencias/
    │       └── E3_finalizado.png          ← captura de E3 con estado Finished
    ├── generar_alp.py                     ← genera el .alp
    ├── validar_alp.py                     ← valida el .alp (XML + javac + corrida vs. Taha)
    └── guia_implementacion_anylogic.md    ← paso a paso para AnyLogic Desktop
```

### Cómo ejecutar la validación
```bash
pip install -r requirements.txt
python3 simulacion_python/validar_taha_des.py            # corrida completa (~5 s)
python3 simulacion_python/validar_taha_des.py --rapido   # prueba corta
python3 simulacion_python/validar_taha_des.py --replicas 50 --horizonte 2000 --calentamiento 50
```
El script termina con código 0 si todas las medidas quedan dentro de ±5 % del libro (`--tolerancia`).

## 6. Estado y pendientes en AnyLogic Desktop

Ya hecho: el modelo `anylogic/TaxisTaha/TaxisTaha.alp` tiene los parámetros, los agentes `Cliente` y
`Taxi`, el diagrama de flujo completo (Source, SelectOutput, TimeMeasureStart, Service + ResourcePool,
TimeMeasureEnd y 2 Sink), las estadísticas con calentamiento, los dos Time Plots y los experimentos
E1, E2 y E3.

**Comprobado el 26 de noviembre de 2026:** los tres experimentos terminaron en AnyLogic 8.9.10.
Una corrida por escenario dio Wq = **21.026 min (E1), 9.091 min (E2) y 4.459 min (E3)**.
El [registro completo](anylogic/TaxisTaha/RESULTADOS_ANYLOGIC.txt) incluye las demás medidas.
Estos valores son de una corrida; la tabla de promedios de réplicas sigue pendiente.

| # | Tarea | Peso aprox. | Referencia |
|---|---|---|---|
| 1 | **Completado:** abrir, compilar y ejecutar E1, E2 y E3 en AnyLogic 8.9.10, sin errores visibles | 5 % | `anylogic/TaxisTaha/RESULTADOS_ANYLOGIC.txt` |
| 2 | Space Markup: `nodoEntrada`, `nodoDesvio`, `zonaEspera` (*Arranged*, 6 attractors), `baseTaxis`, `zonaViaje` y `Path`; asignarlos a `fuente`, `servicioTaxis` y `taxis` | 8 % | Guía §3–4 |
| 3 | Figuras 3D: persona para `Cliente` y automóvil para `Taxi`; ventana 3D | 3 % | Guía §2 |
| 4 | Parameter Variation con ≥ 10 réplicas por escenario; llenar la tabla AnyLogic vs. Taha vs. Python | 6 % | Guía §8 |
| 5 | Capturas de la animación 2D y 3D y de las gráficas (`docs/capturas/`); video corto de la corrida | 4 % | Guía §9 |
| 6 | Conclusiones finales y reporte (comparación de las 3 alternativas, recomendación al inversionista) | 4 % | — |

**Tabla por llenar con AnyLogic** (promedio de réplicas):

| Medida | E1 AnyLogic | E2 AnyLogic | E3 AnyLogic |
|---|---|---|---|
| Wq (min) | | | |
| Ws (min) | | | |
| Lq | | | |
| Ls | | | |
| Utilización | | | |
| % perdidos | | | |

## 7. Fórmulas usadas (Taha, §18.6)

`(M/M/c):(GD/∞/∞)`, con ρ = λ/μ y ρ/c < 1:

- p0 = [ Σ_{n=0}^{c−1} ρⁿ/n! + ρᶜ / (c!(1 − ρ/c)) ]⁻¹
- Lq = ρ^{c+1} / ((c−1)!(c−ρ)²) · p0
- Ls = Lq + ρ, Wq = Lq/λ, Ws = Wq + 1/μ

`(M/M/c):(GD/N/∞)`:

- pₙ = ρⁿ/n! · p0 para n ≤ c; pₙ = ρⁿ/(c! cⁿ⁻ᶜ) · p0 para c < n ≤ N
- λ_efec = λ(1 − p_N), Lq = Σ_{n=c+1}^{N} (n − c) pₙ, Ls = Lq + λ_efec/μ, Wq = Lq/λ_efec, Ws = Wq + 1/μ
