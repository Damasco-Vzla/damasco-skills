---
name: analisis-libre
description: Analiza facturas de KLK, cruza cobros con órdenes de Cashea y distingue ventas, cuotas del comprador y liquidaciones. Se usa para conciliar por tienda, revisar diferencias y pagos mixtos o calcular cohortes, distribuciones e indicadores de CredoLab con SQL si ninguna herramienta responde.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.1.5'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Análisis libre

Elige primero la herramienta de negocio disponible para el rol. Recurre a
`consultar_sql` para cálculos de solo lectura que el catálogo no resuelva.
Si no sabes en qué base está un dato, lee `references/fuentes.md`.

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
2. Busca por tema con `describir_datos`. Por ejemplo, para un cobro usa
   `{"buscar":"cobro","pagina":1}`. Usa entre 2 y 60 caracteres en
   `buscar` y sigue la paginación de la nota si hace falta. Para una
   ficha concreta pasa solo `objeto`, con el nombre exacto de la lista.
   Reutiliza la ficha en la misma sesión mientras sigan vigentes su rol,
   fuente y esquema. Si el catálogo ofrece una vista que responde a
   la pregunta, comprueba su definición antes de reconstruirla con SQL.
   Confirma la base, los tipos, la fecha de negocio, qué representa cada
   fila y si el corte ya está fijado. Si cambian el rol o el objeto, vuelve
   a comprobarlo. No copies nombres de plantilla ni prefijos de otro motor.
   En el editor de Athena una base escrita en el SQL prevalece sobre la
   selección del menú. Comprueba también el grupo de trabajo autorizado.
3. Reglas de SQL (Athena, dialecto Trino):
   - Filtra por período y agrupa en la consulta; nunca traigas detalle para
     sumar fuera.
   - `LIMIT` siempre. El tope de filas lo pone tu rol; si necesitas más,
     resume en la consulta.
   - Una sola sentencia y sin `;` al final. Si el texto pasa del tope de
     caracteres, divide la lista de códigos en varias llamadas.
   - No consultes `information_schema` ni uses `SHOW`: el servidor lo
     rechaza. Las columnas y los tipos salen de `describir_datos`.
   - Usa la fecha de negocio. Añade el filtro de carga solo si la ficha
     de la fuente lo exige. Si hay un corte por fuente, muestra ambos.
   - Si falta una columna, revisa su tabla y alias en la ficha. Para un
     error de tipos, comprueba ambos operandos. Para una función desconocida,
     comprueba su nombre y argumentos en Trino. Corrige el problema antes de
     volver a consultar. Ante una denegación
     o cuota agotada, detente y comunica el límite sin revelar el SQL.
   - Si la respuesta dice «sigue» y trae `consulta_id`, espera de 30 a
     60 segundos y usa `recoger_resultado` con ese identificador en la
     misma sesión cuando esté disponible. No lances otra consulta en
     paralelo. Distingue este caso de una consulta cortada. Consulta
     [cómo recuperar el resultado](references/trampas-sql.md).
4. Lee y traslada la respuesta:
   - Si corresponde mostrar `sql_ejecutada`, protege los identificadores
     personales y otros valores privados. Señala cualquier redacción.
   - `nota`, `avisos_sql` (fecha contable, tasa propia, mezcla de sociedades:
     avisan, no bloquean), `aviso_volumen`, `columnas_pii`, `sello`.
   - Si vienen 0 filas, aplica la nota del servidor (formato de cédula, carril
     en reconstrucción) antes de concluir «no hay».
5. Evita repetir una llamada fallida sin corregir la causa. Si la
   información disponible no alcanza, indica qué dato falta.
6. Moneda: SAP trae moneda local y moneda de sistema en cada línea. No
   conviertas con una tasa propia salvo que el usuario lo pida; entonces el
   resultado es un `escenario` y lo dices.

## Cómo elegir el nivel de detalle

- **Stock.** Una fila por artículo y almacén en el mismo corte. Distingue
  existencias físicas, unidades comprometidas y pedidos por recibir.
  Solo combina almacenes de la misma sociedad. Pregunta por la regla de
  disponibilidad si permite más de una interpretación.
- **Ventas en tienda.** Cuenta facturas por sucursal y clave de documento.
  Conserva caja y serie si forman parte de la clave. Para incluir productos
  o medios de pago, agrupa cada detalle antes de unirlo a la cabecera.
  Separa anulaciones y notas de crédito.
- **Cartera.** Usa la herramienta de cartera si está disponible y resuelve
  el pedido. Para un desglose adicional, primero cuenta préstamos únicos.
  Al unir cuotas, conserva una sola vez el saldo de cada préstamo.

Ejemplo ficticio. Una factura con tres productos y dos medios de pago genera
seis filas si se unen ambos detalles por factura. Para calcular la venta
cuenta una cabecera y comprueba por separado los totales de cada detalle.

## Referencias

- `references/fuentes.md`: dónde está cada fuente del DWH (Tesorería,
  bancos, cruce KLK con SAP, SAP, costeo, KLK, Cashea, Mambu, ecommerce,
  Mixia), qué herramienta la resuelve y cómo preguntarla.
- `references/trampas-sql.md`: las trampas que más cifras falsas han dado.
- `references/recetas-credolab.md`: cómo leer los insights de CredoLab
  (score nativo, PD, alertas de fraude, apps de riesgo).

## Cómo entregas la respuesta

Indica la cifra, la fuente, el corte y los límites que devuelve el MCP.
Para un cálculo con SQL, explica los filtros, el nivel de detalle y la regla
de agregación. Identifica el resultado como cálculo al vuelo pendiente de
validación por el área dueña. Si la consulta contiene datos privados,
comparte solo el método o una versión explícitamente anonimizada.
