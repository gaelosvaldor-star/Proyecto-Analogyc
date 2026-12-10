# Modelo animado de taxis en AnyLogic

El archivo de entrega es **[TaxisTaha/TaxisTaha_animado.alp](TaxisTaha/TaxisTaha_animado.alp)**.
Se guardó, compiló y ejecutó en **AnyLogic 8.9.10 Personal Learning Edition**. El 8 de diciembre
de 2026, E1, E2 y E3 completaron 1050 horas sin errores visibles de ejecución.

## Abrir y ejecutar

1. `File → Open…` y selecciona `TaxisTaha_animado.alp`.
2. En *Projects*, haz clic derecho sobre **Demo_Animacion: Main → Run** para ver la animación.
3. Maximiza la ventana y ajusta el zoom. La demostración usa E3: cuatro taxis y seis lugares de espera.
4. Para resultados, ejecuta **E1_CompaniaIndividual**, **E2_Consolidada** o **E3_ListaLimitada**.
   Estas corridas usan tiempo virtual y terminan a las **1050 h**.
5. Al finalizar, la pestaña *Console* muestra una línea `RESULTADO` con los indicadores.

## Contenido de la animación 2D

- Clientes azules en la lista FIFO; taxis amarillos con indicador verde de pasajero.
- Taxis que recorren el circuito de calles durante el servicio y vuelven a la base al quedar libres.
- Space Markup: `nodoEntrada`, `nodoDesvio`, `zonaEspera`, `zonaViaje` y `baseTaxis`.
- Seis attractors de espera y cuatro lugares de estacionamiento con coordenadas dentro de sus nodos.
- Indicadores de clientes en cola, taxis ocupados, espera media y llamadas perdidas.
- `plotTransitorio` y `plotEstable`, con las referencias analíticas de Taha.

**Ruta de los taxis (corregida el 9 de diciembre de 2026).** La función `coordenada(eje)` del agente
`Taxi` lleva el taxi por el centro de las calles, en un solo sentido: base → calle inferior → calle
izquierda → calle superior → calle derecha → calle inferior → base. Antes subía en línea recta desde
la base hasta la calle superior: cruzaba la acera y la isla y parecía saltar entre las calles
paralelas. Además, cada tramo duraba 1/5 del viaje, así que la velocidad cambiaba. Ahora el avance
es proporcional a la distancia, con velocidad constante. `validar_presentacion.py` comprueba que
cada posición quede sobre una calle (o en la salida de la base) y nunca sobre la isla.

Los recorridos usan el tiempo de servicio ya sorteado. No agregan tiempo de traslado ni sorteos
aleatorios a la lógica de colas. En E1/E2 la cola puede superar seis clientes: los lugares visuales
se reutilizan y el contador conserva el total real. En E3, el límite de sistema es diez y la cola
máxima registrada fue **seis**.

## Parámetros y resultados nativos

| Experimento | Taxis | Llamadas/h | Límite del sistema |
|---|---:|---:|---:|
| E1_CompaniaIndividual | 2 | 8 | Sin límite |
| E2_Consolidada | 4 | 16 | Sin límite |
| E3_ListaLimitada / Demo_Animacion | 4 | 16 | 10 |

Servicio exponencial de media **12 minutos**; unidad del modelo **horas**. Las corridas usan
semilla fija 1, **50 h de calentamiento** y **1000 h de observación**.

| Medida | E1 | E2 | E3 |
|---|---:|---:|---:|
| Wq (min) | 21.0259 | 9.0910 | 4.4593 |
| Ws (min) | 32.9000 | 21.1069 | 16.5727 |
| Lq | 2.76907 | 2.40040 | 1.14485 |
| Ls | 4.33396 | 5.57203 | 4.25508 |
| Utilización (%) | 78.2444 | 79.2908 | 77.7557 |
| Perdidos (%) | 0.0000 | 0.0000 | 3.5260 |
| Cola máxima | 37 | 34 | 6 |

El [registro completo](TaxisTaha/RESULTADOS_ANYLOGIC.txt) contiene las líneas de consola.
Estos valores proceden de **una corrida nativa por escenario**. La [validación estadística en
Python](../docs/resultados_validacion.md) usa 30 réplicas por escenario e IC al 95 %.

## Archivos y comprobaciones

| Archivo | Función |
|---|---|
| `TaxisTaha/TaxisTaha_animado.alp` | Modelo animado con Demo_Animacion, E1, E2 y E3. |
| `TaxisTaha/TaxisTaha.alp` | Modelo base de referencia. |
| `agregar_animacion.py` | Regenera la animación desde el modelo base; conserva el base. |
| `generar_alp.py` | Genera el modelo base y reemplaza `TaxisTaha.alp` al ejecutarse. |
| `validar_alp.py` | Comprueba XML, conexiones, unidades y lógica Java contra Taha. |
| `validar_presentacion.py` | Comprueba attractors, gráficas y trayectoria Java de los taxis. |
| `TaxisTaha/VALIDACION_LOGICA.txt` | Salida del validador estadístico del archivo entregado. |
| `TaxisTaha/VALIDACION_PRESENTACION.txt` | Salida de la comprobación espacial y de movimiento. |
| `TaxisTaha/evidencias/E3_finalizado.png` | Captura histórica de E3 con el modelo base. |

```bash
pip install -r requirements.txt
python anylogic/validar_alp.py
python anylogic/validar_presentacion.py
```

Los validadores necesitan un JDK (`java` y `javac` en `PATH`). Para regenerar el modelo:

```bash
python anylogic/agregar_animacion.py
```

La opción `--output ruta.alp` permite generar una copia en otra ubicación.
La [guía técnica](guia_implementacion_anylogic.md) explica el funcionamiento del archivo entregado.
