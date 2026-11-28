# Minería formal e informal en el Perú: ¿qué dicen los datos?

**Roddy Huarhua** · historiador, relaciones comunitarias · noviembre 2026

![Mapa](figuras/01_mapa_grupos.png)

**Video (casi 2 minutos, voz generada con IA a partir de mi voz):** [YouTube](https://youtube.com/shorts/UaQJ31V4BuE) · [`reel/reel.mp4`](reel/reel.mp4)

## La pregunta

¿Los distritos con minería formal tienen mejores indicadores de **educación, salud y vivienda**?
¿Los distritos con minería informal están peor? En vez de partir de la respuesta, armé los grupos
con datos públicos y dejé que los números hablen.

## Lo que encontré

1. **Las brechas simples engañan.** Sin ajustar, los distritos con minería informal tienen 9 puntos menos de
   desagüe y 8 puntos menos de secundaria completa que los distritos sin minería. Pero casi todo se explica porque
   son más rurales y andinos: frente a zonas parecidas, la brecha baja a 2-4 puntos y casi nunca es estadísticamente clara.
2. **No aparece el "beneficio" de la minería formal en los hogares.** Los 41 distritos con solo gran o mediana
   minería tenían menos pobreza en 2018 (mediana 22 % contra 35 %), pero en la ENAHO 2022-2024, frente a zonas
   parecidas, no muestran ventajas claras en educación, salud ni vivienda. Lo único claro: más gente trabaja en minería.
3. **Donde coexisten minería formal e informal (zonas de oro: Madre de Dios, Pataz, Ananea, Condesuyos) están las
   señales más negativas:** menos agua (-13 puntos) y desagüe (-10), menos seguro de salud (-4,5) y 1 año menos de
   estudio. Las brechas crecen cuando la minería informal es más intensa, pero son solo 40 distritos en la muestra
   y los intervalos son anchos.
4. **En los distritos solo informales,** la señal más estable es que, cuando alguien se enferma, se atiende menos
   en un establecimiento de salud (-2,5 puntos).

![Brechas](figuras/03_brecha_simple_vs_ajustada.png)

## Casos emblemáticos: gran minería vs. oro informal

Comparación sin Lima Metropolitana ni Callao ([`06_casos_emblematicos.py`](scripts/06_casos_emblematicos.py)).
**Gran minería** = distritos sede de Las Bambas (Challhuahuacho), Constancia (Velille, Chumbivilcas),
Cuajone y Quellaveco (Torata), Toquepala (Ilabaya), Yanacocha (Cajamarca, La Encañada), Cerro Corona (Hualgayoc),
Antamina (San Marcos), Antapaccay (Espinar) y Cerro Verde (Yarabamba). **Oro informal** = distritos con 10 o más
REINFO en Madre de Dios, Pataz y Sandia-Carabaya-Ananea (Puno). Se retiran las ciudades de Cajamarca y Puerto
Maldonado, que pesan mucho en la muestra y no son zonas mineras como las demás (el resultado con ellas está en
[`tablas/casos_emblematicos.csv`](tablas/casos_emblematicos.csv)).

![Casos](figuras/06_casos_emblematicos.png)

- **Oro informal (20 distritos rurales, 1 030 hogares):** no hay más pobreza monetaria que en zonas parecidas,
  pero sí menos seguro de salud (-10 puntos), menos EsSalud (-11), menos atención en establecimientos (-4) y un año
  menos de estudio. Hay dinero, pero no Estado ni empleo formal.
- **Gran minería (9 distritos sede sin la ciudad de Cajamarca, 597 hogares):** ni daño ni beneficio claro en los
  hogares; más empleo minero (+3,5 puntos) y casi un año menos de estudio (-0,9). Con la ciudad de Cajamarca aparecen
  más agua e internet, pero eso es efecto de la ciudad.
- La pobreza 2018 de los distritos sede va de 1-11 % (Torata) a 67-82 % (La Encañada): la gran minería convive con
  realidades muy distintas. Ficha completa en [`tablas/casos_ficha_distritos.csv`](tablas/casos_ficha_distritos.csv).

## Más allá del ingreso: índice de bienestar e IDH

El desarrollo no es solo ingreso, así que miro dos medidas que juntan educación, salud e ingreso (sin Lima ni Callao).

**1. Índice de bienestar propio (ENAHO 2022-2024)** ([`07_indice_bienestar.py`](scripts/07_indice_bienestar.py)):
media geométrica de cuatro dimensiones en escala 0-1 (educación, seguro de salud, servicios de la vivienda e
ingreso frente a la línea de pobreza). No es el IDH oficial: es un índice construido con la misma lógica.

![Índice de bienestar](figuras/07_indice_bienestar.png)

**2. IDH distrital oficial (PNUD, Informe sobre Desarrollo Humano 2025)** ([`08_idh_pnud.py`](scripts/08_idh_pnud.py)):
comparo cada grupo con los distritos sin minería **del mismo departamento**, ponderando por población.

![IDH PNUD](figuras/08_idh_pnud.png)

- **Oro informal (29 distritos):** IDH 5 puntos menor (-0,053), 1,5 años menos de esperanza de vida, 1 año menos de
  educación y S/ 118 menos de ingreso por persona al mes. Es el contraste más fuerte de todo el estudio, y coincide
  con el índice propio (-7 puntos, sobre todo en educación y salud).
- **Gran minería (9 distritos sede, sin la ciudad de Cajamarca):** IDH igual a sus vecinos (-0,002, no significativo).
  Entre 2017 y 2024 subió algo más (+0,039 frente a +0,023), pero la diferencia es pequeña.
- **Solo formal (41 distritos):** IDH 7 puntos mayor (+0,068) y S/ 142 más de ingreso.
- **Formal + informal (zonas de oro):** IDH 4 puntos menor y 1,3 años menos de esperanza de vida.
- Ojo: el IDH distrital del PNUD es una **estimación modelada** (por ejemplo, Torata aparece con 91,5 años de
  esperanza de vida), útil para comparar, no un censo. Tablas: [`idh_por_grupo.csv`](tablas/idh_por_grupo.csv),
  [`idh_cambio_2017_2024.csv`](tablas/idh_cambio_2017_2024.csv), [`idh_casos_ficha_2024.csv`](tablas/idh_casos_ficha_2024.csv).

## Impactos laborales, sociales y ambientales

Además de lo que viven los hogares, miro lo que pasa con el trabajo y en el territorio (sin Lima ni Callao).

**Derechos laborales** ([`10_derechos_laborales.py`](scripts/10_derechos_laborales.py), ENAHO 2022-2024, módulo de empleo):

![Derechos laborales](figuras/09_derechos_laborales.png)

- En las zonas de **oro informal**, el 91 % de los mineros no aporta a una pensión y el 96 % tiene empleo informal.
  En los distritos de **gran minería**, sin pensión está el 7 %. Es la brecha más grande de todo el estudio.
- Entre todos los ocupados de las zonas de oro informal: +19 puntos de asalariados sin contrato, +14 sin pensión y
  +10 con jornadas de más de 48 horas, frente a zonas parecidas sin minería.
- Hay menos adolescentes de 14 a 17 años trabajando en las zonas de oro informal (−12). Puede ser real o que la ENAHO
  no llegue a los campamentos donde trabajan; no lo puedo distinguir.
- El empleo informal usa la variable oficial del INEI (75,7 % en 2022 y 73,9 % en 2023, igual que la cifra publicada),
  que no existe en el módulo de 2024.

**Conflictos, pasivos y denuncias** ([`09_impactos_territorio.py`](scripts/09_impactos_territorio.py)):

![Territorio](figuras/10_impactos_territorio.png)

- El 89 % de los distritos sede de gran minería tuvo un conflicto minero registrado por la Defensoría (2015-2026),
  en promedio 6 años con el conflicto activo; todos tuvieron denuncias ambientales contra la minería (SINADA).
- En el oro informal: 24 % con conflicto y 55 % con denuncias. Menos registro no prueba menos daño: sin una empresa
  formal ni un Estado presente, hay menos a quién reclamar.
- Los pasivos ambientales mineros (relaves y labores abandonadas) se concentran donde hubo minería formal antigua.

**Contaminación de ríos** ([`09a_agua_y_denuncias.py`](scripts/09a_agua_y_denuncias.py)): de 2 259 muestras de
ríos y lagunas tomadas por el OEFA (2013-2023), el 15 % supera el estándar de calidad para riego (ECA, categoría 3)
en algún metal: sobre todo cadmio, cobre, zinc, plomo y arsénico. Pero el OEFA monitorea donde hay operaciones
o denuncias, cubre solo 70 distritos y casi nada las zonas de oro informal (un solo distrito). Con esos datos no se
puede comparar con rigor entre grupos; el resultado honesto es que **donde está el oro informal, el Estado casi no
mide el agua**. Tablas: [`impactos_territorio.csv`](tablas/impactos_territorio.csv),
[`derechos_laborales.csv`](tablas/derechos_laborales.csv).

## Los datos

| Dato | Fuente | Fecha |
|---|---|---|
| Unidades mineras en producción (titular, unidad, distrito, metal) | MINEM, Producción minera por unidad | 2023 y 2024 |
| Mineros en proceso de formalización (22 599 puntos) | INGEMMET, servicio REINFO (geocatmin) | corte 06-nov-2026 |
| Estado REINFO (vigente/suspendido), minería ilegal, pasivos ambientales | OEFA, PIFA (servicio MINE_ILEGAL) | nov-2026 |
| Hogares y personas: vivienda, educación, salud, empleo, gasto | INEI, ENAHO módulos 01, 02, 03, 04, 05 y 34 | 2022, 2023, 2024 |
| Pobreza y población por distrito (1 874 distritos) | INEI, Mapa de Pobreza Monetaria Provincial y Distrital | 2018 (población 2020) |
| Límites distritales | INEI vía [juaneladio/peru-geojson](https://github.com/juaneladio/peru-geojson) | – |

Detalle de URLs y capas en [`insumos/mineria/FUENTES.md`](insumos/mineria/FUENTES.md). Se quitaron nombres,
DNI y RUC de personas naturales.

## Método

1. **Clasificar los 1 874 distritos** ([`01_clasificar_distritos.py`](scripts/01_clasificar_distritos.py)):
   - *Solo formal*: al menos una unidad metálica del régimen general (gran y mediana minería) con producción en 2023-2024.
   - *Solo informal*: 10 o más inscripciones de explotación en el REINFO y ninguna unidad grande o mediana.
   - *Formal + informal*: las dos cosas.
   - *Presencia menor*: algo de minería sin llegar a lo anterior. *Sin minería*: nada.
   - *Nivel económico*: quintil del distrito en el Mapa de Pobreza 2018.
2. **Indicadores ENAHO 2022-2024** ([`02_indicadores_enaho.py`](scripts/02_indicadores_enaho.py)): 101 790 hogares
   y 332 598 personas. Validación: la pobreza nacional da 27,5 %, 29,0 % y 27,6 %, igual que la cifra oficial.
3. **Comparar grupos** ([`03_comparar.py`](scripts/03_comparar.py)): promedios ponderados y diferencias frente a
   *Sin minería* entre zonas parecidas (misma área urbano/rural, región natural, nivel económico y año), con errores
   agrupados por distrito.
4. **Gráficos** ([`04_graficos.py`](scripts/04_graficos.py)) y **pruebas de sensibilidad**
   ([`05_sensibilidad.py`](scripts/05_sensibilidad.py)): umbral REINFO 5 / 10 / 25, solo REINFO vigentes, sin Lima.

Todo se ve paso a paso en [`analisis_mineria_distritos.ipynb`](analisis_mineria_distritos.ipynb).

## Cuadros

**Promedios simples por grupo** (ENAHO 2022-2024)

| indicador                                           | Sin minería   | Solo formal   | Solo informal   | Formal + informal   |
|:----------------------------------------------------|:--------------|:--------------|:----------------|:--------------------|
| Afiliados a EsSalud, señal de empleo formal (%)     | 24,6          | 28,5          | 22,0            | 14,3                |
| Gasto por persona / línea de pobreza (veces)        | 1,7           | 1,8           | 1,6             | 1,7                 |
| Ocupados que trabajan en minería (%)                | 0,5           | 3,4           | 1,6             | 12,0                |
| Pobreza extrema (% personas)                        | 5,6           | 4,4           | 5,1             | 9,0                 |
| Pobreza monetaria (% personas)                      | 28,3          | 25,8          | 27,0            | 28,5                |
| Analfabetismo (15+ años, %)                         | 5,7           | 5,7           | 7,9             | 11,4                |
| Años de estudio (25-64 años)                        | 10,2          | 10,4          | 9,2             | 8,0                 |
| Matriculados (12-16 años, %)                        | 87,1          | 90,6          | 84,7            | 91,8                |
| Secundaria completa (25-64 años, %)                 | 66,5          | 69,9          | 58,1            | 50,1                |
| Afiliados al SIS (%)                                | 60,5          | 56,5          | 66,2            | 70,7                |
| Con algún seguro de salud (%)                       | 88,2          | 87,6          | 89,3            | 85,8                |
| Con enfermedad crónica (%)                          | 43,6          | 45,8          | 41,3            | 38,0                |
| Se atendió en un establecimiento cuando enfermó (%) | 30,6          | 30,2          | 26,9            | 27,6                |
| Agua por red pública (% hogares)                    | 87,5          | 88,0          | 83,1            | 74,5                |
| Desagüe por red pública (% hogares)                 | 73,7          | 78,2          | 64,7            | 53,5                |
| Electricidad (% hogares)                            | 95,8          | 97,7          | 95,4            | 93,5                |
| Hacinamiento (% hogares)                            | 4,1           | 4,7           | 3,6             | 6,1                 |
| Internet en casa (% hogares)                        | 79,1          | 83,3          | 77,0            | 75,0                |
| Piso de tierra (% hogares)                          | 20,4          | 14,6          | 28,3            | 34,5                |

**Diferencia frente a distritos sin minería, comparando zonas parecidas** (puntos porcentuales; * = estadísticamente clara)

| indicador                                           | Solo formal   | Solo informal   | Formal + informal   |
|:----------------------------------------------------|:--------------|:----------------|:--------------------|
| Afiliados a EsSalud, señal de empleo formal (%)     | +0,3          | +0,1            | -4,4                |
| Gasto por persona / línea de pobreza (veces)        | -0,1          | -0,1            | -0,1                |
| Ocupados que trabajan en minería (%)                | +2,5 *        | +1,0 *          | +11,0 *             |
| Pobreza extrema (% personas)                        | +0,9          | -0,7            | +1,9                |
| Pobreza monetaria (% personas)                      | +2,7          | -0,2            | +1,3                |
| Analfabetismo (15+ años, %)                         | +1,0 *        | +0,5            | +1,4                |
| Años de estudio (25-64 años)                        | -0,5          | -0,3            | -1,0 *              |
| Matriculados (12-16 años, %)                        | +2,5          | -1,6            | +4,5 *              |
| Secundaria completa (25-64 años, %)                 | -2,8          | -1,9            | -5,2                |
| Afiliados al SIS (%)                                | +1,2          | +0,6            | +0,8                |
| Con algún seguro de salud (%)                       | +0,6          | -0,1            | -4,5                |
| Con enfermedad crónica (%)                          | +0,2          | -1,6            | -4,0 *              |
| Se atendió en un establecimiento cuando enfermó (%) | -0,0          | -2,5 *          | -0,9                |
| Agua por red pública (% hogares)                    | -1,6          | -4,0            | -12,8               |
| Desagüe por red pública (% hogares)                 | -3,6          | -4,2            | -10,3               |
| Electricidad (% hogares)                            | -0,2          | +0,1            | -0,6                |
| Hacinamiento (% hogares)                            | +1,3          | -0,0            | +1,6 *              |
| Internet en casa (% hogares)                        | +0,2          | +1,1            | +2,0                |
| Piso de tierra (% hogares)                          | -1,1          | +0,2            | -1,3                |

Hogares en la muestra: sin minería 41 324 (623 distritos), solo formal 2 721 (30), solo informal 14 909 (184),
formal + informal 2 082 (40).

![Nivel económico](figuras/05_por_nivel_economico.png)
![Pobreza 2018](figuras/04_pobreza_todos_los_distritos.png)
![Empleo minero](figuras/02_validacion_empleo_minero.png)

## Límites (léelos antes de citar)

- **La ENAHO no es representativa por distrito.** Por eso solo se comparan grupos de distritos, nunca un distrito suelto.
- **Asociación, no causa.** No sé cómo estaban estos distritos antes de la minería; la minería suele llegar a zonas
  que ya eran rurales y pobres.
- **REINFO no es minería ilegal.** Es el registro de mineros en formalización (11 102 de las concesiones con REINFO
  están suspendidas). Las capas de minería ilegal de OEFA tienen 358 registros, casi todos en Cajamarca y Amazonas:
  no cubren Madre de Dios, Puno ni Pataz, así que no sirven para medir la ilegalidad.
- Muchos mineros informales no se declaran como tales en la encuesta: en distritos solo informales, solo el 1,6 %
  de los ocupados dice trabajar en minería.
- El nivel económico usa el punto medio del intervalo de confianza que publica el INEI (no publica un valor puntual).
- La producción de oro que el MINEM registra por región, sin distrito, no se pudo ubicar.

## Cómo correrlo

```bash
pip install -r requirements.txt
jupyter notebook analisis_mineria_distritos.ipynb
```

Los insumos ya están en `insumos/`. Para volver a bajar la ENAHO: `python insumos/extraer_enaho.py`
(el INEI bloquea algunas descargas automáticas desde servidores en la nube; desde una laptop funciona).
