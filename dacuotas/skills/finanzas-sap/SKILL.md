---
name: finanzas-sap
description: Contabilidad de SAP de Damasco, libro mayor, balance de comprobación, resultado del mes por rubro, cuentas por cobrar y por pagar, trazar una factura o un pago. Úsala ante «mayor», «balance», «cuánto vendimos o gastamos en el mes contable», «CxC», «CxP», «traza este documento». Una sociedad por consulta.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.0.3'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Finanzas SAP

Cifras contables de apoyo sacadas del espejo de SAP. La cifra oficial la emite
Contabilidad.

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

## Antes de llamar

- Consulta `listar_metricas` y comprueba las herramientas disponibles para tu rol. Para conciliación KLK y SAP, si el rol ofrece las vistas de `contraloria_cruce`, usa `describir_datos` y `consultar_sql` sobre ellas según la guía `analisis-libre`.
- Tesorería y bancos: empieza por `tesoreria_cobertura` y usa
  `tesoreria_saldos` para el saldo de un mes según la carpeta de Tesorería.
  `bancos_posicion` y `bancos_flujo` dan el libro de SAP, no el saldo del
  banco. Si `tesoreria_saldos` devuelve `SIN_LIBRO_SALDOS`, ese mes no tiene
  libro de saldos: dilo y no respondas 0. El mapa de todas las fuentes está
  en `references/fuentes.md` de la skill `analisis-libre`.
- Sociedad obligatoria y única: Productiva o Importadora. No se suman entre
  sí. Si el usuario no la dijo, pregúntala.
- Período en fechas contables (AAAA-MM o AAAA-MM-DD). Si puede no estar
  cargado, `cobertura_datos` primero.

## Qué herramienta

| Pregunta                                                         | Herramienta                                                                                       |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Resultado del mes, cuánto vendimos o gastamos en el mes contable | `resultado_por_rubro` (`sociedad`, `anio_mes`)                                                    |
| Saldos por cuenta en un período                                  | `balance_comprobacion`                                                                            |
| Líneas de una cuenta                                             | `mayor` (paginado; para analizar una cuenta, no para exportar el mayor)                           |
| Cuentas por cobrar o por pagar a una fecha                       | `cxc`, `cxp`                                                                                      |
| Trazar facturas, notas de crédito, compras, cobros o pagos       | `trazar_documento` con varios `docentries` del mismo tipo juntos, nunca una llamada por documento |
| Qué historia contable hay cargada                                | `cobertura_datos`                                                                                 |

Para contabilidad mensual por cuenta, plan de cuentas, períodos o salidas
de mercancías, revisa también los conjuntos disponibles en
`contraloria_finanzas`. Comprueba qué valores de `sociedad` admite cada
herramienta. Para un agregado mensual aclara si el período está cerrado
y señala un mes parcial. Usa `analisis-libre` cuando haga falta un cálculo
distinto sobre fuentes permitidas. Respeta las denegaciones.

## Trazabilidad de un documento

Antes de cruzar, distingue la clave interna del documento de su número
visible. Conserva sociedad, tipo y clave interna en cada paso. Para un lote
del mismo tipo y sociedad usa `trazar_documento` con `docentries` en grupos
de hasta 25. Si se recortan las líneas, reduce el grupo y comprueba la cobertura. Para una sola clave usa `docentry`. Evita enviar ambos campos.

Ejemplo ficticio de dos facturas de una misma sociedad.

```json
{"sociedad":"sap","objtype":13,"docentries":[101,202]}
```

- Si una factura tiene varias líneas, sumar su cabecera después de unirlas
  multiplica el total. Agrega líneas y aplicaciones por documento antes
  de cruzarlas y verifica el total original una sola vez.
- Separa emisión, asiento, cobro o anticipo y aplicación. Informa la parte
  aplicada y el saldo pendiente cuando la fuente los acredite. Un asiento
  de venta por sí solo no confirma la cancelación de la deuda.
- Si piden existencias, distingue el saldo a una fecha de las entradas y
  salidas del período. No sumes fotografías sucesivas del inventario.

## Reglas contables

- Moneda nativa: moneda local y moneda de sistema vienen en la respuesta. No
  apliques tasas; si el usuario pide una conversión con tasa propia, el
  resultado es un `escenario` y lo dices.
- Fecha contable, no fecha de creación del documento.
- Las líneas con importe en una sola moneda hacen que el total en moneda local
  no se compare con el de sistema: si el servidor lo avisa, trasládalo.
- `sello`: `calculada` es cifra de apoyo; `certificada` sólo si el servidor lo
  dice. Nunca presentes una cifra como oficial.
- Estado de pago de facturas (importe pagado, abierta o cerrada) y saldos de
  cuentas por cobrar o pagar reflejan SAP a la hora del corte de la copia, no
  en tiempo real: los cobros, conciliaciones y anulaciones registrados después
  entran en la copia siguiente, normalmente al día siguiente. Para cierre,
  conciliación o cobranza del mismo día, dilo junto a la cifra y pide
  verificar en SAP.

## Cómo entregas la respuesta

Cifra, sociedad, moneda, período, corte de SAP y sello. Si el balance no
cuadra, el servidor lo avisa: dilo antes de la cifra. Si la cifra va a
Dirección o fuera de la empresa: «validar con Contabilidad y pasar por el
Backoffice».
