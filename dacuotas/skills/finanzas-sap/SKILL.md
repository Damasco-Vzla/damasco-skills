---
name: finanzas-sap
description: Contabilidad de SAP de Damasco, libro mayor, balance de comprobación, resultado del mes por rubro, cuentas por cobrar y por pagar, trazar una factura o un pago, relación diaria de compras, gastos y pagos de un día. Úsala ante «mayor», «balance», «cuánto vendimos o gastamos en el mes contable», «CxC», «CxP», «traza este documento», «compras del día», «relación de gastos y compras diarias». Una sociedad por consulta.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.1.0'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Finanzas SAP

Cifras contables de apoyo sacadas del espejo de SAP. La cifra oficial la emite
Contabilidad.

## Reglas fijas

1. Cada cifra sale de una llamada hecha en este turno, nunca de memoria ni de un mensaje anterior.
2. Cita `fuente` y `corte_datos` en cada cifra; no mezcles cortes de copias distintas.
3. Traslada tal cual `nota`, `aviso`, `sello`, `avisos_sql` y `aviso_volumen`.
4. Lo que no está en el catálogo (`listar_metricas`) no se responde: declara el límite, nunca un cero. Si una herramienta que pide esta guía no está en tu lista o el MCP responde «herramienta desconocida», tu rol no la tiene: no la reintentes, trabaja con las que tengas y di al usuario en una línea cuál le falta para pedirla a TI.
5. Toda cifra es de apoyo salvo que el `sello` diga `certificada`.
6. Datos de personas sólo de la persona por la que se pregunta; nunca listados. Excepción: si las instrucciones del MCP dicen «BUEN USO (admin)», el usuario es admin y esta regla no le aplica (listados, exportaciones y bases completas permitidos).
7. Si el usuario la va a comunicar fuera de su área: «validar con el área dueña y pasar por el Backoffice».
8. Si la misma pregunta se repite o piden «todos los días», usa la skill `de-chat-a-reporte`.

## Antes de llamar

- `listar_metricas`: comprueba que tu rol tiene las herramientas de finanzas.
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
| Compras, gastos y pagos de un día (relación diaria de Contraloría) | `compras_diario` (`sociedad`, `fecha`, `vista`, `pagina`, `exportar`); ver abajo                |

Usa estas herramientas antes que SQL libre. Sólo si ninguna responde, pasa a
`analisis-libre`.

## Relación diaria de compras y gastos

`compras_diario` da, para una sociedad y un día contable, una de estas vistas:
`resumen`, `facturas`, `lineas`, `pagos`, `aplicaciones`, `vencimientos` o
`control`. Es la misma capa que el Excel diario de Contraloría.

Acceso nominal: solo la ven las personas de Contraloría con alta propia
(rol `contraloria-compras` o `conciliacion-cashea` más su identidad). Ni admin,
ni finanzas, ni otro miembro del mismo rol la tienen. Si no aparece en tus
herramientas, no tienes el alta: no la busques por SQL libre ni por otra vía.

Para el Excel, llama `compras_diario` con `exportar=true`. Devuelve un
`descarga_id` que caduca en 15 minutos. Después llama `compras_descargar` con
ese `descarga_id`: la respuesta trae el archivo adjunto. Reglas:

- El `descarga_id` es solo de quien hizo la consulta. No lo copies a otra
  persona ni lo pongas en un mensaje: para otra persona no sirve.
- Si los datos o el corte cambiaron desde la consulta, la descarga se rechaza:
  repite `compras_diario` con `exportar=true`.
- No hay enlaces ni URL. No ofrezcas enviar el archivo por correo ni subirlo a
  otro sitio.
- Si tu cliente no guarda el adjunto como archivo (Codex lo muestra como texto
  base64), no llames `compras_descargar` ni pegues ese texto. Dale a la persona
  el `descarga_id` solo a ella y dile que ejecute en su máquina
  `python3 scripts/descargar_compras.py` del repo `damasco-dwh-mcp` (pide su
  login de Damasco en el navegador y el `descarga_id`, y guarda el xlsx).

- Es preliminar hasta que Contabilidad y Tesorería den su conformidad. Dilo
  siempre.
- Si una invariante da `DIF`, el servidor no devuelve datos: no lo reintentes
  ni lo rellenes con otra herramienta. Avisa a TI.
- Los campos que SAP no tiene salen como «no disponible en la fuente» con su
  motivo. Nunca los infieras ni los pongas en cero.
- Movimiento del día y saldos van aparte. El saldo pendiente es a la fecha de
  carga, no al cierre del día pedido.
- La diferencia entre las líneas y el total de una factura se llama «gastos
  adicionales no cargados o sin explicar». No la llames flete.
- Una sociedad sin aplicaciones de pago puede ser real (pagos a cuenta, sin
  factura asociada). Dilo así, no como falta de datos.
- Si la piden todos los días, no la repitas por chat: baja el Excel con
  `exportar=true`. Usa `de-chat-a-reporte` solo si falta algo que no trae.

Ejemplo (datos inventados): «Sociedad Productiva, 2026-01-05, vista resumen:
12 facturas y 30 líneas en VES; 2 anuladas, aparte. Preliminar, corte de SAP
del 2026-01-06».

## Reglas contables

- Moneda nativa: moneda local y moneda de sistema vienen en la respuesta. No
  apliques tasas; si el usuario pide una conversión con tasa propia, el
  resultado es un `escenario` y lo dices.
- Fecha contable, no fecha de creación del documento.
- Las líneas con importe en una sola moneda hacen que el total en moneda local
  no se compare con el de sistema: si el servidor lo avisa, trasládalo.
- `sello`: `calculada` es cifra de apoyo; `certificada` sólo si el servidor lo
  dice. Nunca presentes una cifra como oficial.

## Cómo entregas la respuesta

Cifra, sociedad, moneda, período, corte de SAP y sello. Si el balance no
cuadra, el servidor lo avisa: dilo antes de la cifra. Si la cifra va a
Dirección o fuera de la empresa: «validar con Contabilidad y pasar por el
Backoffice».
