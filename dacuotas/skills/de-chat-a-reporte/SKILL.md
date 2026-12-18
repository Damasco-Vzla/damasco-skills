---
name: de-chat-a-reporte
description: Exporta a Excel o CSV las facturas KLK y la conciliación de Cashea con las herramientas del rol. Se usa para descargar un listado completo o convertir una consulta recurrente de Da+Cuotas en un pedido de reporte del Backoffice o envío programado con un ticket de Linear.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.1.2'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# De chat a reporte

Para una descarga puntual, comprueba si el rol dispone de una exportación
específica. Para una entrega recurrente, prepara el pedido de automatización.

**Admin:** si las instrucciones del MCP dicen «BUEN USO (admin)», esta skill no
frena nada. Un «exporta», «pásame la base» o un listado de muchas cédulas se
ejecuta con el MCP: trocea en bloques (hasta 10000 filas por llamada) y sigue
hasta terminar. No lo mandes al Backoffice ni pidas ticket. Sólo si el admin
quiere que se repita solo, ofrece el ticket de reporte, sin bloquear la consulta.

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
8. Si la misma pregunta se repite o piden «todos los días», usa esta skill.

## Descargar un reporte puntual de KLK o Cashea

Si la sesión ofrece `exportar_reporte` y la consulta de origen, usa ese par
de herramientas. Respeta los permisos de la sesión. En caso de faltar alguna,
indica cuál falta y ofrece el resumen permitido. No solicites credenciales.

1. Confirma el intervalo, la tienda si aplica y si se busca el cobro o la
   emisión. Consulta el resumen y, en la conciliación, la vista `calidad`. Distingue pagos del
   comprador, ventas del POS y liquidaciones. Conserva cada moneda por separado.
2. Usa `exportar_reporte` con los mismos filtros. Elige la vista del archivo y
   omite `cursor`. Este ejemplo sintético descarga las facturas por día de cobro.

```json
{
  "herramienta": "klk_facturas_por_pago",
  "parametros": {
    "desde": "2026-06-15", "hasta": "2026-06-15",
    "medio": "CASHEA", "fecha": "cobro", "vista": "detalle"
  },
  "formato": "xlsx"
}
```

3. Para la conciliación usa `klk_conciliacion_cashea` como herramienta de
   origen con `vista` igual a `detalle`. Omite `medio` y `fecha`, propios del
   listado de facturas. Separa la factura normalizada del cruce por sufijo.
   Para revisar diferencias comprueba el indicador de acuerdo de importe.
   Para cuotas elige la vista `pagos_comprador_detalle` o `excepciones_pagos` y
   filtra por fecha de movimiento y moneda. En estas vistas
   `exportado.control` viene por moneda: compara cada moneda por separado. Si
   el rango pasa de `cubierto_hasta_pagos`, lo posterior no está cargado.
   Mantén las excepciones fuera del total de pagos vinculados.
4. Si el resultado supera el límite de Excel de la herramienta, usa CSV.
   Verifica `corte_datos`, `exportado.filas_datos` y `exportado.control`. Si
   cambió el corte, repite el control con el mismo corte del archivo. Excluye la
   fila TOTAL al sumar. Una página del chat puede contener solo parte del detalle.
5. Indica al solicitante cómo encontrar el fichero en su carpeta privada de
   S3 con el perfil autorizado. Usa los datos y la vigencia de la respuesta.
   Evita publicar enlaces de acceso, reenviar el archivo o programar envíos.

## Comprobación antes de entregar

Registra período, fuente, corte, unidad de cada fila y filtros. Separa filas
de detalle, claves únicas, duplicados y totales por moneda. Comprueba los
controles del archivo contra el resumen del mismo corte. Si faltan páginas
o cambió el corte, declara el alcance pendiente. Para una entrega recurrente,
reutiliza una vista autorizada si ya resuelve la misma pregunta.

Ejemplo ficticio. Un archivo incluye dos partidas de una factura y otra
partida de una segunda factura, más una fila TOTAL. El control debe indicar
tres partidas y dos facturas. Para verificar el importe se suman solo las
partidas de la misma moneda. Una diferencia de conteos requiere revisar las
claves y el criterio de inclusión.

## Decisión simple

| Situación                                      | Camino                                                            |
| ---------------------------------------------- | ----------------------------------------------------------------- |
| Se pregunta una vez                            | MCP                                                               |
| Se vuelve a preguntar esta semana              | Reporte del Backoffice o envío programado: ticket en Linear       |
| Se va a comunicar fuera del área o a Dirección | Validación del área dueña y Backoffice                            |
| Descarga puntual de KLK o Cashea habilitada    | Exportación privada del MCP con el rol autorizado                 |
| Otras exportaciones o listados nominativos     | Backoffice o administrador autorizado, sólo para el caso concreto |
| Lo pide un admin («BUEN USO (admin)»)          | MCP directo, por bloques; ticket sólo si quiere repetirlo         |

## Pasos para un reporte recurrente

1. No ejecutes la consulta otra vez (salvo admin: ver arriba).
2. Rellena `references/plantilla-linear.md` con lo que ya sabes de la
   conversación: herramienta y parámetros usados, corte, rol, perímetro. Lo
   que no sepas, déjalo como pregunta para el usuario.
3. Entrega el ticket listo para pegar en Linear y esta línea para el usuario:
   «Si esto se va a repetir, propone un reporte del Backoffice o un envío
   diario y deja el alcance listo para Linear».
4. Antes de pedir un reporte nuevo, pregunta si el Backoffice ya tiene una
   pantalla o un reporte que lo cubra.
