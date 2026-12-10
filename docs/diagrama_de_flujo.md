# Diagrama de flujo del sistema de taxis

Modelo de colas con **varios servidores**: los *taxis* son los servidores y el *viaje* es el servicio
(Taha, Ej. 18.6-5 y 18.6-6). El mismo flujo sirve para los tres escenarios; solo cambian los parámetros:

| Parámetro | Escenario 1 | Escenario 2 | Escenario 3 |
|---|---|---|---|
| Taxis `c` | 2 | 4 | 4 |
| Tasa de llamadas `λ` (por hora) | 8 | 16 | 16 |
| Tiempo medio de viaje `1/μ` | 12 min | 12 min | 12 min |
| Límite del sistema `N` | ∞ | ∞ | 10 (4 en viaje + 6 en lista) |
| Notación Kendall-Taha | (M/M/2):(GD/∞/∞) | (M/M/4):(GD/∞/∞) | (M/M/4):(GD/10/∞) |

## 1. Diagrama (Mermaid)

```mermaid
flowchart TD
    A([Inicio de la simulación<br/>t = 0, sistema vacío<br/>c taxis libres en la base]) --> B

    B[["Generar llamada<br/>tiempo entre llegadas ~ Exp(λ)<br/>λ = 8 o 16 por hora"]] --> C{"¿Hay límite N?<br/>(Escenario 3)"}

    C -- "No (E1, E2)" --> E
    C -- "Sí (E3)" --> D{"¿Clientes en el sistema<br/>n menor que N = 10?"}
    D -- "No: lista de espera llena (6)" --> P[/"Despachador informa demora excesiva<br/>Cliente PERDIDO<br/>perdidos++"/]
    P --> SP([Sink: perdidos])

    D -- "Sí" --> E["Registrar tLlegada = time()<br/>n = n + 1 (TimeMeasureStart)"]
    E --> F{"¿Hay taxi libre?<br/>ocupados menor que c"}

    F -- "Sí" --> H
    F -- "No" --> G["Esperar en la lista FIFO<br/>(cola del bloque Service)"]
    G --> G2{"¿Se liberó un taxi y el cliente<br/>es el primero de la lista?"}
    G2 -- "No" --> G
    G2 -- "Sí" --> H

    H["Asignar taxi (seize de ResourcePool)<br/>ocupados = ocupados + 1<br/>Wq = time() - tLlegada"] --> I
    I[["Viaje de servicio<br/>duración ~ Exp(media 12 min)<br/>taxi recorre la trayectoria visual"]] --> J
    J["Fin del viaje: liberar taxi (release)<br/>Ws = time() - tLlegada (TimeMeasureEnd)<br/>n = n - 1"] --> K{"¿Hay clientes<br/>en la lista?"}
    K -- "Sí" --> H2["El taxi toma al primero de la lista<br/>(FIFO)"]
    H2 --> H
    K -- "No" --> L["El taxi regresa a la base<br/>ocupados = ocupados - 1"]
    J --> SA([Sink: atendidos])

    B -. "la siguiente llamada se programa<br/>en cuanto llega la actual" .-> B
```

> Vista en GitHub: el bloque `mermaid` se dibuja automáticamente. En VS Code, usa la extensión
> *Markdown Preview Mermaid Support*.

## 2. Explicación paso a paso

1. **Inicio.** En `t = 0` el sistema está vacío: `n = 0` clientes y los `c` taxis están en la base.
   Por eso las primeras horas son **estado transitorio** (Unidad 3.1): `Lq` y `Wq` arrancan en 0 y
   suben hasta su valor de estado estable.
2. **Llegada de llamadas.** Las llamadas siguen un proceso de Poisson con tasa `λ`. Entonces el
   tiempo entre llamadas es exponencial con media `1/λ`: 7.5 min si `λ = 8` y 3.75 min si `λ = 16`.
   Al llegar una llamada se programa la siguiente.
3. **Verificación del límite (solo Escenario 3).** Si ya hay `n = N = 10` clientes en el sistema
   (4 viajando y 6 en lista), el despachador avisa de la demora y el cliente se va a otra empresa.
   Ese cliente **se pierde** y se cuenta en `perdidos`. Por PASTA (las llegadas Poisson ven
   promedios de tiempo), la fracción perdida es `p10 = 0.03574`, de modo que
   `λ_efec = λ(1 − p10) = 15.428`. En los Escenarios 1 y 2, `N = ∞` y nadie se pierde.
4. **Registro de la llegada.** Se guarda `tLlegada = time()` en el agente `Cliente`
   (`TimeMeasureStart` en AnyLogic) y se incrementa `n`.
5. **¿Hay taxi libre?** Si `ocupados < c`, el cliente toma un taxi de inmediato y su `Wq = 0`.
   Si no, entra a la **lista de espera FIFO**: el primero en llamar es el primero en ser atendido.
6. **Asignación del taxi.** En el momento del *seize* se calcula `Wq = time() − tLlegada`.
7. **Viaje (servicio).** El taxi se ocupa durante un tiempo `Exp(μ)` con media de 12 min
   (`μ = 5` viajes/h). En la animación, el taxi recorre una trayectoria calculada con la duración del servicio.
8. **Liberación.** Al terminar el viaje se calcula `Ws = time() − tLlegada` (`TimeMeasureEnd`),
   el cliente sale por el `Sink` de atendidos y `n` disminuye en 1. Si hay clientes en la lista,
   el taxi toma al primero (paso 6). Si no, regresa a la base y `ocupados` disminuye en 1.
9. **Estadísticas.** Al terminar el periodo de calentamiento se reinician los acumuladores y se miden:

   | Medida | Cómo se calcula en la simulación |
   |---|---|
   | `Lq` | promedio en el tiempo del tamaño de la lista: (1/T) ∫ Lq(t) dt |
   | `Ls` | promedio en el tiempo de `n(t)` |
   | `Wq` | promedio de `Wq` de los clientes atendidos |
   | `Ws` | promedio de `Ws` de los clientes atendidos |
   | `λ_efec` | (llegadas − perdidos) / T |
   | Utilización | promedio en el tiempo de `ocupados(t) / c`; el valor teórico es `λ_efec / (c μ)` |
   | % perdidos | perdidos / llegadas ≈ `p_N` |

   Verificación interna (Ley de Little): `Ls = λ_efec · Ws` y `Lq = λ_efec · Wq`.

## 3. Correspondencia con los bloques de AnyLogic

| Paso del diagrama | Bloque / elemento AnyLogic |
|---|---|
| 2. Llegadas | `Source` (`Rate` = 8 o 16 *per hour*), nuevo agente `Cliente` |
| 3. Límite N | `SelectOutput` (condición `limiteSistema == 0 \|\| nSis < limiteSistema`) |
| 3. Perdidos | `Sink` `sinkPerdidos` |
| 4. Registro | `TimeMeasureStart` `tmsLlegada` |
| 5–8. Cola + viaje | `Service` `servicioTaxis` (cola FIFO de capacidad máxima + delay `exponential(1.0/12)` min) |
| Taxis | `ResourcePool` `taxis` (`Capacity` = 2 o 4), agente `Taxi` |
| 8. Fin | `TimeMeasureEnd` `tmeSalida` → `Sink` `sinkAtendidos` |

Detalle completo: [`anylogic/guia_implementacion_anylogic.md`](../anylogic/guia_implementacion_anylogic.md).

