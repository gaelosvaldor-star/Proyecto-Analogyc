# Resultados de validación (generado por `validar_taha_des.py`)

Configuración: **30 réplicas** × **1000 h**, calentamiento eliminado **50 h**, IC al 95 % (t de Student).

## E1 — Compañía individual `(M/M/2):(GD/inf/inf)` (c=2, λ=8, μ=5)

| Métrica | Simulado ± IC95 | Analítico | Taha | Error % vs. Taha |
|---|---|---|---|---|
| Lq (clientes) | 2.8762 ± 0.1391 | 2.8444 | 2.8440 | 1.13 |
| Wq (h) | 0.3592 ± 0.0168 | 0.3556 | 0.3560 | 0.89 |
| Ls (clientes) | 4.4781 ± 0.1441 | 4.4444 | 4.4440 | 0.77 |
| Ws (h) | 0.5595 ± 0.0172 | 0.5556 | 0.5560 | 0.62 |
| λ efectiva (1/h) | 7.9991 ± 0.0287 | 8.0000 | 8.0000 | 0.01 |
| Utilización | 0.8010 ± 0.0038 | 0.8000 |  | 0.12 |
| % perdidos (p10) | 0.0000 ± 0.0000 | 0.0000 |  | 0.00 |

## E2 — Consolidada `(M/M/4):(GD/inf/inf)` (c=4, λ=16, μ=5)

| Métrica | Simulado ± IC95 | Analítico | Taha | Error % vs. Taha |
|---|---|---|---|---|
| Lq (clientes) | 2.3785 ± 0.0943 | 2.3857 | 2.3860 | 0.31 |
| Wq (h) | 0.1489 ± 0.0058 | 0.1491 | 0.1490 | 0.07 |
| Ls (clientes) | 5.5733 ± 0.1034 | 5.5857 | 5.5860 | 0.23 |
| Ws (h) | 0.3490 ± 0.0062 | 0.3491 | 0.3490 | 0.01 |
| λ efectiva (1/h) | 15.9687 ± 0.0409 | 16.0000 | 16.0000 | 0.20 |
| Utilización | 0.7987 ± 0.0032 | 0.8000 |  | 0.16 |
| % perdidos (p10) | 0.0000 ± 0.0000 | 0.0000 |  | 0.00 |

## E3 — Consolidada, lista de espera <= 6 `(M/M/4):(GD/10/inf)` (c=4, λ=16, μ=5)

| Métrica | Simulado ± IC95 | Analítico | Taha | Error % vs. Taha |
|---|---|---|---|---|
| Lq (clientes) | 1.1466 ± 0.0189 | 1.1542 | 1.1542 | 0.66 |
| Wq (h) | 0.0745 ± 0.0012 | 0.0748 | 0.0748 | 0.42 |
| Ls (clientes) | 4.2254 ± 0.0283 | 4.2398 | 4.2398 | 0.34 |
| Ws (h) | 0.2746 ± 0.0018 | 0.2748 | 0.2748 | 0.09 |
| λ efectiva (1/h) | 15.3887 ± 0.0354 | 15.4281 | 15.4282 | 0.26 |
| Utilización | 0.7697 ± 0.0026 | 0.7714 |  | 0.22 |
| % perdidos (p10) | 0.0363 ± 0.0010 | 0.0357 | 0.0357 | 1.62 |

## Probabilidades de estado, Escenario 3

| n | Simulado | Analítico | Taha Fig. 18.8 |
|---|---|---|---|
| 0 | 0.03184 | 0.03121 | 0.03121 |
| 1 | 0.10103 | 0.09986 | 0.09986 |
| 2 | 0.16004 | 0.15977 | 0.15977 |
| 3 | 0.17072 | 0.17043 | 0.17043 |
| 4 | 0.13625 | 0.13634 | 0.13634 |
| 5 | 0.10904 | 0.10907 | — |
| 6 | 0.08704 | 0.08726 | 0.08726 |
| 7 | 0.06868 | 0.06981 | 0.06981 |
| 8 | 0.05521 | 0.05584 | 0.05584 |
| 9 | 0.04426 | 0.04468 | 0.04468 |
| 10 | 0.03589 | 0.03574 | 0.03574 |

## Comparación de alternativas (Unidad 3.4)

| Métrica | Diferencia | Media (min) | IC95 (min) | Método | Conclusión |
|---|---|---|---|---|---|
| Wq | E1 − E2 | 12.618 | ± 1.024 | Welch | E1 > E2 |
| Wq | E2 − E3 | 4.464 | ± 0.299 | t pareado (NAC) | E2 > E3 |
| Wq | E1 − E3 | 17.081 | ± 1.013 | Welch | E1 > E3 |
| Ws | E2 − E3 | 4.464 | ± 0.298 | t pareado (NAC) | E2 > E3 |

- Reducción analítica de Wq al consolidar (E1→E2): **58.1 %**.
- Reducción adicional al limitar la lista a 6 (E2→E3): **49.8 %**, perdiendo **3.57 %** de las llamadas.

Gráficas: `docs/graficas/transitorio_vs_estable.png`, `docs/graficas/comparacion_escenarios.png`, `docs/graficas/probabilidades_estado_E3.png`.
