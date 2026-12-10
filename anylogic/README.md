# Modelo AnyLogic: `TaxisTaha/TaxisTaha.alp`

Esta carpeta contiene el modelo de AnyLogic que se entrega, su generador y su validador.

| Archivo | Para qué sirve |
|---|---|
| `TaxisTaha/TaxisTaha.alp` | **Modelo AnyLogic** guardado desde el programa en formato 8.9.10, después de ejecutar E1, E2 y E3. |
| `generar_alp.py` | Genera el modelo base desde Python. Al ejecutarlo reemplaza el `.alp`, incluidos los cambios guardados desde AnyLogic; conserva una copia antes de regenerar. |
| `validar_alp.py` | Revisa el `.alp` sin AnyLogic: XML, bloques, conectores, compilación del código Java con `javac` y una corrida que compara contra Taha. |
| `guia_implementacion_anylogic.md` | Guía paso a paso (sirve para agregar la animación con Space Markup o para rehacer el modelo a mano). |
| `TaxisTaha/RESULTADOS_ANYLOGIC.txt` | Registro de las tres corridas completadas en AnyLogic Desktop. |
| `TaxisTaha/evidencias/E3_finalizado.png` | Captura de E3 con estado **Finished**. |

## Cómo abrirlo

1. AnyLogic → `File → Open…` → selecciona `anylogic/TaxisTaha/TaxisTaha.alp`.
   - El archivo está guardado con **AnyLogic 8.9.10**; utiliza esa versión o una compatible con ese formato.
   - Si aparece un error al abrir o compilar, registra el mensaje completo antes de modificar el modelo.
2. En el panel *Projects*, haz clic derecho sobre un experimento → **Run**:
   - `E1_CompaniaIndividual`: c = 2, λ = 8, sin límite
   - `E2_Consolidada`: c = 4, λ = 16, sin límite
   - `E3_ListaLimitada`: c = 4, λ = 16, N = 10
3. Cada corrida dura **1050 h** de modelo: 50 h de calentamiento y 1000 h de estado estable. Usa el
   botón de velocidad (×10, ×100 o *virtual time*) para que termine rápido.
4. Al terminar, haz clic en las variables `WqMin`, `WsMin`, `LqProm`, `LsProm`, `utilizacionPct`,
   `perdidosPct` y `lambdaEf` para ver sus valores. Compáralos con la tabla del README principal.
   La función `teorico(k)` da el valor exacto de Taha para los parámetros de la corrida
   (k: 0 = Wq min, 1 = Lq, 2 = Ws min, 3 = Ls, 4 = utilización %, 5 = % perdidos).

## Qué trae el modelo

- **Agentes:** `Main`, `Cliente` (variable `tLlegada`) y `Taxi`.
- **Parámetros de Main:** `numTaxis`, `tasaLlamadas`, `limiteSistema` (0 = sin límite), `mediaViajeMin` y `calentamiento`.
- **Diagrama de flujo:** `fuente → filtroLimite → tmsLlegada → servicioTaxis (+ taxis) → tmeSalida → sinkAtendidos`,
  más `filtroLimite (F) → sinkPerdidos`.
  - `fuente`: llegadas Poisson con `exponential(tasaLlamadas)` en horas.
  - `filtroLimite`: deja pasar si `limiteSistema == 0 || nSis < limiteSistema`.
  - `servicioTaxis`: cola FIFO de capacidad máxima; viaje de `exponential(1.0 / mediaViajeMin)` minutos con 1 taxi del `ResourcePool` `taxis` (capacidad `numTaxis`).
- **Estadísticas** con eliminación del calentamiento: Wq, Ws, Lq y Ls (promedios en el tiempo), utilización, % perdidos y λ efectiva.
- **Gráficas:**
  - `plotTransitorio`: Lq(t) y taxis ocupados contra Lq teórico, en una ventana de 50 h (Unidad 3.1 y 3.3).
  - `plotEstable`: Wq acumulado contra Wq de Taha, % perdidos y utilización durante toda la corrida.

## Corridas comprobadas en AnyLogic Desktop

El **26 de noviembre de 2026** se abrió y compiló el modelo en **AnyLogic 8.9.10 Personal Learning Edition**.
E1, E2 y E3 completaron **1050 h** de modelo (50 h de calentamiento y 1000 h de observación),
con estado **Finished**, sin errores visibles de ejecución. Después se guardó el `.alp` desde AnyLogic.

| Experimento | Wq (min) | Ws (min) | Lq | Ls | Utilización (%) | Perdidos (%) |
|---|---:|---:|---:|---:|---:|---:|
| E1 | 21.026 | 32.900 | 2.769 | 4.334 | 78.244 | 0.000 |
| E2 | 9.091 | 21.107 | 2.401 | 5.572 | 79.294 | 0.000 |
| E3 | 4.459 | 16.573 | 1.145 | 4.255 | 77.755 | 3.526 |

Son valores visibles al finalizar **una corrida por escenario**, redondeados por la interfaz.
Las réplicas para la comparación estadística final siguen pendientes.
Consulta el [registro completo](TaxisTaha/RESULTADOS_ANYLOGIC.txt).

![E3 finalizado en AnyLogic](TaxisTaha/evidencias/E3_finalizado.png)

## Validación previa fuera de AnyLogic (`python3 anylogic/validar_alp.py`)

| Experimento | Wq (min) modelo | Taha | Lq modelo | Taha | % perdidos | Taha |
|---|---|---|---|---|---|---|
| E1 | 21.42 | 21.36 | 2.863 | 2.844 | 0 | 0 |
| E2 | 8.96 | 8.94 | 2.387 | 2.386 | 0 | 0 |
| E3 | 4.56 | 4.49 | 1.172 | 1.154 | 3.62 | 3.57 |

(El código Java extraído del `.alp`, ejecutado durante 20 000 h. La función `teorico(k)` reproduce a Taha con error < 0.2 %.)

## Animación (versión experimental, por probar en AnyLogic)

`agregar_animacion.py` toma el modelo que ya funciona (`TaxisTaha.alp`, guardado en 8.9.10) y crea
**dos variantes animadas**, sin modificar el original:

| Archivo | Diferencia |
|---|---|
| `TaxisTaha/TaxisTaha_animado.alp` | **Variante A**: probar primero |
| `TaxisTaha/TaxisTaha_animado_alt.alp` | **Variante B**: solo si la A da error al abrir |

Solo cambia cómo se guardan las posiciones fijas ("attractors") dentro de los nodos. Ese detalle del
formato 8.9 no se pudo verificar sin AnyLogic.

Qué agregan, debajo de las gráficas:
- `nodoEntrada`: donde aparece cada llamada.
- `zonaEspera`: lista de espera FIFO con 6 lugares.
- `zonaViaje`: clientes y taxis en viaje.
- `baseTaxis`: taxis libres.
- Cada cliente se ve como **●** azul y cada taxi como **■ TAXI** naranja. Al tomar un viaje, el taxi
  pasa a la zona de viaje; al terminar, regresa a la base.

Cómo probar:
1. Abre `TaxisTaha_animado.alp`, corre **E3_ListaLimitada** a velocidad ×1–×10 y observa la animación.
2. Si abre y se ve bien: guarda (`File → Save`) y toma capturas para `evidencias/`.
3. Si da error: anota el mensaje completo y prueba `TaxisTaha_animado_alt.alp`.
4. Las figuras 3D (persona y automóvil) se agregan a mano en AnyLogic: arrastra el objeto 3D dentro
   de los agentes `Cliente` y `Taxi`. AnyLogic copia los archivos `.dae` a la carpeta del modelo.

## Pendiente dentro de AnyLogic (animación)

El `.alp` todavía **no** incluye Space Markup ni la animación de clientes y taxis.
Para agregar la animación 2D/3D, sigue la guía, §3 y §4:

1. Dibuja `nodoEntrada` (PointNode), `zonaEspera` (RectangularNode con 6 attractors), `baseTaxis`,
   `zonaViaje` y los `Path` que los conectan.
2. En `fuente`, pon *Location of arrival* = `nodoEntrada`. En `servicioTaxis`, pon *Agent location (queue)* =
   `zonaEspera` y *Agent location (delay)* = `zonaViaje`. En `taxis`, pon *Home location* = `baseTaxis`.
3. Asigna la figura 3D de persona a `Cliente` y la de automóvil a `Taxi`.
4. Guarda con **File → Save** y sube la carpeta `TaxisTaha/` actualizada.
