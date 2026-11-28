import nbformat as nbf
nb = nbf.v4.new_notebook(); C = nb.cells
md = lambda s: C.append(nbf.v4.new_markdown_cell(s)); code = lambda s: C.append(nbf.v4.new_code_cell(s))
md("""# Minería formal e informal: ¿qué dicen los datos sobre educación, salud y vivienda?

**Roddy Huarhua** · noviembre 2026

Pregunta: los distritos con minería formal (gran y mediana) ¿tienen mejores indicadores de educación, salud y vivienda?
Los distritos con minería informal ¿están peor? La idea es **dejar que los datos hablen**, sin forzar la conclusión.

Este notebook corre los 5 scripts de `scripts/` en orden y muestra cada resultado.""")
md("""## 0. Una advertencia antes de empezar

La ENAHO del INEI **no es representativa por distrito**: visita pocas viviendas en cada uno (y en muchos ninguna).
Por eso aquí **nunca** se dice "el distrito X está mejor que el Y". Lo que se hace es:

1. Clasificar los 1 874 distritos en grupos según su minería.
2. Darle a cada hogar de la ENAHO 2022-2024 el grupo de su distrito.
3. Comparar los **grupos** (miles de hogares cada uno), y además compararlos entre **zonas parecidas**.""")
code("""import pandas as pd
from IPython.display import Image, display
pd.set_option("display.max_columns", 30); pd.set_option("display.width", 200)""")
md("""## 1. Clasificar los distritos

| Grupo | Regla |
|---|---|
| **Solo formal** | Al menos una unidad metálica del *régimen general* (gran y mediana minería) con producción en 2023 o 2024 (MINEM), y menos de 10 inscripciones REINFO |
| **Solo informal** | 10 o más inscripciones de explotación en el REINFO (INGEMMET, corte 06-nov-2026) y ninguna unidad de gran o mediana minería |
| **Formal + informal** | Las dos cosas a la vez |
| **Presencia menor** | Algo de minería, pero no llega a lo anterior (1-9 REINFO o solo pequeños productores) |
| **Sin minería** | Ninguna unidad productora ni inscripción REINFO |

El REINFO es el registro de mineros **en proceso de formalización**. No es lo mismo que minería ilegal:
las capas de minería ilegal de OEFA cubren muy poco (176 puntos, casi todos en Cajamarca y Amazonas)
y por eso solo se usan como referencia.""")
code("""%run scripts/01_clasificar_distritos.py""")
code("""d = pd.read_csv("datos/distritos_clasificados.csv", dtype={"ubigeo": str})
d.groupby("grupo").agg(distritos=("ubigeo", "size"), poblacion_2020=("poblacion_proy_2020", "sum"),
                       inscripciones_reinfo=("reinfo_explotacion", "sum"),
                       unidades_gran_mediana=("unidades_gran_mediana", "sum")).sort_values("distritos")""")
md("Los distritos donde **coexisten** las dos minerías son sobre todo zonas de oro: Madre de Dios, Pataz, Ananea, Condesuyos.")
code("""d[d.grupo == "Formal + informal"].nlargest(10, "reinfo_explotacion")[
    ["departamento", "provincia", "distrito", "unidades_gran_mediana", "reinfo_explotacion", "minerales"]]""")
md("## 2. Indicadores de la ENAHO 2022-2024")
code("""%run scripts/02_indicadores_enaho.py""")
md("""**Validación:** si el procesamiento está bien, la pobreza nacional debe coincidir con la cifra oficial del INEI
(27,5 % en 2022, 29,0 % en 2023 y 27,6 % en 2024).""")
code("""import numpy as np
h = pd.read_csv("datos/hogares.csv.gz", dtype={"ubigeo": str})
h.groupby("anio").apply(lambda g: round(np.average(g.pobre, weights=g.peso) * 100, 1)).rename("pobreza_%")""")
md("## 3. Comparar los grupos")
code("""%run scripts/03_comparar.py""")
md("""**Cómo leer las dos tablas de diferencias**

* *zona*: se compara con distritos sin minería de la misma área (urbano/rural), región natural y año.
* *zona y pobreza*: además, del mismo nivel económico (quintil de pobreza 2018).
* El asterisco (*) marca una diferencia estadísticamente clara (p < 0,05). Sin asterisco, la diferencia
  puede ser azar.""")
md("## 4. Gráficos")
code("""%run scripts/04_graficos.py
for f in ["01_mapa_grupos", "02_validacion_empleo_minero", "03_brecha_simple_vs_ajustada",
          "04_pobreza_todos_los_distritos", "05_por_nivel_economico"]:
    display(Image(f"figuras/{f}.png", width=900))""")
md("""## 5. ¿Cambian las conclusiones si cambio las reglas?

Pruebo otros umbrales de REINFO (5 y 25), cuento solo inscripciones *vigentes* y saco a Lima Metropolitana.""")
code("""%run scripts/05_sensibilidad.py""")
md("""## 6. Casos emblemáticos: gran minería vs. oro informal (sin Lima)

Comparo los distritos **sede** de las grandes minas (Las Bambas, Constancia, Cuajone-Quellaveco, Toquepala,
Yanacocha, Cerro Corona, Antamina, Antapaccay, Cerro Verde) con los distritos de **oro informal** de Madre de Dios,
Pataz y Sandia-Carabaya-Ananea, frente a distritos sin minería del resto del país. Se excluyen Lima Metropolitana
y Callao. Como Cajamarca y Puerto Maldonado son ciudades grandes que pesan mucho en la muestra, también se muestra
el resultado sin ellas (es la versión principal del gráfico).

En la ENAHO hay pocos hogares por distrito (Velille tiene 6), así que la ficha por distrito usa el Mapa de Pobreza
2018, que cubre todos.""")
code("""%run scripts/06_casos_emblematicos.py
display(Image("figuras/06_casos_emblematicos.png", width=900))
pd.read_csv("tablas/casos_ficha_distritos.csv", dtype={"ubigeo": str})""")
md("""**Lectura:** en los distritos de oro informal no hay más pobreza monetaria que en zonas parecidas, pero sí menos
seguro de salud (-10), menos EsSalud (-11), menos atención en establecimientos (-4) y un año menos de estudio:
hay dinero, pero no Estado ni empleo formal. En los distritos sede de gran minería no aparece ni un daño ni un
beneficio claro frente a zonas parecidas; solo más empleo minero (+3,5) y casi un año menos de estudio (-0,9).""")
md("""## 7. Más allá del ingreso: índice de bienestar e IDH del PNUD

El desarrollo no es solo ingreso. Primero construyo un **índice de bienestar** con la ENAHO (media geométrica de
educación, seguro de salud, vivienda e ingreso, escala 0-1). Luego cruzo el **IDH distrital oficial del PNUD**
(2017-2024) con los grupos, comparando dentro del mismo departamento.""")
code("""%run scripts/07_indice_bienestar.py
display(Image("figuras/07_indice_bienestar.png", width=900))""")
code("""%run scripts/08_idh_pnud.py
display(Image("figuras/08_idh_pnud.png", width=900))
pd.read_csv("tablas/idh_casos_ficha_2024.csv", dtype={"ubigeo": str})""")
md("""**Lectura:** los distritos de oro informal tienen un IDH 5 puntos menor que sus vecinos del mismo departamento
(1,5 años menos de esperanza de vida, 1 año menos de educación, S/ 118 menos al mes). Los distritos sede de gran
minería tienen un IDH igual a sus vecinos; los de solo minería formal, 7 puntos mayor. El IDH distrital del PNUD es
una estimación modelada, útil para comparar.""")
md("""## 8. Impactos laborales, sociales y ambientales

Derechos laborales con la ENAHO (pensión, contrato, informalidad, jornadas, trabajo adolescente), conflictos de la
Defensoría, pasivos ambientales y denuncias SINADA del OEFA, y la calidad del agua de ríos monitoreada por el OEFA.""")
code("""%run scripts/10_derechos_laborales.py
%run scripts/09a_agua_y_denuncias.py
%run scripts/09_impactos_territorio.py
%run scripts/11_graficos_impactos.py
display(Image("figuras/09_derechos_laborales.png", width=900))
display(Image("figuras/10_impactos_territorio.png", width=900))""")
md("""**Lectura:** en las zonas de oro informal, 9 de cada 10 mineros no tienen pensión (en gran minería, menos de 1 de
cada 10). La gran minería concentra conflictos y denuncias registrados; el oro informal, menos registro, que no es
lo mismo que menos daño. El monitoreo de agua del OEFA casi no cubre las zonas de oro informal.""")
md("""## 9. Lo que dicen los datos

1. **Las brechas simples engañan.** Sin ajustar, los distritos con minería informal tienen 9 puntos menos de desagüe
   y 8 puntos menos de secundaria completa que los distritos sin minería. Pero casi toda esa diferencia se explica
   porque son más rurales y andinos: comparando zonas parecidas, la brecha baja a unos 2-4 puntos y casi nunca es clara.
2. **No se ve el "beneficio" de la minería formal en los hogares.** Los 41 distritos con solo gran o mediana minería
   tenían menos pobreza en 2018 (mediana 22 % frente a 35 %), pero en la ENAHO 2022-2024, frente a zonas parecidas,
   no muestran ventajas claras en educación, salud ni vivienda. Lo único claro: más gente trabaja en minería.
3. **Donde coexisten formal e informal (zonas de oro) aparecen las señales más negativas**: menos agua y desagüe
   (-10 a -13 puntos), menos seguro de salud, 1 año menos de estudio. Las diferencias crecen cuando la minería
   informal es más intensa (REINFO ≥ 25), pero son solo 40 distritos en la muestra y los intervalos son anchos.
4. **En los distritos solo informales** la señal más estable es que, cuando la gente se enferma, se atiende menos
   en un establecimiento de salud (-1,6 a -2,5 puntos; estadísticamente claro en 3 de las 5 pruebas).
5. **El desarrollo humano marca el contraste más claro**: el oro informal queda 5 puntos de IDH por debajo de sus
   vecinos; la gran minería, igual; la minería formal sola, por encima.
6. **El trabajo es donde más se nota el oro informal**: 9 de cada 10 mineros sin pensión, frente a menos de 1 de cada
   10 en la gran minería. La gran minería, en cambio, concentra los conflictos y denuncias registrados.

## 10. Límites

* Es una **asociación, no una causa**. No sé cómo eran estos distritos antes de la minería.
* El REINFO mide formalización en trámite, no la minería ilegal. Las capas de ilegalidad disponibles (OEFA) no cubren
  Madre de Dios, Puno ni Pataz.
* Muchos mineros informales no se declaran como tales en la ENAHO (en distritos solo informales solo el 1,6 % de los
  ocupados dice trabajar en minería), y la ENAHO puede no llegar a campamentos.
* El nivel económico usa el Mapa de Pobreza 2018 (punto medio del intervalo publicado por el INEI).
* La producción MINEM sin distrito (oro declarado por región) no se pudo ubicar.""")
nbf.write(nb, "analisis_mineria_distritos.ipynb")
