# Conclusiones del proyecto de taxis

El modelo de varios servidores reproduce los ejemplos 18.6-5 y 18.6-6 de Taha.
Los taxis representan servidores y cada viaje es un servicio exponencial de media 12 minutos.
La animación 2D permite observar la cola FIFO, la ocupación de los taxis y su regreso a la base.

## Comparación de alternativas

| Alternativa | Wq analítico | Wq Python, media ± IC 95 % | Wq AnyLogic, una corrida |
|---|---:|---:|---:|
| E1: compañía individual, 2 taxis | 21.36 min | 21.55 ± 1.01 min | 21.0259 min |
| E2: central consolidada, 4 taxis | 8.94 min | 8.93 ± 0.35 min | 9.0910 min |
| E3: central consolidada, lista máxima de 6 | 4.49 min | 4.47 ± 0.07 min | 4.4593 min |

Consolidar las compañías reduce la espera analítica aproximadamente **58 %**, manteniendo
la capacidad total de cuatro taxis. Una cola común aprovecha la disponibilidad de la flota.
Limitar después la lista a seis clientes reduce la espera cerca de otro **50 %** y produce
una pérdida analítica de **3.57 %** de las llamadas.

La decisión depende del objetivo del servicio: **E2** es apropiado para aceptar todas las llamadas;
**E3** ofrece menor espera para los clientes admitidos a cambio del rechazo de una fracción de la demanda.
El resultado no incluye costos, ingresos ni una valoración económica de esos rechazos.

## Validación y alcance de los resultados

La simulación en Python usa **30 réplicas**, 50 h de calentamiento y 1000 h de observación por réplica.
Los errores reportados frente a Taha son menores al 2 % y las comparaciones de espera entre
alternativas muestran diferencias positivas con los IC al 95 % registrados en el proyecto.

En AnyLogic 8.9.10 se completó **una corrida de 1050 h por escenario**, con semilla fija 1.
La animación conserva los tiempos de espera del modelo base y el máximo de cola de E3 fue seis.
El movimiento usa el servicio ya sorteado, por lo que no añade tiempos de traslado ni sorteos.

Fuentes internas: [solución analítica paso a paso](solucion_analitica.md),
[validación estadística](resultados_validacion.md),
[registro de AnyLogic](../anylogic/TaxisTaha/RESULTADOS_ANYLOGIC.txt) y
[diagrama del proceso](diagrama_de_flujo.md).
