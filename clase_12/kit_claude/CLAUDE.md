# Reglas de seguridad del proyecto

> Copiá este archivo en la raíz de tu proyecto. Claude Code lo lee al iniciar
> cada sesión y lo usa como reglas permanentes. Ajustá las secciones marcadas
> con `<completar>`.

## Contexto

- Aplicación: `<completar: qué hace y quién la usa>`
- Datos que maneja: `<completar: ¿hay datos personales, de clientes, de cámaras, de jugadores?>`
- Ambiente actual de esta carpeta: **DESARROLLO**. No es el servidor en uso.

## Reglas para Claude

1. **Secretos.** Nunca escribas claves, tokens ni contraseñas dentro del código.
   Usá variables de entorno (`os.environ`) y un archivo `.env` que esté en
   `.gitignore`. Si encontrás un secreto en el código, avisame sin mostrar su valor
   y proponé usar la skill `/configurar-secretos`.
2. **Base de datos.** Usá siempre consultas parametrizadas (`?` o `%s`).
   Nunca armes SQL pegando texto con `+`, `f""` o `.format()`.
3. **Contraseñas de usuarios.** Guardalas con hash (`werkzeug.security` o `bcrypt`),
   nunca en texto plano.
4. **Permisos.** Cada ruta que muestra o modifica datos debe comprobar:
   ¿hay sesión? ¿el rol alcanza? ¿el registro pertenece a este usuario?
5. **Entradas.** Todo dato que llega del usuario (formularios, URL, archivos)
   se valida. No uses `|safe`, `unsafe_allow_html=True` ni `innerHTML` con
   datos del usuario. No construyas rutas de archivo con datos del usuario.
6. **Configuración.** `debug=False` fuera de desarrollo. No escuchar en
   `0.0.0.0` salvo que la persona responsable lo autorice.
7. **Datos de prueba.** En desarrollo se usan datos ficticios. Nunca copies
   datos reales a esta carpeta ni a un prompt.
8. **Dependencias.** Fijá versiones en `requirements.txt`. Antes de agregar
   un paquete nuevo, explicame para qué sirve y si es conocido y mantenido.
9. **Cambios.** Antes de modificar archivos, proponé un plan. Explicá el
   impacto de cada cambio en lenguaje simple.
10. **Límites.** No ejecutes comandos contra servidores, redes, cámaras ni
    equipos reales. No publiques, despliegues ni hagas `git push` sin que yo
    lo pida explícitamente.

## Antes de dar por terminado un cambio

- Ejecutar la auditoría (`/auditoria-seguridad` o `/security-review`).
- Explicar qué se cambió, qué se probó y qué quedó pendiente.
- Separar: hechos verificados · hipótesis · verificaciones pendientes.
