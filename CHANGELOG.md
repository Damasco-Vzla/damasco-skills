# Cambios

Formato: versión del paquete, fecha, versión de la política de gobernanza del
MCP que cumple, qué cambió y qué se probó.

## 1.1.8 (2026-12-20)

- `analisis-libre` 1.1.5: en las reglas de SQL, una sola sentencia sin `;`
  final, listas largas en varias llamadas y nada de `information_schema` ni
  `SHOW` (la estructura sale de `describir_datos`). Son los rechazos más
  repetidos que se corrigen en el texto del modelo: 124 por punto y coma,
  68 por longitud y 34 por `information_schema` del 6 al 19 de diciembre.
  Ítem 353, rec. 5.
- Se mantienen la conexión, las herramientas y los permisos.

## 1.1.7 (2026-12-19)

- `analisis-libre` 1.1.4: `espejo_pbi.ecommerce_*` deja de ser la copia
  congelada de DMDB. Desde el 19-dic-2026 son vistas sobre
  `espejo_mambu.sql_*` (RDS de la app, copia horaria) con las mismas
  columnas. Existencias se refresca una vez al día. Ítem 343.
- Se mantienen la conexión, las herramientas y los permisos. Los ejemplos
  son ficticios.

## 1.1.6 (2026-12-19)

- `analisis-libre` 1.1.3 añade `references/fuentes.md`: un mapa de las
  fuentes del DWH con su base, la herramienta que la resuelve y cómo
  preguntarla. Cubre Tesorería, bancos por libro SAP, el cruce KLK con SAP,
  SAP PRODUCTIVA, SBO_IMP, costeo, KLK, Cashea, Mambu, MambuDB, ecommerce y
  Mixia.
- `finanzas-sap` 1.0.3 explica cuándo usar Tesorería y cuándo el libro de
  bancos de SAP, y qué hacer si un mes no tiene libro de saldos.
- Avisa de que la copia de ecommerce del lago está congelada desde el
  8-dic-2026 y remite a las tablas al día del espejo de Mambu.
- Se mantienen la conexión, las herramientas y los permisos. Los ejemplos
  son ficticios.

## 1.1.5 (2026-12-18)

- `analisis-libre` explica cómo encontrar la vista autorizada, comprobar
  fechas y tipos, recuperar una consulta pendiente y comparar dos listados
  en ambos sentidos.
- `como-vamos` distingue el saldo de un día de los movimientos del período.
  Incluye un ejemplo de colocación y un control del denominador de mora.
- `finanzas-sap` agrupa documentos del mismo tipo y separa el asiento de la
  aplicación del pago. `de-chat-a-reporte` comprueba partidas, claves y totales.
- `ficha-cliente` acota las búsquedas a la persona y la información solicitadas.
- Se mantienen la conexión, las herramientas y los permisos. Los ejemplos
  son ficticios.

## 1.1.4 (2026-12-18)

- `como-vamos` 1.0.3 dirige las consultas de Contraloría a los agregados
  autorizados de cartera, mora, colocación y cobranza. Distingue la fecha
  diaria del corte del resumen de mora.
- La guía de diagnóstico incluye una prueba desde la vista Codex en
  ChatGPT para Windows cuando el chat vuelve a pedir autenticación.
- Se mantienen la conexión, los permisos y las herramientas del MCP.

## 1.1.3 (2026-12-18)

- Las cinco guías buscan las herramientas disponibles antes de informar de su
  ausencia. Distinguen el aviso de acceso de la aplicación de un mensaje
  generado por el asistente.
- `como-vamos` reconoce un catálogo que solo devuelve limitaciones. Se aclara
  cómo consultar las vistas de conciliación disponibles con el rol actual.
- Se mantienen la dirección del MCP, las herramientas y los permisos.
- Se validaron manifiestos, metadatos de las cinco guías y sus dependencias.
- `instalar.sh` autentica `dwh-dacuotas` en Codex cuando `codex mcp list`
  dice «Not logged in» (complemento recién instalado o actualizado a la
  1.1.2, que cambió la URL y Codex guarda la sesión por URL) y avisa si el
  servidor apunta a otra URL. Antes solo lo añadía y dejaba el login a mano.
- `instalacion/diagnostico.md`: fila para «Inicio fallido» en Codex.
- Probado: `codex mcp list` con el complemento 1.1.2 recién instalado
  (codex-cli 0.178.0) da «Not logged in»; ramas del instalador con un
  `codex` simulado (autenticado, otra URL, sin servidor).

## 1.1.2 (2026-12-16)

Gobernanza del MCP v0.4. Sin cambios de herramientas.

- `como-vamos` (1.0.1) distingue el conector sin conectar de la herramienta
  que falta en el rol. Si `listar_metricas` no está en la sesión, pide
  autenticar o reconectar `dwh-dacuotas` en
  `https://mcp.aplicacionesdamasco.com/mcp` y abrir un chat nuevo, en vez de
  mandar a pedirla a TI.
- `como-vamos` lleva a `describir_datos` y `consultar_sql` (o a `finanzas-sap`
  y `analisis-libre`) las preguntas de facturación KLK o SAP de los roles sin
  métricas de Da+Cuotas, como Contraloría, en lugar de llamar a
  `analisis_vigente`.
- Se comprobó con `comprobar.sh`.

## 1.1.1 (2026-12-16)

Gobernanza del MCP v0.4. Sin cambios de herramientas.

- `finanzas-sap` avisa de que el estado de pago de facturas y los saldos de
  cuentas por cobrar o pagar reflejan SAP a la hora del corte de la copia, y
  pide verificar en SAP para cierre, conciliación o cobranza del mismo día.
- Se comprobó con `comprobar.sh`.

## 1.1.0 (2026-12-15)

Gobernanza del MCP v0.4. Las funciones disponibles dependen del rol y del
catálogo publicado por el servidor.

- `analisis-libre` explica cómo contrastar facturas KLK con órdenes de Cashea,
  interpretar pagos del comprador por moneda, revisar la vista `calidad` y
  los casos ambiguos, y leer `cubierto_hasta_pagos` sin convertirlo en cero.
- `de-chat-a-reporte` describe la descarga puntual en CSV o Excel, sus
  controles y la diferencia entre una página de detalle y el reporte completo.
- Se comprobaron los parámetros de consulta de facturas y órdenes, los
  manifiestos y la inclusión de la referencia en la guía que lee el MCP. Los
  ejemplos JSON de las guías se validan contra el servidor de la rama del
  ítem 155.

## 1.0.2 (2026-12-02)

Servidor MCP v1.0.36.

- Regla 6 de las cinco skills: si las instrucciones del MCP dicen «BUEN USO
  (admin)», el usuario es admin y puede pedir listados, exportaciones y bases
  completas.
- `de-chat-a-reporte`: con un admin no frena ni manda al Backoffice; ejecuta
  por bloques con el MCP y sólo ofrece el ticket si quiere repetirlo. El riesgo
  lo avisa el servidor por correo a los otros admins.

## 1.0.1 (2026-11-09)

Gobernanza del MCP: v0.4. Servidor MCP v1.0.19.

- Regla 4 de las cinco skills: si una herramienta no está en la lista del rol
  (o el MCP responde «herramienta desconocida»), no reintentar, trabajar con
  las que haya y decir al usuario cuál le falta para pedirla a TI.
- El servidor permite `listar_metricas` a todo rol y, al conectar, avisa del
  repositorio de skills con la forma de cargarlas según el cliente.

## 1.0.0 (2026-11-07)

Gobernanza del MCP: v0.4.

Primera versión del repositorio único de skills.

- Plugin `dacuotas` con el mismo directorio para Claude Code, Cursor y
  ChatGPT/Codex, y el servidor MCP `dwh-dacuotas`.
- Skills: `como-vamos`, `ficha-cliente`, `analisis-libre` (absorbe las recetas
  de CredoLab como referencia), `finanzas-sap` y `de-chat-a-reporte` (nuevas).
- Las cinco llevan el bloque común de reglas fijas de buen uso.
- Sin cifras, fechas de vigencia, nombres de tablas ni datos de conexión
  dentro del contenido de negocio.
- `instalar.sh` de un comando, `empaquetar.sh` para los zips de claude.ai,
  `comprobar.sh` para validar manifiestos, frontmatter y contenido sensible.
- Guías por cliente en `instalacion/`.

Probado:

- `claude plugin validate` del marketplace y del plugin, sin errores.
- `instalar.sh` por `curl | bash` desde el repositorio publicado, en un perfil
  temporal: marketplace y plugin en Claude Code (5 skills y el servidor),
  skills en `~/.agents/skills/`, servidor fusionado en `~/.cursor/mcp.json`
  sin borrar otros, y servidor en Codex.
- `claude plugin marketplace add Damasco-Vzla/damasco-skills` sin llave SSH:
  reintenta por HTTPS y funciona.
- `codex plugin marketplace add Damasco-Vzla/damasco-skills` y
  `codex plugin add dacuotas@damasco`.
- `empaquetar.sh`: cinco zips con la carpeta de la skill en la raíz.

Sin probar en esta versión: subida de los zips a claude.ai, importación en
Cursor desde GitHub, ChatGPT web y Grok Bot.
