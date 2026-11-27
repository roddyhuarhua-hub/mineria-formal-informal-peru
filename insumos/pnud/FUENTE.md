# IDH distrital – PNUD Perú

**Fuente:** PNUD Perú, *Informe sobre Desarrollo Humano 2025 – Actuar, confiar y conectar caminos*, Anexo 1: «IDH 2017-2024 a nivel distrital».

- Página de la publicación: https://www.undp.org/es/peru/publicaciones/informe-sobre-desarrollo-humano-2025-actuar-confiar-y-conectar-caminos
- Excel descargado: https://www.undp.org/sites/g/files/zskgke326/files/2025-06/anexo_1-idh_2017-2024_a_nivel_distrital.xlsx
  (2 321 041 bytes, SHA-256 `9d2e371e65b550e27cf7c1c7bb6d3dae28e50c5b230461f44e227a1d605321c4`)
- Informe completo con anexos metodológicos: https://www.undp.org/sites/g/files/zskgke326/files/2025-07/informe_sobre_desarrollo_humano_pnud_2025-version_digital_con_anexos.pdf
- Fecha de descarga: 27 de noviembre de 2026.

El Excel no se sube al repositorio. Hay una copia local en `Data-Science-Python/_mineria/pnud/`.

## Qué trae el Excel

El Excel tiene una sola hoja («Anexo I -IDH»), con una fila por ubigeo para el país, los departamentos, las provincias y los distritos. Para cada año de 2017 a 2024 trae siete columnas:

| Columna en el Excel | Columna en `idh_distrital.csv` |
|---|---|
| Población | `poblacion` (redondeada a entero) |
| Esperanza de Vida al Nacer | `esperanza_vida` (años) |
| Valor esperado de años de educación en el hogar | `educacion_esperada_hogar` (índice de 0 a 1) |
| Años de educación | `anios_educacion` (años promedio) |
| Ingreso real per cápita del hogar | `ingreso_pc` (soles mensuales, en términos reales) |
| IDH | `idh` (de 0 a 1) |
| Ranking | `ranking` (1 = mayor IDH entre los 1 874 distritos) |

El Excel no trae hojas de notas ni comentarios. El año base del ingreso real y el cálculo exacto de cada componente están en el anexo metodológico del informe completo (PDF de arriba).

**Cambio de método respecto a la serie 2003-2019:** la serie anterior del PNUD («El reto de la igualdad», 2019) medía la educación con el porcentaje de población con secundaria completa. Esta edición la mide con el «valor esperado de años de educación en el hogar». No mezclar las dos series sin revisar el método.

## `idh_distrital.csv`

- Una fila por distrito y año: 1 874 distritos × 8 años (2017-2024) = 14 992 filas.
- `ubigeo` es el ubigeo INEI de 6 dígitos y debe leerse como texto (`dtype={"ubigeo": str}`).
- Los nombres de departamento y provincia salen de las filas de nivel superior del mismo Excel (ubigeos `DD0000` y `DDPP00`).
- Revisión: hay 1 874 distritos en cada año, ningún valor falta y el IDH distrital va de 0,267 a 0,888.
