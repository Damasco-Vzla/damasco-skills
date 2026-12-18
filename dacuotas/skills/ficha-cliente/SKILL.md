---
name: ficha-cliente
description: Ficha de un cliente de Da+Cuotas a partir de su cédula o nombre, identidad y nivel en la app, cupo, KYC, scoring, línea y crédito en Mambu, compras y gestiones de cobranza. Úsala cuando pregunten por una persona concreta. Sólo roles con datos de personas; una persona por consulta.
license: Propietaria. Ver LICENSE.md del repositorio.
metadata:
  version: '1.0.2'
  repositorio: 'https://github.com/Damasco-Vzla/damasco-skills'
---

# Ficha de cliente

Una persona por consulta. Estas consultas quedan registradas con quién las pidió.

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

## Pasos

1. Revisa `listar_metricas` y las herramientas autorizadas para esta sesión.
   Para una pregunta puntual, pide solo los datos necesarios. Si preguntan
   por el cupo aprobado, usa el dato de `cliente_app`. Para la deuda de
   un préstamo, verifica su vínculo con la persona antes de pedir el detalle.
   Si falta la función necesaria, indica el límite. No intentes eludirlo con SQL.
2. Normaliza la cédula: sólo dígitos, sin «V-», puntos ni espacios.
3. Para una ficha completa, sigue este orden según los permisos de la sesión.
   - Usa `cliente_app` con `cedula` para el registro, el nivel, el cupo
     aprobado, la verificación y el scoring. Informa solo los campos
     devueltos. El cupo aprobado no permite deducir cuánto se ha usado.
   - `buscar_cliente` con `cedula`: el cliente en Mambu y sus créditos.
   - `detalle_cliente` si hace falta el detalle de créditos, cuotas y mora.
   - Si hay varias coincidencias, confirma cuál corresponde antes de
     unir datos. `cedulas_duplicadas` devuelve un listado general. Evita
     usarlo para resolver la identidad de una persona.
4. Si sólo dan un nombre, `buscar_cliente` con `texto` y un `limite` pequeño;
   si hay varias coincidencias, pide la cédula antes de seguir.
5. Cédula con y sin prefijo: en las copias de Mambu y de la app va sin prefijo;
   en SAP y en el punto de venta de tienda va con `V-` o `E-`. Si tienes que
   cruzar con SQL, normaliza los dos lados (por ejemplo
   `regexp_replace(campo, '[^0-9]', '')`) o usa la columna normalizada que
   indique `describir_datos`. Comprueba primero el tipo de documento y
   conserva el original. Si coinciden los dígitos de documentos de tipos
   distintos, no combines los expedientes. Explica las fuentes sin coincidencia
   y las que queden pendientes sin inferir que la persona no existe.

## Regla de datos personales

- No repitas datos personales más allá de lo preguntado.
- No listes personas por criterios generales (edad, zona, nivel): eso es un
  agregado y va por `como-vamos` o `analisis-libre`, sin datos personales.
- No copies la ficha a resúmenes posteriores de la conversación.
- Bases nominativas o exportaciones: Backoffice o administrador autorizado.

## Cómo entregas la respuesta

Para una pregunta puntual responde solo lo solicitado. Para la ficha
completa usa tres bloques, cada uno con su fuente y su corte.

1. Identidad (en la app).
2. Crédito (en Mambu): línea, créditos, mora. La mora es saldo de capital
   pendiente, no la cuota vencida ni el monto original.
3. Datos de la app que consten en la respuesta, con fecha de referencia.

Si la persona existe en una fuente y no en la otra, dilo tal cual. Si un dato
no viene, «no consta»; no lo inventes. El diccionario de campos lo da
`describir_datos`, no esta skill.
