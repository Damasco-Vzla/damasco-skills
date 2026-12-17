# Diagnóstico

## No me deja entrar

| Síntoma                                                        | Qué pasa                                                                                         | Qué hacer                                                           |
| -------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------- |
| El cliente no abre el navegador                                | No llegó a llamar al servidor                                                                    | Revisa que la URL termine en `/mcp` y reinicia el cliente           |
| El navegador abre el inicio de sesión y al volver no pasa nada | El inicio de sesión murió en el cliente: pestaña vieja, navegador incrustado o cuenta equivocada | Cierra todas las pestañas de inicio de sesión y repite una sola vez |
| `ERR_CONNECTION_REFUSED` en `127.0.0.1`                        | Se completó el inicio de sesión en una pestaña de un intento anterior                            | Igual que arriba: un solo intento, en la pestaña nueva              |
| Inicia sesión pero luego da 401                                | La cuenta existe pero no tiene acceso al MCP                                                     | Escribe a TI                                                        |
| Error tras pulsar «Autenticar» | Puede fallar el registro. TI debe verificar si hubo un 429. | Informa la hora y el error sin códigos ni claves. |
| Respuesta escrita con un enlace para reconectar | Puede proceder de la guía del asistente. | La URL del MCP es de configuración. Usa el botón «Autenticar» solo si lo ofrece la aplicación. |
| «Inicio fallido» con herramientas visibles | El catálogo y la conexión del chat pueden tener estados distintos. | Comprueba si la aplicación pide acceso con un botón. Si ya lo completaste, prueba una vez en un chat nuevo. Si falla de nuevo, registra hora, versión y mensaje para TI. |
| Pide el código MFA y no lo tienes                              | MFA obligatorio fuera de la red                                                                  | Escribe a TI para configurarlo                                      |

Que el servidor responda 401 sin sesión es normal: es lo que dispara el inicio
de sesión del cliente.

## Entra pero no responde lo que pido

- «No está en el catálogo»: tu rol no ve esa métrica. Los permisos son por
  área; los cambia TI con autorización del área.
- 504: la consulta es demasiado grande. Acota el período o agrupa más.
- Responde con 0 filas: lee la `nota` de la respuesta antes de concluir que no
  hay datos.
- Cifra rara: mira `corte_datos`; puede ser una copia de hace horas.

## Las skills no aparecen

- Claude Code: `claude plugin list` debe mostrar `dacuotas@damasco`. Si no,
  repite la instalación.
- Cursor y Codex: `ls ~/.agents/skills/` debe mostrar las cinco carpetas.
- claude.ai: Ajustes, Capacidades, Skills. Si subiste una versión vieja,
  bórrala y sube la nueva.

## Comprobación del servidor

```bash
curl -s https://mcp.aplicacionesdamasco.com/.well-known/oauth-authorization-server
```

Debe devolver un JSON con `registration_endpoint`. Si no responde, avisa a TI.
El alias `mambu-mirror.aplicacionesdamasco.com` responde igual, con su propio host.
