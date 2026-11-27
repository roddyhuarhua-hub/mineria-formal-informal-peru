# Fuentes de los datos de minería y pobreza

Fecha de descarga de todo: **27 de noviembre de 2026**. Scripts usados (en `_mineria\`): `bajar_arcgis.py` (capas ArcGIS REST, todas las filas, paginando o por lotes de OBJECTID), `minem_a_csv.py` (Excel MINEM → CSV), `pobreza_a_csv.py` (Excel INEI → CSV).

Convención de coordenadas: `lon`/`lat` en WGS84 (EPSG:4326), pedidas al servidor con `outSR=4326`. En capas de **puntos** es el punto; en capas de **polígonos** es el centroide (ponderado por área) que calculé con los anillos devueltos. Se quitaron las columnas de geometría `SHAPE*`.

Privacidad: en las capas con mineros (REINFO, PPM, ilegal, formal GORE, concesiones REINFO, pasivos) se **borraron** las columnas de nombre/razón social, RUC/DNI y titular. Se conservaron los nombres de derechos mineros (concesiones), que son nombres de la concesión, no de la persona. En la producción MINEM se conservó `titular` porque es lo que pide el análisis (empresas; algunos pequeños productores pueden ser personas naturales).

---

## a) REINFO – mineros en proceso de formalización

| Archivo | Filas | URL |
|---|---|---|
| `reinfo.csv` | 22 599 | https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_REINFO/MapServer/0 (`/query`, lotes de 500 por `objectIds`) |

- Capas del servicio `SERV_REINFO`: solo una, **0 "Reinfo - MINEM"** (puntos). maxRecordCount = 2000, pero el servicio **no admite paginación** (`resultOffset` da error 400 "Pagination is not supported"), así que se bajó por lotes de OBJECTID (22 599 de 22 599).
- Según la descripción del servicio: coordenadas UTM declaradas por los mineros inscritos en el REINFO, remitidas por la DGFM del MINEM; carácter **referencial**; corte del **06 nov 2026** (oficio N° 06118-2026-MINEM/DGFM), actualización mensual.
- Columnas conservadas: `OBJECTID, M_TIPO_PERSONA (NATURAL/JURIDICA), ID_UNIDAD (código único del derecho minero), NOMBRE_DM (nombre del derecho minero), DEPARTAMENTO, PROVINCIA, DISTRITO, TIPO_ACT (EXPLOTACION 18 842 / BENEFICIO 3 757), PUBLICAR, FECHA_ACTUALIZACION, lon, lat`.
- Borradas: `NOMBRE_MIN` (apellidos y nombres o razón social), `M_RUC`.
- **No tiene** campo de estado (vigente/suspendido) ni ubigeo. El estado sí está en `oefa_concesiones_reinfo.csv` (ver abajo, campo `ESTADO_REINFO`), que se puede unir por código de derecho minero (`ID_UNIDAD` ↔ `ID_CM_UEA`: el 79 % de las filas de `reinfo.csv` encuentran su código en esa capa; una concesión puede tener varios mineros REINFO).
- Nota: algunos caracteres (Ñ, °) vienen como `?` desde el propio servidor (p. ej. "TORTUGA N? 35").

## b) Minería ilegal y capas relacionadas (OEFA – PIFA)

Carpeta https://pifa.oefa.gob.pe/ags_server/rest/services/MINE_ILEGAL tiene **un solo servicio**: `SERV_INF_MIN_ILE_CONS` (MapServer). (El servicio que sugería el encargo, `SERV_MIN_ILEGAL_INFO_REINFO_ALOJ`, no existe en esa carpeta hoy; no hizo falta porque INGEMMET funcionó.)

Base: https://pifa.oefa.gob.pe/ags_server/rest/services/MINE_ILEGAL/SERV_INF_MIN_ILE_CONS/MapServer/&lt;id&gt; (`/query?where=1=1&outFields=*&returnGeometry=true&outSR=4326&f=json`, paginado con `resultOffset`/`resultRecordCount`=2000).

**Ninguna capa tiene texto de descripción en el servidor** (campo `description` vacío). Lo que sigue sale del nombre de la capa, los alias de campos y los valores.

| id | Capa (nombre en el servidor) | Tipo | Archivo | Filas | Qué contiene |
|---|---|---|---|---|---|
| 0 | Pequeño productor minero y productor minero artesanal | grupo | – | – | grupo de capas 1 y 2 |
| 1 | Pequeño productor minero | polígono | `oefa_pequeno_productor_minero.csv` | 11 870 | derechos mineros de PPM: código, fechas de constancia, derecho minero, dep/prov/dist, área ha, sustancia. Borrados `TIT_MIN`, `RUC`. |
| 2 | Productor minero artesanal | polígono | `oefa_productor_minero_artesanal.csv` | 53 | derecho minero, dep/prov/dist, ubigeo |
| 3 | Minería ilegal y formal - GORES | grupo | – | – | grupo de capas 4–6 (información reportada por gobiernos regionales) |
| 4 | **Minería ilegal** | punto | `ilegal_mineria_ilegal_gores.csv` | 176 | puntos de minería ilegal (TIPO_MINERIA = ILEGAL) reportados por GORE; cod. y nombre de derecho minero, dist/prov/dep, ubigeo, X/Y UTM. Sobre todo Cajamarca (82), Amazonas (49), Tumbes (15). Borrados `RUC_DNI`, `RAZON_SOCIAL`. |
| 5 | Minería formal | punto | `oefa_mineria_formal_gores.csv` | 708 | puntos de minería formal reportados por GORE (TIPO_MINERIA = FORMAL). Borrados `RUC_DNI`, `RAZON_SOCIAL`. |
| 6 | Minería formal - ICA | polígono | `oefa_mineria_formal_ica.csv` | 53 | derechos mineros formales en Ica |
| 7 | **Principios de oportunidad de minería ilegal** | punto | `ilegal_principios_oportunidad.csv` | 182 | casos de minería ilegal atendidos con la fiscalía (caso COFEMA, carpeta fiscal, fechas, estado del caso: atendido en plazo 148, trasladado 16, archivado 15…; estado de la actividad: trasladado a GORE 95, cese 41, persiste 4…), dep/prov/dist, ubigeo. No tiene nombres de personas. |
| 8 | Depósitos de concentrados | polígono | `oefa_depositos_concentrados.csv` | 30 | depósitos de concentrados fiscalizados por OEFA (administrado = empresa) |
| 9 | Depósitos de relave | polígono | `oefa_depositos_relave.csv` | 107 | componentes de relave fiscalizados (empresa, unidad fiscalizable, estado, área) |
| 10 | Concesiones mineras REINFO | polígono | `oefa_concesiones_reinfo.csv` | 14 866 | concesiones con inscritos REINFO: código, concesión, estado de la concesión (Vigente 10 069 / Histórico 4 797), **ESTADO_REINFO (SUSPENDIDO 11 102 / VIGENTE 3 764)**, dep/prov/dist, ubigeo. Borrados `TITULAR`, `RUC`, `MINERO_VIA_FORMALI_DEC`. |
| 11 | Pasivos ambientales mineros - 2025 | punto | `oefa_pasivos_ambientales_2025.csv` | 6 026 | pasivos ambientales (labor minera, residuo, infraestructura…), cuenca, región/prov/dist, derecho minero, ubigeo. Borrado `NOMBRE_TITULAR`. |

Solo las capas 4 y 7 son propiamente "minería ilegal / alertas"; las demás las bajé porque son pequeñas y útiles para contraste.

## c) Minería formal en producción

### MINEM – producción por titular y unidad

Página: https://www.gob.pe/institucion/minem/informes-publicaciones/5472883-produccion-minera

| Archivo original (en `minem_original\`) | URL |
|---|---|
| `5472883-2023.7z` → `2023\` (3 Excel) | https://cdn.www.gob.pe/uploads/document/file/7768910/5472883-2023.7z?v=1774375238 |
| `5472883-2024.7z` → `2024\` (3 Excel) | https://cdn.www.gob.pe/uploads/document/file/7768911/5472883-2024.7z?v=1774375667 |

Cada .7z trae: "Producción metálica Ene - Dic", "Extracción no metálica Ene - Dic", "Extracción carbonífera Ene - Dic". Pie de los Excel: "Cifras Preliminares", Fuente DGM – Dirección de Gestión Minera; 2023 "Cifras ajustadas al 27 de enero de 2025", 2024 metálica "ajustadas al 28 de octubre del 2025".

| CSV | Filas | Detalle |
|---|---|---|
| `produccion_unidades_2023.csv` | 1 275 | metálica 787 + no metálica 466 + carbonífera 22 |
| `produccion_unidades_2024.csv` | 1 246 | metálica 782 + no metálica 443 + carbonífera 21 |

Columnas: `anio, archivo, tipo (metalica/no_metalica/carbonifera), mineral, unidad_medida, etapa, proceso, estrato, titular, unidad, departamento, provincia, distrito, m01..m12, acumulado_anual`.

Cuidado al sumar: en la metálica cada fila es mineral × **etapa** (concentración, fundición, refinación…) × unidad; sumar etapas cuenta doble (ej. cobre 2024: concentración 2 736 237 TMF + fundición + refinación). Para producción minera usar `etapa == CONCENTRACIÓN` (más lixiviación/otras de mina, según el metal). Unidades: TMF para metales base, **Grs.f.** para oro, **Kg.f.** para plata; no metálica y carbón en **TM** (lo dice el título del Excel; la columna no existe en esos archivos y la rellené con "TM"). Los Excel no traen ubigeo ni coordenadas: unir por nombres de dep/prov/dist.

En la misma página también hay 2021, 2022, 2001-2020, 1900-2022, 2025 y ene-set 2026 (no descargados).

### Geocatmin (INGEMMET) – "unidades mineras" con coordenadas

No encontré en geocatmin un servicio llamado "unidades mineras" o "unidades en producción" con la lista completa. Lo más cercano:

| Archivo | Filas | URL | Qué es |
|---|---|---|---|
| `unidades_geocatmin.csv` | 157 | https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_CARTERA_PROYECTOS_MINEROS/MapServer/0 | capa "Proyectos Mineros", descripción "Yacimientos minero actualizado a febrero 2023". Tiene `ESTADO` (Produccion 50, Exploracion 42, Activa 17, …), unidad, lat/long, región/prov/dist, inversión/exportación por año. **No es el universo** de unidades en producción (MINEM tiene ~780 filas metálicas). Borrados `RESPONS`, `REVISADO` (personal INGEMMET). |
| `geocatmin_proyectos_inversion.csv` | 104 | …/SERV_CARTERA_PROYECTOS_MINEROS/MapServer/1 | "Proyectos de Inversión" (cartera) |
| `geocatmin_ueas.csv` | 547 | https://geocatmin.ingemmet.gob.pe/arcgis/rest/services/SERV_UEAs/MapServer/0 | Unidades Económico Administrativas (polígonos → centroide); titulares (empresas), n° de derechos |

Estos servicios de geocatmin tampoco admiten paginación; se bajaron por lotes de OBJECTID.

## d) INEI – Mapa de Pobreza Monetaria Provincial y Distrital 2018

Página: https://www.gob.pe/institucion/inei/informes-publicaciones/3204872-mapa-de-pobreza-provincial-y-distrital-2018

| Archivo | Filas | URL |
|---|---|---|
| `inei_original\Anexo_Estadistico_MapaPobreza2018.xlsx` | – | https://cdn.www.gob.pe/uploads/document/file/3340937/Anexo%20Estad%C3%ADstico.xlsx?v=1656708741 |
| `mapa_pobreza_2018.csv` | 1 874 | derivado del anterior |

Columnas: `ubigeo, departamento, provincia, distrito, sufijo_agrupado, poblacion_proy_2020, pobreza_ic95_inf, pobreza_ic95_sup, ubicacion_pobreza_ranking, grupo_robusto`.

- Se armó desde la hoja **Anexo2** (todos los 1 874 distritos, con jerarquía dep/prov) y se le pegó `grupo_robusto` de la hoja **Anexo1**.
- **El INEI no publica una estimación puntual de pobreza** en este anexo: solo el **intervalo de confianza al 95 %** (inferior/superior), el **grupo robusto** y la **ubicación** (ranking 1 = más pobre … 1874 = menos pobre). No calculé ningún punto medio.
- La población es **proyectada a junio de 2020** (nota 1/ del Excel), no de 2018.
- `sufijo_agrupado` ≠ 0 indica distritos estimados en grupo (desagregados) que comparten el mismo intervalo.
- 1 distrito sin grupo robusto: 150906 (Pachangara), que no figura en el Anexo1 (nota 2/: "la conformación de los grupos robustos excluye los distritos desagregados").
