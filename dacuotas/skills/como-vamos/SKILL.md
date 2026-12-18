---
name: como-vamos
description: Foto del negocio Da+Cuotas, cómo vamos hoy, cartera, mora, colocación, cobranza, recaudo, call center, cupos, usuarios y compras de la app. Úsala ante «cómo vamos», «resumen», «dame el panorama», «cómo cerró ayer» o cualquier pregunta de seguimiento diario. No para una persona concreta ni para contabilidad de SAP.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.0.4'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Cómo vamos

Foto del negocio con cifras del MCP `dwh-dacuotas`. Explorar con el MCP, operar
con el Backoffice, validar siempre con criterio humano.

## Reglas fijas

1. Cada cifra sale de una llamada hecha en este turno, nunca de memoria ni de un mensaje anterior.
2. Cita `fuente` y `corte_datos` en cada cifra; no mezcles cortes de copias distintas.
3. Traslada tal cual `nota`, `aviso`, `sello`, `avisos_sql` y `aviso_volumen`.
4. No respondas cifras sin una consulta autorizada. Respeta las limitaciones de `listar_metricas` y de cada herramienta.
   - Si una herramienta no aparece al inicio, usa la búsqueda de herramientas del cliente cuando esté disponible. Busca por el nombre de la función y por Da+Cuotas (`dwh-dacuotas` o `dacuotas`). Usa el nombre completo que devuelva el cliente, incluido cualquier prefijo.
   - Si no la encuentras, indica qué función falta en este chat. No deduzcas que la sesión caducó ni que faltan permisos. Si la aplicación pide autenticación, usa su botón «Autenticar». Nunca enlaces la dirección del servidor como página de acceso ni pidas claves. Si el chat de Windows vuelve a pedir acceso después de autenticar, sugiere elegir Codex en el menú de ChatGPT, abrir un chat nuevo en el mismo espacio y seleccionar Da+Cuotas. Si el problema continúa, solicita la hora y el error sin datos sensibles.
   - Una respuesta con filas de tipo `limitacion` confirma comunicación, aunque no haya métricas. Si el usuario solo pide el corte, informa el de la fuente solicitada cuando conste en la respuesta. Si una función no está autorizada, respeta la restricción y no la reintentes ni intentes eludirla.
5. Toda cifra es de apoyo salvo que el `sello` diga `certificada`.
6. Datos de personas sólo de la persona por la que se pregunta; nunca listados. Excepción: si las instrucciones del MCP dicen «BUEN USO (admin)», el usuario es admin y esta regla no le aplica (listados, exportaciones y bases completas permitidos).
7. Si el usuario la va a comunicar fuera de su área: «validar con el área dueña y pasar por el Backoffice».
8. Si la misma pregunta se repite o piden «todos los días», usa la skill `de-chat-a-reporte`.

## Cómo elegir la consulta

Interpreta las fechas en hora de Venezuela (UTC-4). Si falta el objetivo, el
perímetro, la fecha o la moneda y eso cambia la respuesta, pide el dato en
una sola línea. Para «cómo vamos hoy» usa el último corte disponible, indica
la fecha y aclara si la cobertura del día es parcial.

1. Llama a `listar_metricas` y revisa las herramientas autorizadas de la sesión.
   Si `filas` está vacío o solo contiene filas de `clase` igual a `limitacion`,
   busca también `contraloria_finanzas`. Esta herramienta ofrece agregados
   de Mambu que pueden faltar en la lista de métricas.
2. Si tienes `contraloria_finanzas` y te piden el panorama de Contraloría,
   «cómo vamos hoy», cartera, mora, colocación o cobranza, sigue la sección
   de agregados.
   Responde con lo que cubra esa herramienta sin pedir acceso a
   `analisis_vigente`. Si otra guía sugiere ese análisis, comprueba primero
   qué herramientas están autorizadas en esta sesión.
3. Para el panorama general con `analisis_vigente` disponible y métricas
   autorizadas, sigue la sección de análisis general.
4. Si ninguna herramienta autorizada cubre un indicador, explica qué falta.
   Una ausencia de datos nunca equivale a cero. Para facturación KLK y cruces
   consulta `analisis-libre`. Para contabilidad de SAP consulta `finanzas-sap`.
   Cuando uses `consultar_sql`, revisa las tablas autorizadas con
   `describir_datos` y filtra por fecha.

### Agregados de Contraloría

Usa `contraloria_finanzas` con un `conjunto` por llamada. Para un panorama
diario, consulta los tres primeros conjuntos por separado. Para una pregunta
concreta, pide solo los necesarios.

| Conjunto | Qué devuelve |
| --- | --- |
| `mambu_cartera_diaria` | Cartera y mora por fecha. Usa `cartera_prestamos`, `cartera_saldo`, `mora_prestamos` y `mora_saldo`. |
| `mambu_colocacion_diaria` | `desembolsos` y `monto` por fecha y `nivel_cliente`. |
| `mambu_cobranza_diaria` | `pagos` y `monto` por fecha y `nivel_cliente`. |
| `mambu_cartera_mora_resumen` | Solo para desglose de mora al corte, sin fechas. Cita `corte_origen`. |

- Para las tres series diarias usa `desde` y `hasta` en AAAA-MM-DD, iguales
  para un solo día. El máximo es de 400 días por consulta. Si falta la fecha
  pedida, indícalo. El resumen por tramo solo describe su propio corte.
- Si `truncado` es verdadero, sigue con `cursor` y los mismos filtros.
  Si el corte cambia o falta una página, evita dar un total incompleto.
- Para un día, suma los movimientos y sus montos por nivel dentro de cada
  conjunto. Mantén separadas las monedas y distingue pagos de desembolsos.
  No sumes saldos entre días ni cuentes préstamos como clientes únicos.
  Para deudas pendientes distingue préstamos con saldo de préstamos en mora.
  Si piden cuotas vencidas o personas únicas, indica el límite del agregado.
- Usa el `corte_datos` devuelto por cada consulta. Son agregados de carga
  diaria, sin detalle individual y sin exportación. Si solo piden el corte,
  devuelve el de la fuente solicitada.

Ejemplo ficticio de una consulta de colocación para un solo día con
`contraloria_finanzas`, si está disponible.

```json
{"conjunto":"mambu_colocacion_diaria","desde":"2025-03-04","hasta":"2025-03-04"}
```

Si se pide el cambio del saldo entre dos fechas, resta el saldo inicial al
final. Para una tasa de mora conjunta usa saldo en mora dividido entre saldo
de cartera del mismo corte y perímetro. Si el denominador es cero o falta,
informa que la tasa no se puede calcular. Evita promediar porcentajes.

### Análisis general

Usa solo las funciones disponibles para el rol.

1. Pide `analisis_vigente` con `analisis` igual a `cartera_diaria`. Incluye
   resumen, mora por tramo, cobranza, colocación, recaudo, call center,
   cupos y serie de mora. Evita repetir consultas ya cubiertas.
2. Para cambios desde ayer o desde una respuesta anterior, usa
   `cambios_desde`. Para las filas de una sección, usa `detalle_analisis`.
3. Si hace falta un desglose adicional, elige la función correspondiente
   entre las autorizadas por el catálogo. Según la consulta pueden ser
   `resumen`, `cartera`, `mora`, `cobranza`, `recaudo`, `colocacion`,
   `comisiones`, `ingresos`, `serie`, `embudo`, `clientes`, `resumen_app`,
   `usuarios_app`, `registros_app`, `cupos_app`, `compras_app`,
   `productos_comprados_app` o `gestion_callcenter`.
4. Para comparar períodos, consulta cada período por separado.

## Qué no se cruza

No sumes ni compares como si fueran lo mismo:

- Gestiones o promesas del call center con dinero cobrado (lo cobrado es `cobranza`).
- Cupo de la app con cartera de Mambu.
- Pedidos de la app con desembolsos del crédito.
- SAP Productiva con SAP Importadora.

Si el cruce que piden no existe en el catálogo, dilo en vez de aproximarlo.

## Cómo entregas la respuesta

- Titular con la cifra, su fuente y su corte («según la copia de las HH:MM UTC»).
  Usa `corte_datos` tal cual viene.
- Tres variaciones relevantes como mucho.
- Los límites que declaró el servidor (`nota`, `aviso`).
- La mora es saldo de capital pendiente de los créditos atrasados, no cuota vencida.
- Sin tablas de más de diez filas; si hay más, resume y ofrece el detalle.
- Si `filas_recortadas` viene en la respuesta, di que no vino entera y pide un agregado.
- Si el servidor dice «sigue» y entrega `consulta_id`, usa
  `recoger_resultado` con ese identificador tras 30 a 60 segundos si está
  disponible. Si dice «sigue» sin identificador y pide volver a consultar,
  como puede ocurrir en Contraloría y Tesorería, espera de 30 a 60 segundos
  y repite la llamada con los mismos argumentos. Si terminó por tiempo,
  reduce el intervalo o el detalle. Una consulta pendiente no indica falta de actividad.
- Si la misma foto se pide a diario, remite a `de-chat-a-reporte`: eso es un
  reporte del Backoffice o un envío programado, no un chat.
