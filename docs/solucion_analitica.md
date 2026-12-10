# Solución analítica paso a paso (Taha, Ejemplos 18.6-5 y 18.6-6)

Este documento resuelve **a mano** los tres escenarios con las fórmulas exactas de Taha (§18.6).
Solo se sustituyen los datos y se evalúa. En cada escenario se **comprueba** el resultado de dos
formas: contra la tabla del libro (Figuras 18.7 y 18.8, salida de TORA) y con una verificación
interna (Ley de Little o suma de probabilidades). Al final se comparan los valores analíticos con
las simulaciones en Python y en AnyLogic.

Notación: λ = tasa de llegadas (clientes/h), μ = tasa de servicio de **un** taxi (viajes/h),
c = número de taxis, ρ = λ/μ, N = máximo de clientes en el sistema.

---

## 0. Datos comunes y conversión de unidades

**Tiempo medio de viaje:** 12 min por viaje. Se pasa a tasa por hora:

$$\mu = \frac{60\ \text{min/h}}{12\ \text{min/viaje}} = 5\ \text{viajes/h por taxi}$$

Comprobación: 1/μ = 1/5 h = 0.2 h = 12 min ✔.

| Escenario | Modelo | c | λ (llamadas/h) | μ | N |
|---|---|---|---|---|---|
| E1: una compañía | (M/M/2):(GD/∞/∞) | 2 | 8 | 5 | ∞ |
| E2: consolidada | (M/M/4):(GD/∞/∞) | 4 | 16 | 5 | ∞ |
| E3: consolidada, lista ≤ 6 | (M/M/4):(GD/10/∞) | 4 | 16 | 5 | 10 = 4 + 6 |

## Fórmulas que se usan

**Modelo (M/M/c):(GD/∞/∞)**, válido solo si ρ/c < 1:

$$p_0 = \left[\sum_{n=0}^{c-1}\frac{\rho^n}{n!} + \frac{\rho^c}{c!\,\left(1-\frac{\rho}{c}\right)}\right]^{-1}$$

$$L_q = \frac{\rho^{c+1}}{(c-1)!\,(c-\rho)^2}\,p_0 \qquad W_q = \frac{L_q}{\lambda} \qquad W_s = W_q + \frac{1}{\mu} \qquad L_s = L_q + \rho$$

**Modelo (M/M/c):(GD/N/∞)**, válido para cualquier ρ:

$$p_n = \begin{cases} \dfrac{\rho^n}{n!}\,p_0 & 0 \le n \le c \\[2mm] \dfrac{\rho^n}{c!\,c^{\,n-c}}\,p_0 & c < n \le N \end{cases} \qquad \sum_{n=0}^{N} p_n = 1$$

$$\lambda_{ef} = \lambda\,(1-p_N) \qquad L_q = \sum_{n=c+1}^{N}(n-c)\,p_n \qquad W_q = \frac{L_q}{\lambda_{ef}} \qquad W_s = W_q + \frac{1}{\mu} \qquad L_s = L_q + \frac{\lambda_{ef}}{\mu}$$

**Utilización de los taxis:** u = λ_ef / (c μ).

---

## 1. Escenario 1: una compañía individual, (M/M/2):(GD/∞/∞)

**Datos:** c = 2, λ = 8, μ = 5.

### Paso 1. Intensidad de tráfico y condición de estabilidad

$$\rho = \frac{\lambda}{\mu} = \frac{8}{5} = 1.6 \qquad \frac{\rho}{c} = \frac{1.6}{2} = 0.8 < 1 \ \Rightarrow\ \text{existe estado estable ✔}$$

### Paso 2. Probabilidad de sistema vacío, p0

Términos de la suma, de n = 0 a c − 1 = 1:

| n | ρⁿ | n! | ρⁿ/n! |
|---|---|---|---|
| 0 | 1.6⁰ = 1 | 1 | 1.0000 |
| 1 | 1.6¹ = 1.6 | 1 | 1.6000 |
| | | **Suma** | **2.6000** |

Último término:

$$\frac{\rho^c}{c!\,(1-\rho/c)} = \frac{1.6^2}{2!\,(1-0.8)} = \frac{2.56}{2 \times 0.2} = \frac{2.56}{0.4} = 6.4$$

$$p_0 = \frac{1}{2.6 + 6.4} = \frac{1}{9} = 0.1111$$

### Paso 3. Longitud media de la cola, Lq

$$\rho^{c+1} = 1.6^3 = 4.096 \qquad (c-1)! = 1! = 1 \qquad (c-\rho)^2 = (2-1.6)^2 = 0.4^2 = 0.16$$

$$L_q = \frac{4.096}{1 \times 0.16} \times \frac{1}{9} = 25.6 \times 0.1111 = \frac{128}{45} = 2.8444\ \text{clientes}$$

### Paso 4. Tiempos y clientes en el sistema

$$W_q = \frac{L_q}{\lambda} = \frac{2.8444}{8} = 0.35556\ \text{h} = 0.35556 \times 60 = 21.33\ \text{min}$$

$$W_s = W_q + \frac{1}{\mu} = 0.35556 + 0.2 = 0.55556\ \text{h} = 33.33\ \text{min}$$

$$L_s = L_q + \rho = 2.8444 + 1.6 = 4.4444\ \text{clientes}$$

$$u = \frac{\lambda}{c\,\mu} = \frac{8}{2 \times 5} = 0.80 = 80\,\%$$

### Paso 5. Comprobaciones

- **Ley de Little:** λ·Ws = 8 × 0.55556 = 4.4444 = Ls ✔ y λ·Wq = 8 × 0.35556 = 2.8444 = Lq ✔.
- **Contra Taha, Figura 18.7:**

| Medida | Calculado | Taha | ¿Coincide? |
|---|---|---|---|
| p0 | 0.1111 | 0.110 | ≈ ✔ (ver nota) |
| Lq | 2.8444 | 2.844 | ✔ |
| Wq | 0.3556 h | 0.356 h | ✔ |
| Ls | 4.4444 | 4.444 | ✔ |
| Ws | 0.5556 h | 0.556 h | ✔ |

> **Nota:** el valor exacto es p0 = 1/9 = 0.1111. El 0.110 transcrito del libro es un truncamiento o un error
> de copia; los demás resultados, que dependen de p0, sí coinciden con el valor exacto.
> En minutos, el valor exacto es Wq = **21.33 min**. Los 21.36 min que aparecen en otras partes del proyecto salen de
> 0.356 h × 60, es decir, de multiplicar el valor ya redondeado.

---

## 2. Escenario 2: compañía consolidada, (M/M/4):(GD/∞/∞)

**Datos:** c = 4, λ = 16, μ = 5.

### Paso 1. Intensidad de tráfico y condición de estabilidad

$$\rho = \frac{16}{5} = 3.2 \qquad \frac{\rho}{c} = \frac{3.2}{4} = 0.8 < 1 \ \Rightarrow\ \text{existe estado estable ✔}$$

### Paso 2. p0

Términos de la suma, de n = 0 a c − 1 = 3:

| n | ρⁿ | n! | ρⁿ/n! |
|---|---|---|---|
| 0 | 1 | 1 | 1.000000 |
| 1 | 3.2 | 1 | 3.200000 |
| 2 | 10.24 | 2 | 5.120000 |
| 3 | 32.768 | 6 | 5.461333 |
| | | **Suma** | **14.781333** |

Último término:

$$\frac{\rho^4}{4!\,(1-0.8)} = \frac{104.8576}{24 \times 0.2} = \frac{104.8576}{4.8} = 21.845333$$

$$p_0 = \frac{1}{14.781333 + 21.845333} = \frac{1}{36.626667} = 0.027303$$

### Paso 3. Lq

$$\rho^{5} = 3.2^5 = 335.54432 \qquad (c-1)! = 3! = 6 \qquad (c-\rho)^2 = (4-3.2)^2 = 0.64$$

$$L_q = \frac{335.54432}{6 \times 0.64} \times 0.027303 = \frac{335.54432}{3.84} \times 0.027303 = 87.381333 \times 0.027303 = 2.3857\ \text{clientes}$$

### Paso 4. Tiempos y clientes en el sistema

$$W_q = \frac{2.3857}{16} = 0.14911\ \text{h} = 8.95\ \text{min}$$

$$W_s = 0.14911 + 0.2 = 0.34911\ \text{h} = 20.95\ \text{min}$$

$$L_s = 2.3857 + 3.2 = 5.5857\ \text{clientes} \qquad u = \frac{16}{4 \times 5} = 0.80 = 80\,\%$$

### Paso 5. Comprobaciones

- **Ley de Little:** λ·Ws = 16 × 0.34911 = 5.5857 = Ls ✔.
- **Contra Taha, Figura 18.7:**

| Medida | Calculado | Taha | ¿Coincide? |
|---|---|---|---|
| p0 | 0.0273 | 0.027 | ✔ |
| Lq | 2.3857 | 2.386 | ✔ |
| Wq | 0.1491 h | 0.149 h | ✔ |
| Ls | 5.5857 | 5.586 | ✔ |
| Ws | 0.3491 h | 0.349 h | ✔ |

- **Reducción de la espera al consolidar:** 1 − 0.14911/0.35556 = 1 − 0.4194 = **58.1 %**. Es "más del 50 %", como dice el libro ✔.

---

## 3. Escenario 3: consolidada con lista de espera ≤ 6, (M/M/4):(GD/10/∞)

**Datos:** c = 4, λ = 16, μ = 5, N = 4 + 6 = 10, ρ = 3.2, ρ/c = 0.8.
Como el sistema es finito, siempre existe estado estable.

### Paso 1. Términos sin normalizar, uₙ = pₙ / p0

Para n ≤ 4 se usa ρⁿ/n!. Para 5 ≤ n ≤ 10 se usa ρⁿ/(4!·4ⁿ⁻⁴).

| n | ρⁿ | Denominador | uₙ |
|---|---|---|---|
| 0 | 1 | 0! = 1 | 1.000000 |
| 1 | 3.2 | 1! = 1 | 3.200000 |
| 2 | 10.24 | 2! = 2 | 5.120000 |
| 3 | 32.768 | 3! = 6 | 5.461333 |
| 4 | 104.8576 | 4! = 24 | 4.369067 |
| 5 | 335.54432 | 4!·4¹ = 96 | 3.495253 |
| 6 | 1 073.741824 | 4!·4² = 384 | 2.796203 |
| 7 | 3 435.973837 | 4!·4³ = 1 536 | 2.236962 |
| 8 | 10 995.116278 | 4!·4⁴ = 6 144 | 1.789570 |
| 9 | 35 184.372089 | 4!·4⁵ = 24 576 | 1.431656 |
| 10 | 112 589.990684 | 4!·4⁶ = 98 304 | 1.145325 |
| | | **Suma S** | **32.045368** |

Atajo para n > c: cada término es el anterior por ρ/c = 0.8. Por ejemplo, u₅ = 4.369067 × 0.8 = 3.495253 ✔.

### Paso 2. p0

$$p_0 = \frac{1}{S} = \frac{1}{32.045368} = 0.031206$$

**Comprobación con la serie geométrica:**

$$S = \underbrace{14.781333}_{n=0..3} + \frac{\rho^4}{4!}\cdot\frac{1-(\rho/c)^{N-c+1}}{1-\rho/c} = 14.781333 + 4.369067 \times \frac{1-0.8^{7}}{0.2} = 14.781333 + 4.369067 \times 3.951424 = 32.045368 \ ✔$$

### Paso 3. Probabilidades de estado, pₙ = uₙ · p0

| n | pₙ calculado | Taha (Fig. 18.8) | ¿Coincide? |
|---|---|---|---|
| 0 | 0.031206 | 0.03121 | ✔ |
| 1 | 0.099858 | 0.09986 | ✔ |
| 2 | 0.159773 | 0.15977 | ✔ |
| 3 | 0.170425 | 0.17043 | ✔ |
| 4 | 0.136340 | 0.13634 | ✔ |
| 5 | 0.109072 | (no transcrito) | — |
| 6 | 0.087258 | 0.08726 | ✔ |
| 7 | 0.069806 | 0.06981 | ✔ |
| 8 | 0.055845 | 0.05584 | ✔ |
| 9 | 0.044676 | 0.04468 | ✔ |
| 10 | 0.035741 | 0.03574 | ✔ |
| **Σ** | **1.000000** | | ✔ suman 1 |

### Paso 4. Tasa efectiva de llegadas y clientes perdidos

$$p_{10} = 0.035741 \Rightarrow 3.57\,\%\ \text{de las llamadas encuentra el sistema lleno y se pierde}$$

$$\lambda_{ef} = \lambda\,(1-p_{10}) = 16 \times (1 - 0.035741) = 16 \times 0.964259 = 15.428148\ \text{clientes/h}$$

$$\lambda_{perdida} = 16 - 15.428148 = 0.571852\ \text{clientes/h}$$

### Paso 5. Lq

| n | n − 4 | pₙ | (n − 4)·pₙ |
|---|---|---|---|
| 5 | 1 | 0.109072 | 0.109072 |
| 6 | 2 | 0.087258 | 0.174515 |
| 7 | 3 | 0.069806 | 0.209418 |
| 8 | 4 | 0.055845 | 0.223380 |
| 9 | 5 | 0.044676 | 0.223380 |
| 10 | 6 | 0.035741 | 0.214444 |
| | | **Lq** | **1.154209** |

### Paso 6. Tiempos y clientes en el sistema

$$W_q = \frac{L_q}{\lambda_{ef}} = \frac{1.154209}{15.428148} = 0.074812\ \text{h} = 4.49\ \text{min}$$

$$W_s = 0.074812 + 0.2 = 0.274812\ \text{h} = 16.49\ \text{min}$$

$$L_s = L_q + \frac{\lambda_{ef}}{\mu} = 1.154209 + \frac{15.428148}{5} = 1.154209 + 3.085630 = 4.239839\ \text{clientes}$$

$$u = \frac{\lambda_{ef}}{c\,\mu} = \frac{15.428148}{20} = 0.7714 = 77.1\,\%$$

### Paso 7. Comprobaciones

- **Definición directa:** Ls = Σ n·pₙ = 4.239839, igual al Paso 6 ✔.
- **Ley de Little:** λ_ef · Ws = 15.428148 × 0.274812 = 4.239839 = Ls ✔.
- **Taxis ocupados en promedio:** c − Σₙ₌₀³ (4 − n)·pₙ = 4 − 0.914370 = 3.085630 = λ_ef/μ ✔.
- **Contra Taha, Figura 18.8:**

| Medida | Calculado | Taha | ¿Coincide? |
|---|---|---|---|
| λ_ef | 15.42815 | 15.42815 | ✔ |
| Ls | 4.23984 | 4.23984 | ✔ |
| Ws | 0.27481 h | 0.27481 h | ✔ |
| Lq | 1.15421 | 1.15421 | ✔ |
| Wq | 0.07481 h | 0.07481 h | ✔ |

- **Reducción de la espera respecto a E2:** 1 − 0.074812/0.149108 = **49.8 %**, a cambio de perder el 3.57 % de las llamadas.

---

## 4. Resumen: analítico contra simulación

| Medida | E1 analítico | E1 Python (30 rép.) | E1 AnyLogic (1 corrida) | E2 analítico | E2 Python | E2 AnyLogic | E3 analítico | E3 Python | E3 AnyLogic |
|---|---|---|---|---|---|---|---|---|---|
| Wq (min) | 21.33 | 21.55 ± 1.01 | 21.03 | 8.95 | 8.93 ± 0.35 | 9.09 | 4.49 | 4.47 ± 0.07 | 4.46 |
| Ws (min) | 33.33 | 33.57 ± 1.03 | 32.90 | 20.95 | 20.94 ± 0.37 | 21.11 | 16.49 | 16.47 ± 0.11 | 16.57 |
| Lq | 2.844 | 2.876 ± 0.139 | 2.769 | 2.386 | 2.379 ± 0.094 | 2.401 | 1.154 | 1.147 ± 0.019 | 1.145 |
| Ls | 4.444 | 4.478 ± 0.144 | 4.334 | 5.586 | 5.573 ± 0.103 | 5.572 | 4.240 | 4.225 ± 0.028 | 4.255 |
| Utilización | 80.0 % | 80.1 % | 78.2 % | 80.0 % | 79.9 % | 79.3 % | 77.1 % | 77.0 % | 77.8 % |
| % perdidos | 0 | 0 | 0 | 0 | 0 | 0 | 3.57 % | 3.63 % | 3.53 % |

Python: media de 30 réplicas de 1000 h, con IC al 95 % (`docs/resultados_validacion.md`).
AnyLogic: una corrida de 1050 h por escenario (`anylogic/TaxisTaha/RESULTADOS_ANYLOGIC.txt`).

**Conclusión de la validación (Unidad 2):** todas las medidas de esta tabla tienen su valor analítico
dentro del intervalo de confianza de la simulación en Python. La corrida única de AnyLogic difiere menos de 3 % en todas las
medidas, una diferencia esperable por la variación aleatoria de una sola corrida.

## 5. Conclusión para el inversionista (comparación de alternativas)

| Alternativa | Wq | Llamadas perdidas | Lectura |
|---|---|---|---|
| E1: dos centrales separadas | 21.3 min | 0 % | Espera alta |
| E2: central consolidada | 8.9 min | 0 % | La espera baja 58 % con los **mismos 4 taxis** |
| E3: consolidada, lista ≤ 6 | 4.5 min | 3.57 % | La espera baja otro 50 %, pero se pierde ~1 de cada 28 llamadas |

Consolidar es una mejora sin costo: los mismos taxis atienden mejor porque comparten una sola cola.
Limitar la lista de espera reduce todavía más la espera de quienes sí se atienden, pero a costa de
rechazar unas 0.57 llamadas por hora (unas 4.6 en un turno de 8 h). Conviene solo si el costo de perder esos clientes es
menor que el beneficio de una espera más corta.
