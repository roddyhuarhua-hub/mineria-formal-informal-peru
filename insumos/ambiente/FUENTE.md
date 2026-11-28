# Datos ambientales del OEFA

Fuente: portal de datos abiertos del OEFA, https://datosabiertos.oefa.gob.pe
Descarga: 27 de noviembre de 2026. Se bajó el archivo original completo (xlsx) de cada recurso,
no el `data.csv` de la API (que se corta en 999 filas), y se convirtió a CSV UTF-8 sin cambiar
filas ni columnas. `agua_eac.csv.gz` está comprimido con gzip porque pasa de 50 MB.

| Archivo | Vista | Archivo original |
|---|---|---|
| agua_eat.csv | https://datosabiertos.oefa.gob.pe/dataviews/257406/eat-componente-ambiental-agua/ | /datasets/194316-eat-componente-ambiental-agua.download/ (EAT - Agua.xlsx) |
| agua_eac.csv.gz | https://datosabiertos.oefa.gob.pe/dataviews/258915/eac-componente-ambiental-agua/ | /datasets/195893-eac-componente-ambiental-agua.download/ (EAC_Agua.xlsx) |
| agua_eaf.csv | https://datosabiertos.oefa.gob.pe/dataviews/258910/eaf-componente-ambiental-agua/ | /datasets/195888-eaf-componente-ambiental-agua.download/ (EAF_Agua.xlsx) |
| agua_eas.csv | https://datosabiertos.oefa.gob.pe/dataviews/258906/eas-componente-ambiental-agua/ | /datasets/195884-eas-componente-ambiental-agua.download/ (EAS_Agua.xlsx) |
| agua_ipash.csv | https://datosabiertos.oefa.gob.pe/dataviews/260224/ipash-componente-ambiental-agua/ | /datasets/196729-ipash-componente-ambiental-agua.download/ (IPASH_Agua.xlsx) |
| agua_isim.csv | https://datosabiertos.oefa.gob.pe/dataviews/260039/isim-componente-ambiental-agua/ | /datasets/196653-isim-componente-ambiental-agua.download/ (ISIM_Agua.xlsx) |
| sed_eat.csv | https://datosabiertos.oefa.gob.pe/dataviews/257411/eat-sedimento/ | /datasets/194321-eat-sedimento.download/ (EAT - Sedimento.xlsx) |
| sed_eac.csv | https://datosabiertos.oefa.gob.pe/dataviews/258913/eac-sedimento/ | /datasets/195891-eac-sedimento.download/ (EAC_Sedimento.xlsx; la vista 262258 apunta al mismo archivo) |
| sed_eaf.csv | https://datosabiertos.oefa.gob.pe/dataviews/260373/eaf-sedimento/ | /datasets/196753-eaf-sedimento.download/ (EAF_Sedimento.xlsx) |
| sed_eas.csv | https://datosabiertos.oefa.gob.pe/dataviews/258907/eas-sedimento/ | /datasets/195885-eas-sedimento.download/ (EAS_Sedimento.xlsx) |
| sed_ipash.csv | https://datosabiertos.oefa.gob.pe/dataviews/260223/ipash-sedimento/ | /datasets/196728-ipash-sedimento.download/ (IPASH_Sedimento.xlsx) |
| sed_isim.csv | https://datosabiertos.oefa.gob.pe/dataviews/260040/isim-sedimento/ | /datasets/196654-isim-sedimento.download/ (ISIM_Sedimento.xlsx) |
| sinada.csv | https://datosabiertos.oefa.gob.pe/dataviews/262247/denuncias-sinada-2019-2025/ | /datasets/197779-denuncias-sinada-2019-2025.download/ (Denuncias_SINADA.xlsx) |

Siglas: EAT evaluación ambiental temprana, EAC de causalidad, EAF focalizada, EAS de seguimiento,
IPASH identificación de pasivos del subsector hidrocarburos, ISIM identificación de sitios impactados.

## Estructura

Agua y sedimento vienen en formato largo (una fila por punto, fecha y parámetro):
`Número de informe, Nombre de la Evaluación, Etapa, Componente ambiental, Procedencia de la Muestra,
Procedencia Especifica de la Muestra, Nombre del punto, Este, Norte, Altitud, Zona, Datum,
Descripción de ubicación, Tipo de muestra, Tipo de análisis, [Etapa de extracción secuencial, solo sedimento],
Fecha, Hora, Valor, Parámetro, Unidad de medida`.

- Ubicación: coordenadas UTM (`Este`, `Norte`, `Zona` 17/18/19, `Datum` WGS84). No hay ubigeo ni distrito.
  En EAC hay filas con `Zona`, `Este`, `Norte` y `Altitud` = "Confidencial".
- `Valor` es texto: los resultados bajo el límite de detección vienen como "<0.100".
- No trae ECA ni límite máximo; hay que unirlo aparte (ECA agua: D.S. 004-2017-MINAM).

SINADA: una fila por denuncia con `DEPARTAMENTO, PROVINCIA, DISTRITO` (nombres, sin ubigeo),
`FECHA DE REGISTRO`, `ACTIVIDAD ECONOMICA`, indicadores 0/1 del componente afectado y `ESTADO`.

## Privacidad

Se revisaron los encabezados buscando nombres, DNI, RUC, datos de contacto o del denunciante.
Ninguno de los 13 archivos trae esas columnas, así que no se borró ninguna columna.
`Nombre de la Evaluación` y `Nombre del punto` se refieren a estudios y puntos de muestreo, no a personas.
