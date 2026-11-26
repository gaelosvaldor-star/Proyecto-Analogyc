# Guía de implementación en AnyLogic Desktop

Modelo animado de la compañía de taxis (Taha, Ej. 18.6-5 y 18.6-6) con la **Process Modeling
Library** y **Space Markup**. Con esta guía se arma **un solo modelo parametrizado** que cubre los
3 escenarios, cambiando solo tres parámetros.

> Probado conceptualmente con AnyLogic 8.x (PLE / University). Los nombres de propiedades pueden
> variar un poco entre versiones. Si alguna no aparece igual, búscala en la misma sección del panel
> *Properties*.

---

## 0. Crear el modelo

1. `File → New → Model`.
   - Nombre: `TaxisTaha`.
   - **Model time units: `hours`**. Todo el modelo trabaja en horas.
2. Se abre el agente `Main`. Todo lo que sigue se coloca en `Main`, salvo que se indique otro agente.

## 1. Parámetros y variables de `Main` (paleta *Agent*)

| Elemento | Nombre | Tipo | Valor por defecto | Uso |
|---|---|---|---|---|
| Parameter | `numTaxis` | `int` | `4` | `c`: 2 (E1) o 4 (E2, E3) |
| Parameter | `tasaLlamadas` | `double` | `16` | `λ` por hora: 8 (E1) o 16 (E2, E3) |
| Parameter | `limiteSistema` | `int` | `0` | `N`: 0 = sin límite (E1, E2); 10 (E3) |
| Parameter | `mediaViajeMin` | `double` | `12` | media del viaje en minutos |
| Parameter | `calentamiento` | `double` | `50` | horas de calentamiento que se eliminan |
| Variable | `llegadas` | `int` | `0` | llamadas después del calentamiento |
| Variable | `perdidos` | `int` | `0` | clientes rechazados después del calentamiento |
| Statistics | `statsWq` | Discrete | — | `Wq` de cada cliente (en horas) |
| Statistics | `statsLq` | Discrete | — | muestras de `Lq(t)` (promedio en el tiempo) |
| Statistics | `statsLs` | Discrete | — | muestras de `Ls(t)` |

Valores de los parámetros por escenario:

| Escenario | `numTaxis` | `tasaLlamadas` | `limiteSistema` |
|---|---|---|---|
| E1: compañía individual (M/M/2):(GD/∞/∞) | 2 | 8 | 0 |
| E2: consolidada (M/M/4):(GD/∞/∞) | 4 | 16 | 0 |
| E3: consolidada, lista ≤ 6 (M/M/4):(GD/10/∞) | 4 | 16 | 10 |

## 2. Tipos de agente

### 2.1 `Cliente`
`Process Modeling Library → Agent Type` (o el botón *New agent type* del `Source`).
- Nombre: `Cliente`. Animación 2D: figura de persona (*People → Person*), o 3D: *Person* de la galería.
- Variable dentro de `Cliente`: `tLlegada` (`double`, valor inicial `0`).

### 2.2 `Taxi`
- Nombre: `Taxi`. Animación: **3D Objects → Vehicles → Car** (o *Taxi* si tu versión lo incluye).
  Escala aproximada de 0.5 para que quepa en el layout 2D.
- Opcional: un `Oval` o `Rectangle` amarillo como figura 2D.

## 3. Space Markup (paleta *Space Markup*)

Dibuja en `Main`, de izquierda a derecha:

| Elemento | Nombre | Configuración |
|---|---|---|
| `PointNode` | `nodoEntrada` | Donde aparecen las llamadas (lado izquierdo). |
| `PointNode` | `nodoDesvio` | Abajo de la entrada: aquí van los clientes **perdidos** (E3). |
| `RectangularNode` | `zonaEspera` | **Lista de espera**. *Attractors…* → *Arranged*, crear **6 attractors** en fila (*Choose: number of attractors = 6*). En E1 y E2 la cola puede crecer más; los clientes extra se apilan en la zona. |
| `RectangularNode` | `baseTaxis` | **Base de los taxis**. *Attractors…* → 4 attractors (2 para E1). Ubicación *home* del `ResourcePool`. |
| `RectangularNode` | `zonaViaje` | Destino del viaje (a la derecha). Ubicación del cliente mientras viaja. |
| `Path` | `pathIda` | Conecta `baseTaxis` → `zonaViaje` (dibújalo de borde a borde para que se conecte). *Bidirectional*. |
| `Path` | `pathRegreso` | Conecta `zonaViaje` → `baseTaxis`, desplazado unos píxeles para que se vea el carril de regreso (opcional; `pathIda` bidireccional basta). |
| `Path` | `pathEntrada` | Conecta `nodoEntrada` → `zonaEspera`. |

Todos deben quedar en la **misma red** (*Network*). Al seleccionar un `Path`, sus extremos deben
verse conectados a los nodos.

Vista 3D (opcional): arrastra un `3D Window` y una `Camera`. Activa *Draw 3D* en los nodos y paths.

## 4. Diagrama de bloques (Process Modeling Library)

```
Source ──► SelectOutput ──T──► TimeMeasureStart ──► Service ──► TimeMeasureEnd ──► Sink
 (fuente)   (filtroLimite)        (tmsLlegada)    (servicioTaxis)  (tmeSalida)   (sinkAtendidos)
                 │F                                     ▲
                 ▼                                      │ (recursos)
            Sink (sinkPerdidos)                  ResourcePool (taxis)
```

### 4.1 `Source` → nombre `fuente`
- **Arrivals defined by:** `Rate`
- **Arrival rate:** `tasaLlamadas` `per hour` (8 o 16)
- **Location of arrival:** `Network / GIS node` → `nodoEntrada`
- **New agent:** `Cliente`
- **Actions → On exit:**
  ```java
  agent.tLlegada = time();
  if (time() >= calentamiento) llegadas++;
  ```

### 4.2 `SelectOutput` → nombre `filtroLimite`
- **Select True output:** `If condition is true`
- **Condition:**
  ```java
  limiteSistema == 0 || servicioTaxis.size() < limiteSistema
  ```
  `servicioTaxis.size()` es el número total de clientes en el `Service` (en lista + viajando), o sea
  `n`. En E3, cuando `n = 10` el cliente sale por **F**.
- Puerto **T** → `tmsLlegada`. Puerto **F** → `sinkPerdidos`.

### 4.3 `Sink` → nombre `sinkPerdidos`
- **Actions → On enter:**
  ```java
  if (time() >= calentamiento) perdidos++;
  ```
- Para la animación: antes de este `Sink` puedes poner un `MoveTo` hacia `nodoDesvio`, para que se
  vea al cliente "irse a otra empresa".

### 4.4 `TimeMeasureStart` → nombre `tmsLlegada`
Sin configuración adicional.

### 4.5 `ResourcePool` → nombre `taxis`
- **Resource type:** `Moving`
- **Capacity defined:** `Directly`; **Capacity:** `numTaxis` (2 o 4)
- **New resource unit:** `Taxi`
- **Speed:** `200` *meters per second*. Es solo animación: el movimiento **no** se suma al tiempo
  de servicio porque el `Service` no envía los recursos (ver 4.6).
- **Home location (nodes):** `baseTaxis`
- **Statistics:** marca *Enable utilization statistics* (o *Force statistics collection*).
- **Actions** (animación ilustrativa del viaje):
  - *On seize*: `unit.moveTo(zonaViaje);`
  - *On release*: `unit.moveTo(baseTaxis);`

### 4.6 `Service` → nombre `servicioTaxis`
- **Seize:** `units of the same pool`; **Resource pool:** `taxis`; **Number of units:** `1`
- **Queue capacity:** marca ✔ **Maximum queue capacity**. Si no, AnyLogic la limita a 100 y en
  E1 y E2 el modelo podría bloquearse.
- **Delay time:** `exponential(1.0 / mediaViajeMin)` **minutes**
  (la tasa en `exponential(λ)` va por minuto: media = 12 min).
- **Send seized resources:** ✘ (desmarcado, para no alterar el tiempo de servicio)
- **Agent location (queue):** `zonaEspera`
- **Agent location (delay):** `zonaViaje`
- **Queue discipline:** FIFO (por defecto)
- **Actions → On enter delay** (el cliente acaba de obtener un taxi):
  ```java
  if (agent.tLlegada >= calentamiento) statsWq.add(time() - agent.tLlegada);
  ```

### 4.7 `TimeMeasureEnd` → nombre `tmeSalida`
- **TimeMeasureStart objects:** `{ tmsLlegada }`
- El tiempo en sistema `Ws` queda en `tmeSalida.distribution` (y `tmeSalida.dataset`).

### 4.8 `Sink` → nombre `sinkAtendidos`
Sin configuración adicional.

## 5. Calentamiento y muestreo (paleta *Agent → Event*)

### 5.1 `Event` → `finCalentamiento`
- **Trigger type:** `Timeout`; **Mode:** `Occurs once`; **Occurrence time:** `calentamiento` (horas)
- **Action:**
  ```java
  statsWq.reset(); statsLq.reset(); statsLs.reset();
  tmeSalida.distribution.reset();
  taxis.resetStats();
  llegadas = 0; perdidos = 0;
  ```

### 5.2 `Event` → `muestreo` (promedios en el tiempo de Lq y Ls)
- **Trigger type:** `Timeout`; **Mode:** `Cyclic`; **First occurrence:** `calentamiento`;
  **Recurrence time:** `1` **minute**
- **Action:**
  ```java
  statsLq.add(servicioTaxis.queueSize());
  statsLs.add(servicioTaxis.size());
  ```
  El muestreo a intervalos regulares estima ∫L(t)dt / T. Con 1 minuto, el error es despreciable
  frente a viajes de 12 min.

## 6. Indicadores en vivo (copiar y pegar)

Usa elementos `Text` (con *Text* dinámico `=`) o `Bar Chart`/`Pie Chart` de la paleta *Analysis*.
Todas las medidas de tiempo se muestran en **minutos** (× 60, porque el modelo está en horas).

| Indicador | Expresión Java | Valor Taha E1 / E2 / E3 |
|---|---|---|
| `Wq` (min) | `String.format("Wq = %.2f min", statsWq.mean() * 60)` | 21.36 / 8.94 / 4.49 |
| `Ws` (min) | `String.format("Ws = %.2f min", tmeSalida.distribution.mean() * 60)` | 33.36 / 20.94 / 16.49 |
| `Lq` | `String.format("Lq = %.3f", statsLq.mean())` | 2.844 / 2.386 / 1.154 |
| `Ls` | `String.format("Ls = %.3f", statsLs.mean())` | 4.444 / 5.586 / 4.240 |
| Utilización | `String.format("Utilización = %.1f %%", taxis.utilization() * 100)` | 80.0 / 80.0 / 77.1 |
| % perdidos | `String.format("Perdidos = %.2f %%", llegadas > 0 ? 100.0 * perdidos / llegadas : 0)` | 0 / 0 / 3.57 |
| `λ_efec` | `String.format("λef = %.3f /h", (llegadas - perdidos) / Math.max(time() - calentamiento, 1e-9))` | 8 / 16 / 15.428 |
| Lista actual | `"En lista: " + servicioTaxis.queueSize()` | — |
| Taxis ocupados | `"Taxis ocupados: " + taxis.busy() + " / " + numTaxis` | — |
| Little (control) | `String.format("Ls/(λef·Ws) = %.3f", statsLs.mean() / ((llegadas - perdidos) / (time() - calentamiento) * tmeSalida.distribution.mean()))` | ≈ 1.000 |

## 7. Gráficas de tiempo (Unidad 3.1 y 3.3), paleta *Analysis → Time Plot*

### 7.1 `plotInstantaneo`: estado transitorio de las colas
- **Data:** agrega dos *Value*:
  - `Lq(t)`: `servicioTaxis.queueSize()`
  - `Taxis ocupados`: `taxis.busy()`
- **Time window:** `40` hours. **Sample data:** automáticamente cada `0.1` hours.
- Agrega una tercera *Value* constante con el valor analítico (`2.386` en E2) como línea de referencia.

### 7.2 `plotAcumulado`: convergencia al estado estable
- **Data** (*Value*):
  - `Wq promedio (min)`: `statsWq.count() > 0 ? statsWq.mean() * 60 : 0`
  - `Lq promedio`: `statsLq.count() > 0 ? statsLq.mean() : 0`
  - `Wq Taha (min)`: `8.94` (cambia según el escenario)
- **Time window:** la corrida completa (por ejemplo, `1050` hours).

> Para *ver* el transitorio, haz una corrida con `calentamiento = 0` y observa cómo `Lq(t)` y
> `Wq` acumulado suben desde 0 hasta la línea de Taha. En Python (`docs/graficas/transitorio_vs_estable.png`)
> se observó que **E3 se estabiliza en ~1–2 h** y **E1 y E2 en ~15–20 h** (ρ/c = 0.8 sin límite). Por eso
> el calentamiento es de 50 h.

### 7.3 Histograma de `Ws`
*Analysis → Histogram*, **Data:** `tmeSalida.distribution`.

## 8. Experimentos

1. **Simulation** (`Simulation: Main`): *Model time → Stop at specified time*: `1050` hours.
   Para la animación usa la velocidad ×1 a ×10. Para resultados, usa *virtual time*.
   *Randomness:* `Fixed seed` (por ejemplo, 1) para que la corrida sea reproducible.
2. **Escenarios:** crea tres experimentos *Simulation* (`E1`, `E2`, `E3`) cambiando solo
   `numTaxis`, `tasaLlamadas` y `limiteSistema` en la pestaña *Parameters*.
3. **Réplicas (Unidad 3.2):** experimento *Parameter Variation*, *Freeform*, con **10 o más
   réplicas** por escenario. *Randomness:* `Random seed` (semillas distintas). En
   *After simulation run* guarda `statsWq.mean()`, `statsLq.mean()`, etc. en un `Dataset` o
   en un archivo Excel. Si tu licencia PLE no permite réplicas, corre la *Simulation* cambiando
   manualmente la semilla (1, 2, …, 10) y anota los resultados en la tabla del README.
4. Compara los promedios y los IC al 95 % contra la tabla de Taha y contra
   `docs/resultados_validacion.md` (resultados de Python).

## 9. Lista de verificación final

- [ ] Las corridas de E1, E2 y E3 dan `Wq` dentro de ±5 % del libro (21.36 / 8.94 / 4.49 min).
- [ ] En E3, `% perdidos` ≈ 3.57 % y la lista de espera nunca muestra más de 6 clientes.
- [ ] La cola del `Service` tiene *Maximum queue capacity* marcado.
- [ ] La Ley de Little da ≈ 1.000.
- [ ] Las capturas de la animación 2D y 3D y de los Time Plots están en `docs/capturas/`.
