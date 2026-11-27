# Ficha de auditoría — mi aplicación

**Equipo:** ____________________ **Aplicación:** ____________________ **Dueño/a de la app:** ____________ **Fecha:** ________

> Completá con lo que **sabés** o **podés ver**. Si no sabés algo, escribí "no sé" y a quién preguntarle: "no sé" también es un hallazgo.
>
> No copies en esta ficha ni muestres en el TV contraseñas, IP públicas, usuarios reales ni datos de clientes.

---

## Parte 0 · Preparación (antes de auditar)

| ✓ | Paso |
|---|---|
| ☐ | Trabajo sobre una **copia** de la carpeta, no sobre la que está sirviendo la app |
| ☐ | La copia es un repositorio Git con un commit inicial (`git init` · `git add .` · `git commit -m "estado inicial"`) |
| ☐ | Copié el kit: `CLAUDE.md`, carpeta `.claude/`, `.env.example` (y `plantilla.gitignore` renombrada como `.gitignore` si no había uno) |
| ☐ | En Claude Code, al escribir `/` aparecen `auditoria-seguridad` y `configurar-secretos` |

> Si la copia **no** tenía `.gitignore`, revisá **antes** del commit inicial que no se incluya ningún `.env` ni base de datos: `git status`.

## Parte 1 · Dónde y cómo vive la aplicación

| # | Pregunta | Respuesta | Riesgo (A/M/B) |
|---|---|---|---|
| 1.1 | ¿En qué equipo corre? (PC personal, PC compartida, servidor, VM) | | |
| 1.2 | ¿Ese equipo se usa para otras cosas? (mail, navegación, otras apps) | | |
| 1.3 | ¿Qué pasa con la app si ese equipo se apaga o se actualiza? | | |
| 1.4 | ¿Quién se conecta y cuántas personas? ¿Internas, proveedores, externos? | | |
| 1.5 | Por VPN, ¿se ve **solo la app** o **toda la red**? | | |
| 1.6 | ¿Cuentas de VPN personales o compartidas? ¿Con MFA? | | |
| 1.7 | ¿Hay procedimiento de baja de cuentas? | | |
| 1.8 | ¿HTTPS o HTTP? | | |
| 1.9 | ¿Backup de los datos? ¿Dónde? ¿Se probó restaurarlo? | | |
| 1.10 | ¿Queda registro (log) de quién entró y qué hizo? | | |
| 1.11 | ¿Infraestructura/seguridad sabe que esta app existe y está publicada? | | |

## Parte 2 · ¿Cómo está armada? (comparar con la sección 5 del manual)

| Elemento | ¿Existe? | Observación |
|---|---|---|
| `README.md` que explica qué hace y cómo se arranca | | |
| `requirements.txt` (o `package.json`) con versiones | | |
| `.env` para secretos, **fuera de Git** | | |
| `.env.example` con los nombres de las variables | | |
| `.gitignore` que excluye `.env`, bases de datos y backups | | |
| Datos reales **fuera** de la carpeta del código | | |
| Separación desarrollo / producción (¿distintos equipos o carpetas?) | | |

## Parte 3 · Auditoría automática

`python auditar_proyecto.py <ruta-a-la-copia>`

ALTA ____ · MEDIA ____ · BAJA ____ · Falsos positivos detectados: ____

## Parte 4 · Controles que la app dice tener (verificados por `/auditoria-seguridad`)

| Control | Confirmado / Parcial / No encontrado | Evidencia (archivo:línea) |
|---|---|---|
| Login en todas las páginas | | |
| Contraseñas con hash | | |
| Control de rol (admin / usuario) | | |
| Cada usuario ve solo lo suyo | | |
| Consultas SQL parametrizadas | | |
| Secretos fuera del código | | |
| Debug desactivado fuera de desarrollo | | |
| Validación de archivos subidos | | |

## Parte 5 · Hallazgos y correcciones

**H** = hecho (se ve en el código) · **S** = sospecha (hay que verificar)

| # | Hallazgo | H/S | Sev. | Corregido en la copia | ¿Funciona igual? | `/security-review` OK | Requiere autorización / escalar a |
|---|---|---|---|---|---|---|---|
| 1 | | | | ☐ | ☐ | ☐ | |
| 2 | | | | ☐ | ☐ | ☐ | |
| 3 | | | | ☐ | ☐ | ☐ | |
| 4 | | | | ☐ | ☐ | ☐ | |
| 5 | | | | ☐ | ☐ | ☐ | |
| 6 | | | | ☐ | ☐ | ☐ | |

## Parte 6 · Plan de 30 días

| Plazo | Acción | Responsable | Autorización necesaria |
|---|---|---|---|
| Esta semana | | | |
| 15 días | | | |
| 30 días | | | |

## Parte 7 · Mensaje de escalamiento (borrador)

> Para: responsable de infraestructura / seguridad
> Asunto: Revisión de seguridad — aplicación ____________
>
> **Qué es:** (una línea)
> **Cómo está publicada hoy:** (equipo, acceso, cantidad de usuarios)
> **Hallazgos principales:** (3 como máximo, sin claves ni datos sensibles)
> **Qué ya corregí en desarrollo:**
> **Qué necesito que se decida o autorice:**
> **Riesgo de no hacer nada:**
