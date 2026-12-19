# Fuentes del DWH: dónde está cada dato y cómo preguntarlo

Mapa de las fuentes que llegan al conector Da+Cuotas. Cada fila dice dónde
vive el dato, qué herramienta lo resuelve y cómo pedirlo. Las herramientas y
las bases que veas dependen de tu rol: si una no aparece en `listar_metricas`
o en `describir_datos`, tu rol no la tiene. No la busques por otra vía.

Antes de escribir SQL, llama a `describir_datos` con la base de la fila. Las
columnas y las descripciones de allí mandan sobre este mapa.

## Regla de elección

1. Si la fila tiene herramienta de negocio, úsala primero.
2. Si no hay herramienta o no responde a la pregunta, usa `consultar_sql`
   sobre la base indicada, con el nombre cualificado (`base.tabla`).
3. Las bases con rol propio (`contraloria`, `tesoreria_carpeta`) no se cruzan
   con otras en la misma consulta. Haz dos consultas y une el resultado fuera.
4. Cita el `corte_datos` de cada fuente. Dos fuentes con corte distinto no se
   suman ni se restan sin decirlo.

## Mapa

| Fuente                         | Dónde está                                                         | Herramienta                                                        | Cómo preguntar                                                                                                                                                                                                                                                                                                                         |
| ------------------------------ | ------------------------------------------------------------------ | ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tesorería (carpeta compartida) | `tesoreria_carpeta`                                                | `tesoreria_cobertura`, `tesoreria_saldos`, `tesoreria_excepciones` | Empieza por `tesoreria_cobertura`: dice qué se leyó y de qué corte. Para el saldo de un mes, `tesoreria_saldos`. Si devuelve el aviso `SIN_LIBRO_SALDOS`, ese mes no tiene libro de saldos publicado: dilo, no respondas 0. Con SQL, toma antes `corte` y `publicacion` de `tesoreria_carpeta.puntero` y ponlos literales en el WHERE. |
| Bancos por libro SAP           | vistas `finanzas.*`                                                | `bancos_posicion`, `bancos_flujo`, `bancos_excepciones`            | Posición y flujo por cuenta según el libro de SAP. No es el saldo del banco: el DWH no tiene extractos en esta vía y la respuesta lo marca `sin_cobertura`. Para el extracto, usa Tesorería.                                                                                                                                           |
| Cruce KLK con SAP              | `contraloria_cruce`                                                | `klk_sap_cruce`                                                    | Por defecto da el resumen por día y tienda; pide `detalle` para ver factura a factura. Cubre una ventana móvil de 45 días: fuera de ella dilo, no respondas 0.                                                                                                                                                                         |
| SAP PRODUCTIVA                 | `finanzas.sap_*`, `espejo_pbi.sap_prod_*`, `espejo_fin.sap_prod_*` | `contraloria_finanzas` (Contraloría) o `consultar_sql`             | Contabilidad: vistas `finanzas.sap_*`, con historia desde 2022. Inventario y precios: `espejo_pbi.sap_prod_*`, copia diaria con ventanas de 180 días en algunas tablas. `espejo_fin` es el crudo contable, solo admin.                                                                                                                 |
| SBO_IMP (importadora)          | `finanzas.imp_*`, `espejo_pbi.sbo_imp_*`, `espejo_fin.sbo_imp_*`   | `consultar_sql`                                                    | Igual que SAP PRODUCTIVA, pero de la otra sociedad. No sumes las dos sociedades sin regla de consolidación.                                                                                                                                                                                                                            |
| Costeo de importaciones        | `espejo_pbi.sbo_imp_dm_costeo_*`, `contraloria`                    | `consultar_sql`                                                    | La cabecera y las líneas se unen por `docentry`. Contraloría tiene su copia depurada en `contraloria`.                                                                                                                                                                                                                                 |
| KLK (facturación de tienda)    | `espejo_pbi.klk_*`, `contraloria`                                  | `klk_facturas_por_pago`, `klk_conciliacion_cashea`                 | Facturas por medio de pago y conciliación con Cashea: ver `klk-cashea.md`. Algunas vistas de Contraloría se refrescan cada 30 minutos; el resto, una vez al día.                                                                                                                                                                       |
| Cashea                         | `espejo_pbi.cashea_*`, `contraloria`                               | `klk_conciliacion_cashea`                                          | Órdenes, pagos, cuotas y recompras. Copia diaria. Para el cruce con KLK, la herramienta; para el detalle, SQL.                                                                                                                                                                                                                         |
| Mambu (cartera BNPL)           | `espejo_mambu`                                                     | métricas de cartera de `listar_metricas`                           | Préstamos, cuotas, pagos y clientes casi en vivo. Para saldos, mora y colocación usa la métrica antes que SQL.                                                                                                                                                                                                                         |
| MambuDB                        | `espejo_pbi.mambudb_*`                                             | `consultar_sql`                                                    | Copia diaria de la base auxiliar de Mambu: clientes, créditos, cuotas, pagos y equipos. Para la cartera usa antes `espejo_mambu`.                                                                                                                                                                                                      |
| Ecommerce (app y web)          | `espejo_mambu.sql_*`                                               | `consultar_sql`                                                    | Pedidos, líneas, usuarios y favoritos al día salen de `espejo_mambu.sql_*`. Las tablas `espejo_pbi.ecommerce_*` son una copia congelada el 8-dic-2026: no las uses para datos actuales ni cruces sus ids con `sql_*`.                                                                                                                  |
| Mixia (equipos vendidos)       | `mixia_traza`                                                      | `consultar_sql` (solo admin)                                       | Une cada equipo con su préstamo por corte. Hay corte los días 12 y 28: filtra siempre por el último corte completo de `equipo_venta_cortes`. Lleva datos de personas: solo la persona por la que se pregunta, salvo «BUEN USO (admin)».                                                                                                |

## Preguntas de ejemplo (ficticias)

- «¿Cuánto había en bancos a fin de noviembre según Tesorería y según SAP?»:
  `tesoreria_saldos` para el mes y `bancos_posicion` para el libro. Da las dos
  cifras con su corte y la diferencia, sin elegir una.
- «¿Cuántos pedidos de la app hubo ayer?»: `consultar_sql` sobre
  `espejo_mambu.sql_*`, nunca sobre `espejo_pbi.ecommerce_*`.
- «¿Qué facturas de KLK de la tienda X no están en SAP?»: `klk_sap_cruce` con
  `detalle` y el filtro de estado.
- «¿Qué equipos vendidos con Mixia no tienen préstamo?»: `consultar_sql` sobre
  `mixia_traza` en el último corte y el motivo de `equipo_venta_motivos`.
