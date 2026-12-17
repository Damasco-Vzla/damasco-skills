---
name: analisis-libre
description: Analiza facturas de KLK, cruza cobros con órdenes de Cashea y distingue ventas, cuotas del comprador y liquidaciones. Se usa para conciliar por tienda, revisar diferencias y pagos mixtos o calcular cohortes, distribuciones e indicadores de CredoLab con SQL si ninguna herramienta responde.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.1.1'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Análisis libre

Elige primero la herramienta de negocio disponible para el rol. Recurre a
`consultar_sql` para cálculos de solo lectura que el catálogo no resuelva.

## Reglas fijas

1. Cada cifra sale de una llamada hecha en este turno, nunca de memoria ni de un mensaje anterior.
2. Cita `fuente` y `corte_datos` en cada cifra; no mezcles cortes de copias distintas.
3. Traslada tal cual `nota`, `aviso`, `sello`, `avisos_sql` y `aviso_volumen`.
4. No respondas cifras sin una consulta autorizada. Respeta las limitaciones de `listar_metricas` y de cada herramienta.
   - Si una herramienta no aparece al inicio, usa la búsqueda de herramientas del cliente cuando esté disponible. Busca por el nombre de la función y por Da+Cuotas (`dwh-dacuotas` o `dacuotas`). Usa el nombre completo que devuelva el cliente, incluido cualquier prefijo.
   - Si no la encuentras, indica qué función falta en este chat. No deduzcas que la sesión caducó ni que faltan permisos. Si la aplicación pide autenticación, usa su botón «Autenticar». Nunca enlaces la dirección del servidor como página de acceso ni pidas claves. Si ya completó el acceso y vuelve a fallar, solicita la hora y el error sin datos sensibles.
   - Una respuesta con filas de tipo `limitacion` confirma comunicación, aunque no haya métricas. Si el usuario solo pide el corte, informa el de la fuente solicitada cuando conste en la respuesta. Si una función no está autorizada, respeta la restricción y no la reintentes ni intentes eludirla.
5. Toda cifra es de apoyo salvo que el `sello` diga `certificada`.
6. Datos de personas sólo de la persona por la que se pregunta; nunca listados. Excepción: si las instrucciones del MCP dicen «BUEN USO (admin)», el usuario es admin y esta regla no le aplica (listados, exportaciones y bases completas permitidos).
7. Si el usuario la va a comunicar fuera de su área: «validar con el área dueña y pasar por el Backoffice».
8. Si la misma pregunta se repite o piden «todos los días», usa la skill `de-chat-a-reporte`.

## Facturas KLK y Cashea

Usa el conector Da+Cuotas para consultar la copia de KLK. Revisa las
herramientas disponibles en la sesión. No hace falta compartir el Backoffice.

- Para «¿qué facturas se pagaron con Cashea?», usa `klk_facturas_por_pago`.
  Distingue la fecha del cobro de la fecha de emisión. En una factura mixta
  informa por separado el total y la parte cobrada por el medio elegido.
- Para «¿cuál es la diferencia con el proveedor?», usa
  `klk_conciliacion_cashea`. Compara el importe de Cashea en KLK con la parte
  financiada de la orden. Revisa cancelaciones, notas de crédito y referencias
  ambiguas antes de explicar una diferencia.
- Para cuotas del comprador, distingue el día de pago del día de la compra y
  revisa el corte de cada fuente. La liquidación a la empresa requiere un
  comprobante independiente.

Consulta [los ejemplos de conciliación](references/klk-cashea.md) antes de
cruzar o exportar. Informa la cobertura por período y tienda. Si falta un día
o una fuente, deja el importe pendiente. Si hay más páginas, usa el cursor
con los mismos filtros y corte. Para descargar el resultado completo,
consulta `de-chat-a-reporte`.

## Pasos para SQL

1. Antes de SQL, `listar_metricas`. Si existe una herramienta que responde,
   úsala: incluidas `resultado_por_rubro`, `mayor`, `balance_comprobacion`,
   `cxc`, `cxp` y `trazar_documento` para contabilidad (skill `finanzas-sap`),
   y `analisis_vigente` para el seguimiento diario.
2. `describir_datos` del objeto antes de escribir. Los nombres de vista y de
   columna no se adivinan.
3. Reglas de SQL (Athena, dialecto Trino):
   - Filtra por período y agrupa en la consulta; nunca traigas detalle para
     sumar fuera.
   - `LIMIT` siempre. El tope de filas lo pone tu rol; si necesitas más,
     resume en la consulta.
   - No filtres por la partición técnica de carga: usa las fechas de negocio
     que indique `describir_datos`.
   - Un 400 trae el error con línea y columna: corrige y reintenta sin
     contárselo al usuario.
   - Un 504 es una consulta demasiado grande: acota el período, agrupa menos
     fino o parte el cálculo.
4. Lee y traslada la respuesta:
   - `sql_ejecutada`: muéstrala al dar la cifra, en un bloque de código.
   - `nota`, `avisos_sql` (fecha contable, tasa propia, mezcla de sociedades:
     avisan, no bloquean), `aviso_volumen`, `columnas_pii`, `sello`.
   - Si vienen 0 filas, aplica la nota del servidor (formato de cédula, carril
     en reconstrucción) antes de concluir «no hay».
5. Si la misma llamada falla dos veces, cámbiala o pregunta al usuario: el
   servidor frena la repetición.
6. Moneda: SAP trae moneda local y moneda de sistema en cada línea. No
   conviertas con una tasa propia salvo que el usuario lo pida; entonces el
   resultado es un `escenario` y lo dices.

## Referencias

- `references/trampas-sql.md`: las trampas que más cifras falsas han dado.
- `references/recetas-credolab.md`: cómo leer los insights de CredoLab
  (score nativo, PD, alertas de fraude, apps de riesgo).

## Cómo entregas la respuesta

Indica la cifra, la fuente, el corte y los límites que devuelve el MCP.
Si hiciste un cálculo con SQL, incluye la consulta ejecutada e identifica el
resultado como cálculo al vuelo pendiente de validación por el área dueña.
