# Cómo cruzar KLK y Cashea

Usa solo las herramientas que el MCP muestra en la sesión. Las fechas de los
ejemplos son ficticias. Sustitúyelas por el intervalo solicitado, con las dos
fechas incluidas. Si falta un día, indica hasta dónde llega cada fuente.

## 1. Facturas que se cobraron con Cashea

Para «¿cuánto se cobró con Cashea por tienda?» llama a `klk_facturas_por_pago`.

```json
{"desde":"2026-06-15","hasta":"2026-06-15","fecha":"cobro","medio":"CASHEA","vista":"resumen"}
```

Para ver las facturas emitidas ese día, cambia `fecha` a `emision` y `vista` a
`detalle`. Para limitar la consulta a una sucursal, añade el identificador de
KLK en `tienda` como texto. Conserva los ceros iniciales.

Una factura puede tener varias líneas del mismo medio. Separa las referencias
sin cabecera, anuladas y con nota de crédito. Una factura mixta puede tener un
total mayor que la parte cobrada con Cashea. No sumes ambos importes.

## 2. Cobro de KLK frente a la orden de Cashea

Empieza con `klk_conciliacion_cashea` por tienda y mes.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"resumen"}
```

Para investigar las diferencias de importe, solicita el detalle y comprueba
el indicador de acuerdo de importe en las referencias con un único candidato.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"detalle"}
```

Revisa aparte la vista `huerfanos` para el sentido inverso, desde el proveedor
hacia KLK. El número de factura puede repetirse en otra tienda o fecha. Si
hay varias órdenes candidatas, conserva la ambigüedad. No atribuyas el importe
de una orden a todas las candidatas.

- Usa la vista `calidad` para comprobar cada sucursal y mes. Suma los conteos
  antes de calcular porcentajes. Las candidatas incluyen las ambiguas; las
  únicas, no. Si faltan datos o un mapa fiable, indica qué queda sin medir. Una
  clave que no se pudo comparar no prueba que falte una orden del proveedor.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"calidad"}
```

- Mantén `unica_factura` y `unica_sufijo` en grupos separados. El número final
  aporta evidencia más débil que la factura completa normalizada. Un importe
  coincidente no demuestra que se trate de la misma orden.
- Informa cuántas referencias se pudieron vincular sobre el total y, dentro
  de cada grupo, en cuántas coincidió el importe. Excluye las ambiguas de las
  sumas de importes vinculados.
- Para un cruce válido, contrasta la parte cobrada por Cashea en KLK con la
  venta del proveedor menos lo pagado en caja. Expresa la diferencia con el
  signo que devuelve la herramienta. Separa anulaciones y notas de crédito.

## 3. Cuotas del comprador

En `klk_conciliacion_cashea`, selecciona `pagos_comprador` para agrupar pagos
vinculados por mes, tienda y moneda. Aquí el intervalo corresponde a la fecha
del movimiento, incluso cuando la orden se creó en otro mes.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"pagos_comprador","moneda":"VES"}
```

Para ver esos pagos uno a uno, usa `pagos_comprador_detalle` con los mismos
filtros. El resumen trae una fila TOTAL por moneda; no las sumes entre sí.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"pagos_comprador_detalle","moneda":"USD"}
```

Consulta `excepciones_pagos` por separado. Usa el archivo, la hoja y la fila de
origen para localizar cada movimiento pendiente de revisión.

```json
{"desde":"2026-06-01","hasta":"2026-06-30","vista":"excepciones_pagos","moneda":"VES"}
```

Para un solo estado, añade `estado` (por ejemplo `redondeada_candidata`). La
`orden_propuesta` de una excepción es una pista, no un enlace: no la sumes a
los pagos vinculados. Si la respuesta trae `aviso`, el rango pasa de
`cubierto_hasta_pagos`: lo posterior no está cargado, no es un cero.

Revisa la fecha de movimiento y la moneda original. Si un pago abarca varias
cuotas, cuenta el importe una vez. Mantén separados USD y VES. Sumar un importe
con su equivalente duplicaría el pago.

Una referencia formada solo por ceros no acredita una factura.
Si un archivo perdió dígitos del número de orden, una candidata por tienda,
factura y fecha queda pendiente de verificación. Informa aparte los pagos sin
orden, las facturas discordantes y los pagos anteriores a la compra. No uses
las cuotas para calcular cuánto liquidó el proveedor a la empresa.

## 4. Por qué difieren dos listados

Confirma primero si cada fila es un cobro, una factura o una asociación
entre referencia y factura. Alinea intervalos, fecha de cobro o de emisión,
tienda, caja o serie cuando aplique, moneda, anulaciones y notas de crédito.
Conserva el número original y los ceros iniciales.

1. Comprueba que cada lado contiene las claves necesarias. Una vinculación
   propuesta por similitud no reemplaza la referencia registrada en origen.
2. Cuenta las repeticiones de cada clave antes de unir. Compara los conjuntos
   de claves en ambos sentidos y deja las claves incompletas aparte. Si hay
   pagos parciales, conserva sus importes antes de agrupar por factura.
3. Para cada diferencia comprueba la regla que la explica en ambos orígenes.
   Si falta uno de los listados, entrega la población disponible y señala
   lo que no se pudo contrastar.

Ejemplo ficticio con una sola tienda y caja. Para la misma referencia el
listado A incluye las facturas `001` y `002`. B contiene `002`, `003` y
`004`. Hay una factura común, una solo en A y dos solo en B. La diferencia
neta de una factura oculta tres casos por revisar. Ninguno prueba por sí
solo un cobro duplicado.

## 5. Control de entrega

Informa las fuentes, fechas de corte, coincidencias, diferencias y excepciones.
Si `truncado` es verdadero, hay más filas. Continúa con el `cursor` devuelto y
los filtros originales. Si cambia el corte, reinicia la consulta antes de unir
páginas. Para Excel o CSV sigue la guía `de-chat-a-reporte`.
