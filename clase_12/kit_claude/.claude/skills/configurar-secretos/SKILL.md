---
name: configurar-secretos
description: Saca claves, tokens, contraseñas y configuraciones sensibles del código y las pasa a variables de entorno con un archivo .env, un .env.example y el .gitignore correspondiente. Usar cuando se encuentran secretos en el código, cuando se arma un proyecto nuevo o cuando se pide "configurar el .env".
---

# Configurar secretos con `.env`

Explicá cada paso a una persona que no es programadora.

## Límites

- **Nunca leas ni muestres el contenido de un `.env` existente.**
- No copies el valor de un secreto a otro archivo, al chat ni a un commit.
  Donde haga falta un valor, escribí un marcador como `<poner-aqui-la-clave>`.
- No hagas `git commit` ni `git push`.

## Procedimiento

1. **Proponé un plan primero** (no cambies nada sin aprobación):
   - lista de secretos encontrados como `archivo:línea → NOMBRE_VARIABLE propuesto`;
   - lista de configuraciones que conviene sacar del código aunque no sean
     secretas (por ejemplo `DEBUG`, `HOST`, `PORT`, `DATABASE_URL`).
2. **Al aprobarse:**
   1. Reemplazá cada valor en el código por la lectura de la variable de entorno.
      - Python: `os.environ["NOMBRE"]` para obligatorios (falla si falta, y está bien que falle).
        Usá `python-dotenv` (`load_dotenv()`) para cargar el archivo en desarrollo.
      - Streamlit: `st.secrets["NOMBRE"]` con `.streamlit/secrets.toml`.
      - Node: `process.env.NOMBRE` con `dotenv`.
      - n8n: los secretos van en **Credentials** de n8n, no en los parámetros de los nodos.
   2. **Nunca** dejes el secreto como valor por defecto (`os.environ.get("X", "clave-real")`).
   3. Creá `.env.example` con los mismos nombres y valores de ejemplo, con un
      comentario por línea que explique para qué sirve y dónde se obtiene.
   4. Asegurá que `.gitignore` incluya `.env`, `.env.*` (excepto `.env.example`),
      `.streamlit/secrets.toml`, `*.db`, `*.sqlite`, `*.pem`, `*.key`.
   5. Agregá `python-dotenv` a `requirements.txt` con versión fijada si corresponde.
3. **Verificá:**
   - `git ls-files` no debe listar `.env` ni `secrets.toml`.
   - Buscá en el historial: `git log -p --all -S "<primeros 4 caracteres del secreto>"`
     solo si la persona lo pide, y reportá **sí/no**, nunca el contenido.
4. **Explicá qué falta hacer a mano:**
   - La persona completa `.env` con los valores reales.
   - Si un secreto **ya estuvo en Git o se compartió**, sacarlo del código no
     alcanza: hay que **rotarlo** (generar uno nuevo e invalidar el viejo),
     con autorización del responsable del servicio.
