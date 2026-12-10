# Guía técnica del modelo animado de taxis

Archivo: [`TaxisTaha/TaxisTaha_animado.alp`](TaxisTaha/TaxisTaha_animado.alp).
Versión comprobada: **AnyLogic 8.9.10 Personal Learning Edition**.

## 1. Ejecutar el modelo

Abre el archivo con `File → Open…`. En *Projects*, haz clic derecho en **Demo_Animacion: Main**
y elige **Run** para la presentación 2D. **E1_CompaniaIndividual**, **E2_Consolidada** y
**E3_ListaLimitada** ejecutan el mismo flujo en tiempo virtual y muestran sus cifras en *Console*.
Cada experimento termina a las 1050 horas de modelo.

| Escenario | `numTaxis` | `tasaLlamadas` (1/h) | `limiteSistema` |
|---|---:|---:|---:|
| E1 | 2 | 8 | 0: sin límite |
| E2 | 4 | 16 | 0: sin límite |
| E3 y Demo_Animacion | 4 | 16 | 10 |

Los otros parámetros son `mediaViajeMin = 12` y `calentamiento = 50` horas.
El modelo empieza vacío y usa semilla fija 1.

## 2. Agentes y flujo de proceso

**Main** contiene el proceso, el markup, los indicadores y las gráficas.
**Cliente** guarda `tLlegada`, `enViaje`, `inicioViaje` y `duracionViaje`.
**Taxi** guarda su `plaza` y la referencia a su `pasajero`.

```text
fuente → filtroLimite → tmsLlegada → servicioTaxis → tmeSalida → sinkAtendidos
                └── salida falsa → sinkPerdidos
                                   servicioTaxis usa ResourcePool taxis
```

- **fuente (Source):** interllegada `exponential(tasaLlamadas)` en horas.
- **filtroLimite (SelectOutput):** acepta si `limiteSistema == 0 || nSis < limiteSistema`.
  Registra las llegadas y cuenta los rechazos del escenario E3.
- **servicioTaxis (Service):** cola FIFO con capacidad máxima y una unidad del pool `taxis` por cliente.
  Su tiempo de servicio es `sortearViaje((Cliente)agent)`, con la unidad **MINUTE** guardada en el `.alp`.
- **taxis (ResourcePool):** capacidad `numTaxis`, agentes de tipo Taxi, base `baseTaxis`.
- **tmsLlegada / tmeSalida:** delimitan el tiempo en el sistema.
- **sinkAtendidos / sinkPerdidos:** retiran los clientes atendidos o rechazados.

## 3. Unidades y servicio

La unidad global es **Hour**. `sortearViaje` sortea una duración exponencial con media de 12 minutos,
devuelve esa duración al Service y almacena su equivalente en horas en `Cliente.duracionViaje`.
La trayectoria visual calcula su progreso con `time()`, `inicioViaje` y `duracionViaje`.

En el XML, `Service.delayTime` conserva `Value Class="CodeUnitValue"` y `Unit = MINUTE`.
El generador modifica el código del parámetro conservando su unidad. El validador comprueba
explícitamente esta configuración antes de ejecutar la comparación estadística.

## 4. Space Markup y figuras

| Elemento | Uso |
|---|---|
| `nodoEntrada` | Ubicación de las nuevas llamadas. |
| `nodoDesvio` | Referencia visual de la salida hacia otra central. |
| `zonaEspera` | Seis posiciones dispuestas en fila para la cola. |
| `zonaViaje` | Ubicación del cliente durante el servicio. |
| `baseTaxis` | Cuatro posiciones de estacionamiento. |

Los attractors se guardan con coordenadas de diseño absolutas dentro del rectángulo correspondiente.
AnyLogic obtiene sus desplazamientos relativos al construir el nodo.

La figura del cliente es azul. Al tomar un taxi se activa `enViaje` y el pasajero se representa
con un indicador verde en el automóvil. `onNewUnit` asigna una plaza al taxi; `onSeize` enlaza
al pasajero y `onRelease` libera esa referencia. La función `Taxi.coordenada(eje)` calcula
el desplazamiento de la figura por la escena y la devuelve a la base al quedar libre.

El movimiento es ilustrativo y utiliza el servicio existente: no añade tiempo ni consume
números aleatorios. En E1/E2 las figuras reutilizan los seis lugares si la cola crece;
el contador muestra el total real. En E3 la política de admisión limita la cola a seis clientes.

## 5. Estadísticas e indicadores

`integrar()` acumula las áreas bajo Lq(t), Ls(t) y taxis ocupados(t), considerando únicamente
el tiempo posterior al calentamiento. `actualizarIndicadores()` calcula los promedios.
Las esperas y permanencias se registran para clientes cuya llegada ocurre después del calentamiento.

| Indicador | Unidad / significado |
|---|---|
| `WqMin`, `WsMin` | Espera y tiempo en sistema, en minutos. |
| `LqProm`, `LsProm` | Clientes medios en cola y en el sistema. |
| `utilizacionPct` | Fracción media de taxis ocupados, en %. |
| `perdidosPct` | Fracción de llamadas rechazadas, en %. |
| `lambdaEf` | Llegadas aceptadas por hora. |
| `colaMaxima` | Máxima cola registrada durante la corrida completa. |
| `viajesVisuales`, `liberacionesVisuales` | Servicios iniciados y terminados, incluido el calentamiento. |

`plotTransitorio` muestra Lq(t), taxis ocupados y Lq teórico en una ventana de 50 h.
`plotEstable` muestra la convergencia de Wq, su referencia de Taha y los indicadores acumulados.
Antes de las 50 h, los indicadores de estado estable permanecen en cero.

## 6. Validación y reproducción

El 8 de diciembre de 2026, **E1, E2 y E3 finalizaron 1050 h en AnyLogic Desktop** sin errores visibles.
Wq fue **21.0259**, **9.0910** y **4.4593 min**, respectivamente. En E3, `colaMaxima = 6` y
`perdidosPct = 3.5260`. Consulta el [registro de consola](TaxisTaha/RESULTADOS_ANYLOGIC.txt).

Estas cifras son de una corrida nativa por escenario. El análisis con **30 réplicas e IC 95 %**
está documentado en [los resultados de Python](../docs/resultados_validacion.md).

Desde la raíz del repositorio:

```bash
pip install -r requirements.txt
python anylogic/validar_alp.py
python anylogic/validar_presentacion.py
python anylogic/agregar_animacion.py --output modelo_regenerado.alp
```

Los dos validadores requieren Python y un JDK en `PATH`. El primero verifica la lógica extraída
durante 20 000 h posteriores al calentamiento; el segundo verifica las posiciones, las dimensiones
de las gráficas y el código de trayectoria de los cuatro taxis.
