# Clase 12 · Manual de seguridad para aplicaciones

## Cómo desarrollar, publicar y auditar una aplicación de forma segura

**Duración:** 2 horas · **Modalidad:** autoguiada, en equipos de 3, con puestas en común en el TV
**Nivel:** inicial. No hace falta saber programar.

---

## Para qué sirve este manual

Este manual tiene dos partes:

- **Parte 1 · Conceptos.** Qué hay que saber para que una aplicación sea segura: cómo viaja la información, por qué HTTPS, por qué una VPN no alcanza, cómo se arma un proyecto, qué es el archivo `.env` y cuáles son las vulnerabilidades más comunes.
- **Parte 2 · Auditoría.** Un procedimiento paso a paso para auditar con Claude Code **la aplicación que ya desarrollaste**, encontrar sus vulnerabilidades y corregirlas.

Leé cada sección, respondé la pregunta de control del final y seguí. Si una pregunta no la podés responder, volvé a leer antes de avanzar.

### Al terminar vas a poder

- Explicar por qué una aplicación necesita HTTPS, aunque se use dentro de una VPN.
- Explicar por qué publicar una aplicación a través de una VPN de red completa es riesgoso, y qué alternativas existen.
- Distinguir código, configuración, secretos y datos, y saber cuáles se guardan en Git.
- Usar el archivo `.env` para sacar los secretos del código.
- Auditar tu aplicación con Claude Code, verificando con evidencia lo que la IA dice que está protegido.
- Corregir los hallazgos en una copia de desarrollo y saber qué cosas requieren autorización.

### Recorrido sugerido

| Tiempo | Sección | Resultado |
|---:|---|---|
| 40 min | Parte 1 · Conceptos (secciones 1 a 7) | Podés explicar qué revisar y por qué |
| 5 min | Puesta en común en el TV | Dudas sobre los conceptos |
| 60 min | Parte 2 · Auditoría de tu aplicación | Ficha completa y al menos dos hallazgos corregidos en una copia |
| 15 min | Puesta en común en el TV y cierre | Cada equipo muestra sus hallazgos principales |

### Preparación previa

- Visual Studio Code, Git y **el Claude Code que usás para trabajar**, con sesión iniciada.
- Una **copia** del código de tu aplicación en otra carpeta. Nunca se audita ni se corrige la carpeta que está en uso.
- Si la app usa una base de datos, **no** copies la base real. Si la app la necesita para arrancar, usá una vacía o con datos ficticios.
- El material de esta clase:
  - [laboratorio/ficha_auditoria.md](laboratorio/ficha_auditoria.md): ficha para registrar la auditoría.
  - [laboratorio/auditar_proyecto.py](laboratorio/auditar_proyecto.py): auditor automático de solo lectura.
  - [kit_claude/](kit_claude/): reglas, permisos, plantillas y skills para copiar en tu proyecto.

---

# Parte 1 · Conceptos

## 1. Cómo funciona una aplicación web

Una aplicación web tiene tres partes:

```mermaid
flowchart LR
    C["CLIENTE<br/>navegador del usuario"] <-->|"pedidos y respuestas<br/>viajan por la RED"| S["SERVIDOR<br/>el equipo donde corre la app"]
    S <--> D[("DATOS<br/>base de datos, archivos")]
```

- El **cliente** es el navegador. Muestra pantallas y envía lo que el usuario escribe.
- El **servidor** es el equipo donde corre el programa. Recibe pedidos, decide qué responder y consulta los datos.
- La **red** es el camino entre los dos: cables, switches, Wi-Fi, Internet, VPN.

Cada una de esas partes se puede atacar:

| Parte | Qué puede salir mal |
|---|---|
| **Red** | Alguien en el camino lee o modifica lo que viaja |
| **Servidor** | Alguien llega a una pantalla o a datos que no le corresponden; el equipo se cae o se pierde |
| **Datos** | Se filtran, se borran o se modifican |
| **Cliente** | Se ejecuta código malicioso en el navegador de otra persona |

La seguridad de una aplicación es cuidar las cuatro partes. Ninguna medida sola alcanza: esto se llama **defensa en capas**.

```text
  Capa 1 · ¿Quién puede llegar?        identidad, MFA, acceso solo a la app
  Capa 2 · ¿Cómo viaja la información? HTTPS
  Capa 3 · ¿Qué puede hacer adentro?   login, roles, cada uno ve lo suyo
  Capa 4 · ¿El código resiste?         sin inyección, sin secretos, sin debug
  Capa 5 · ¿Qué pasa si todo falla?    backups, logs, plan de respuesta
```

> **Control:** ¿en cuál de las cuatro partes vive tu aplicación hoy? ¿El servidor y los datos están en el mismo equipo?

---

## 2. Desarrollo y producción

**Desarrollo** es el lugar donde se construye y se prueba la aplicación. **Producción** es el lugar donde la usan las personas para trabajar.

| | Desarrollo | Producción |
|---|---|---|
| ¿Dónde? | Tu PC | Un servidor o máquina virtual dedicada |
| ¿Qué datos? | Ficticios | Reales |
| ¿Se puede romper? | Sí, es para eso | No: si se cae, alguien no puede trabajar |
| ¿Debug activado? | Sí, ayuda a encontrar errores | No: muestra el código y detalles internos |
| ¿Quién accede? | Solo vos | Los usuarios autorizados |

Usar la PC de trabajo como servidor de producción mezcla los dos mundos:

| Si el servidor es tu PC… | Equivalente en hardware |
|---|---|
| Una actualización de Windows reinicia la app | Conectar el servidor del rack a la zapatilla del escritorio |
| Un cambio a medio hacer lo ven todos los usuarios | Probar un cable nuevo desconectando el que está en uso |
| Un adjunto malicioso abierto en esa PC llega a la app y a los datos | Dejar la puerta del rack abierta en el pasillo |
| Si el disco falla, se pierde todo | No tener repuesto |

```mermaid
flowchart LR
    CODE["Mismo código<br/>(Git)"] --> D["DESARROLLO<br/>tu PC · datos ficticios<br/>DEBUG activado"]
    CODE --> P["PRODUCCIÓN<br/>servidor dedicado · datos reales<br/>DEBUG apagado · HTTPS · backups"]
    style D fill:#e6eefc,stroke:#36c
    style P fill:#e3f4e3,stroke:#2a7
```

El código es el mismo en los dos lugares. Lo que cambia es la **configuración**, que se guarda en el archivo `.env` (sección 6).

> **Control:** si hoy apagás tu PC, ¿alguien deja de poder trabajar? Si la respuesta es sí, tu PC es un servidor de producción.

---

## 3. HTTPS: por qué la información tiene que viajar cifrada

### HTTP y HTTPS

**HTTP** es el idioma en que el navegador y el servidor se hablan. En HTTP, todo viaja como **texto legible**: usuario, contraseña, datos de la pantalla, la cookie que identifica tu sesión.

**HTTPS** es HTTP dentro de un canal cifrado (TLS). Es la diferencia entre mandar una postal y mandar una carta en un sobre cerrado y lacrado.

```mermaid
flowchart LR
    subgraph HTTP["HTTP"]
        A1["Navegador"] -->|"usuario=jperez<br/>clave=Soporte2024"| M1["Cualquier equipo<br/>en el camino"] -->|"usuario=jperez<br/>clave=Soporte2024"| S1["Servidor"]
    end
    subgraph HTTPS["HTTPS"]
        A2["Navegador"] -->|"a8f3kQ2vLx9p..."| M2["Cualquier equipo<br/>en el camino"] -->|"a8f3kQ2vLx9p..."| S2["Servidor"]
    end
    style M1 fill:#ffd6d6,stroke:#c00
    style M2 fill:#e3f4e3,stroke:#2a7
```

### Qué garantiza HTTPS

| Garantía | Qué significa | Sin HTTPS |
|---|---|---|
| **Confidencialidad** | Nadie en el camino puede leer lo que viaja | Cualquiera conectado a la misma red puede capturar contraseñas con un programa gratuito |
| **Integridad** | Nadie puede modificar lo que viaja sin que se note | Alguien puede cambiar una respuesta o inyectar código en la página |
| **Identidad** | El certificado prueba que el servidor es el que dice ser | Un equipo falso puede hacerse pasar por tu app y quedarse con las claves |

Como técnico ya lo viste: con un switch con puerto espejo y Wireshark se ve todo el tráfico HTTP de una red. Lo mismo puede hacer cualquier equipo comprometido de esa red: una PC infectada, una cámara con firmware viejo, un dispositivo conectado a un puerto libre.

### "Pero la app es interna" o "pero ya uso VPN"

La VPN cifra el tramo **entre la casa del usuario y el equipo de la VPN** de la empresa. Desde ahí hasta tu aplicación, el tráfico viaja por la red interna **sin cifrar** si la app usa HTTP.

```mermaid
flowchart LR
    U["Casa del usuario"] ==>|"cifrado por la VPN"| V["Equipo VPN<br/>de la empresa"]
    V -->|"HTTP: texto legible"| SW["Switches de la red interna<br/>(cámaras, impresoras, PCs)"]
    SW -->|"HTTP: texto legible"| APP["Tu aplicación"]
    style SW fill:#ffd6d6,stroke:#c00
```

Además, los usuarios internos que entran desde la oficina no pasan por la VPN: su tráfico nunca estuvo cifrado.

### Cómo se pone HTTPS

No se programa dentro de la aplicación. Se coloca delante un **proxy inverso** (por ejemplo Nginx, Caddy o IIS) que tiene el certificado, recibe las conexiones cifradas y se las pasa a la app.

```mermaid
flowchart LR
    N["Navegador"] -->|"HTTPS (puerto 443)"| RP["Proxy inverso<br/>certificado + logs"]
    RP -->|"solo dentro del servidor"| APP["Tu app<br/>127.0.0.1:5000"]
```

El certificado lo emite el área de infraestructura (certificado interno de la empresa) o un servicio como Let's Encrypt. **Es una tarea de infraestructura**, no algo que se instala por cuenta propia en producción.

> **Control:** en la barra del navegador, ¿tu aplicación muestra `https://` y un candado, o `http://`? ¿Qué viaja en texto legible si es `http://`?

---

## 4. Por qué una VPN no es una forma segura de publicar una aplicación

### Qué hace una VPN

Una VPN crea un túnel cifrado desde el equipo del usuario hasta la red de la empresa. Para el usuario, es como si hubiera conectado su notebook a un puerto de la oficina.

Ese es justamente el problema: **la VPN conecta personas a una red, no a una aplicación.**

```mermaid
flowchart LR
    U["Usuario con VPN"] ==> V["VPN"]
    V --> APP["Tu aplicación"]
    V --> CAM["Cámaras / NVR"]
    V --> IMP["Impresoras"]
    V --> SRV["Servidores internos"]
    V --> PC["Otras PCs"]
    style CAM fill:#ffd6d6,stroke:#c00
    style IMP fill:#ffd6d6,stroke:#c00
    style SRV fill:#ffd6d6,stroke:#c00
    style PC fill:#ffd6d6,stroke:#c00
```

### Los problemas, uno por uno

| Problema | Qué significa | Equivalente en hardware |
|---|---|---|
| **Acceso a toda la red** | Quien entra para usar tu app también llega a cámaras, impresoras y servidores | Dar la llave maestra del edificio para entrar a una sola sala |
| **"Estar adentro" no es "estar autorizado"** | Muchas apps internas no piden login porque "solo se llega por VPN" | Una sala sin cerradura porque "el edificio tiene portero" |
| **Una clave abre todo** | Si se filtra una cuenta de VPN, el atacante está dentro de la red | Perder la llave maestra |
| **Cuentas compartidas o sin baja** | No se sabe quién usó la cuenta; ex-empleados o proveedores siguen entrando | Llaves copiadas que nadie sabe quién tiene |
| **El equipo del usuario es desconocido** | Una notebook hogareña con virus queda conectada a la red de la empresa | Enchufar a la red un equipo que nadie revisó |
| **No hay registro por aplicación** | La VPN registra conexiones, no qué hizo cada persona dentro de tu app | Una cámara en la puerta del edificio, ninguna en las salas |

### Qué se hace en cambio

El principio es **mínimo privilegio**: cada persona llega solo a lo que necesita.

| Alternativa | Cómo funciona | Quién decide |
|---|---|---|
| **VPN limitada** | Se mantiene la VPN, pero el firewall solo deja llegar a la IP y el puerto de la app. Cuentas personales con MFA y bajas al día | Infraestructura |
| **Acceso por identidad (Zero Trust)** | Un servicio verifica quién es la persona (usuario + MFA) y le abre **solo** esa aplicación, nunca la red. Ejemplos: Cloudflare Access, Tailscale con reglas de acceso, el portal corporativo | Seguridad e infraestructura |
| **Solo red interna** | La app no se publica fuera de la empresa | Responsable del servicio |

```mermaid
flowchart LR
    U["Usuario"] -->|"usuario + MFA"| ID["Acceso por identidad"]
    ID -->|"HTTPS"| RP["Proxy inverso"] --> APP["Tu aplicación<br/>en servidor dedicado"]
    ID -.-x|"sin acceso"| RED["Resto de la red"]
    style APP fill:#e3f4e3,stroke:#2a7
```

> **Ninguna de estas alternativas se instala por cuenta propia.** Un túnel o un acceso remoto instalado sin autorización es en sí mismo un riesgo: es una puerta que nadie más conoce. Lo que sí podés hacer es auditar tu app (Parte 2) y llevar el resultado a infraestructura.

> **Control:** con tu cuenta de VPN, ¿podrías llegar a algo más que tu aplicación? ¿Tu aplicación pide login aunque el usuario ya haya entrado por VPN?

---

## 5. Cómo se arma una aplicación

Una aplicación que usan otras personas no es solo código. Tiene partes distintas que **no se tratan igual**.

| Parte | Qué es | Ejemplo | ¿Va a Git? |
|---|---|---|---|
| **Código** | Los programas | `app.py`, `index.html`, `script.js` | Sí |
| **Dependencias** | Las librerías que usa, con su versión | `requirements.txt`, `package.json` | Sí |
| **Documentación** | Qué hace y cómo se arranca | `README.md` | Sí |
| **Configuración** | Valores que cambian según el ambiente | Puerto, modo debug, dirección de la base | Solo el modelo (`.env.example`) |
| **Secretos** | Claves, tokens, contraseñas | Clave de una API, clave de la base | **Nunca** |
| **Datos** | La información que guarda la app | Base de datos, archivos subidos | **Nunca** (con backup, en otro lugar) |

La comparación con una instalación conocida: el **código** es la cámara y el NVR; la **configuración** es la planilla con IP y puerto; el **secreto** es la clave de administrador del NVR; los **datos** son las grabaciones. Nadie pega la clave del NVR con una etiqueta en la carcasa, y nadie guarda las grabaciones dentro de la caja del instalador.

### Estructura de referencia

```text
mi_app/
├── README.md               qué hace, cómo se instala, cómo se arranca
├── requirements.txt        dependencias CON versión (flask==3.1.3)
├── .gitignore              lo que Git nunca debe guardar
├── .env.example            nombres de las variables, valores de ejemplo   → a Git
├── .env                    valores reales y secretos                      → NUNCA a Git
├── CLAUDE.md               reglas para Claude en este proyecto
├── .claude/                permisos y skills de Claude
├── app.py                  arranque: lee la configuración y levanta la app
├── rutas/                  qué pasa en cada página y quién puede verla
├── plantillas/             pantallas (HTML)
└── static/                 imágenes, CSS, JS públicos (nada secreto acá)

Fuera de la carpeta del código:
datos/                      base de datos real, con backup
```

Tu app no tiene que tener exactamente estas carpetas. Lo que importa es poder responder: **¿dónde están mis secretos? ¿dónde están mis datos? ¿qué se sube a Git?**

> **Control:** en tu aplicación, ¿la base de datos está en la misma carpeta que el código? ¿Hay alguna clave escrita en un archivo `.py`, `.js` o `.html`?

---

## 6. El archivo `.env`

### Qué es

Un archivo de texto en la raíz del proyecto que guarda la **configuración y los secretos**, una variable por línea:

```dotenv
APP_ENV=desarrollo
DEBUG=True
HOST=127.0.0.1
PORT=5000
SECRET_KEY=8f3a...una-clave-larga-y-aleatoria...
DATABASE_URL=sqlite:///datos/desarrollo.db
OPENROUTER_API_KEY=sk-or-...
```

El nombre empieza con punto: en macOS y Linux es un archivo oculto.

### Cómo lo usa la aplicación

```mermaid
flowchart LR
    E[".env<br/>(solo en este equipo)"] -->|"se carga al arrancar"| V["Variables de entorno"]
    V -->|"la app las lee por nombre"| A["Código<br/>(no contiene la clave)"]
    EX[".env.example<br/>(en Git, sin valores reales)"] -.->|"modelo para crearlo"| E
```

En Python:

```python
import os
from dotenv import load_dotenv   # paquete python-dotenv

load_dotenv()                                       # lee el .env

app.secret_key = os.environ["SECRET_KEY"]           # obligatorio: si falta, la app no arranca
debug = os.environ.get("DEBUG", "False") == "True"  # opcional, apagado por defecto
```

| Herramienta | Dónde van los secretos |
|---|---|
| Flask, FastAPI, scripts Python | `.env` + `python-dotenv` |
| Streamlit | `.streamlit/secrets.toml`, se leen con `st.secrets["NOMBRE"]` |
| Node | `.env` + paquete `dotenv`, se leen con `process.env.NOMBRE` |
| n8n | En **Credentials**. Nunca escritos dentro de un nodo |
| Docker Compose | `env_file: .env` |

> **El HTML y el JavaScript que corren en el navegador no pueden guardar secretos.** Todo lo que llega al navegador se puede leer con `F12`. Si una página llama a una API con una clave escrita en el `.js`, esa clave es pública.

### Las cinco reglas

1. **`.env` nunca va a Git.** Tiene que estar en `.gitignore` antes del primer commit.
2. **`.env.example` sí va a Git**, con los mismos nombres y valores de ejemplo.
3. **Un `.env` por ambiente.** El de producción vive solo en el servidor de producción.
4. **No se comparte** por WhatsApp, mail ni chat, y no se pega en Claude ni en ninguna IA.
5. **Un secreto no tiene valor por defecto en el código.** `os.environ.get("SECRET_KEY", "casino123")` equivale a tener la clave escrita en el código.

### Si un secreto ya se filtró

Sacarlo del código no alcanza si estuvo en Git, en un ZIP compartido o en un chat: Git guarda el historial completo.

```mermaid
flowchart LR
    A["Secreto encontrado"] --> B["No copiarlo<br/>ni mostrarlo"] --> C["Avisar al responsable<br/>del servicio"] --> D["ROTAR: generar uno nuevo<br/>e invalidar el viejo"] --> E["Guardar el nuevo<br/>solo en .env"]
```

> **Control:** ¿tu proyecto tiene `.env`? ¿Está en `.gitignore`? ¿Alguna vez lo compartiste?

---

## 7. Las vulnerabilidades más comunes

Una vulnerabilidad es un error que permite hacer algo que no debería poder hacerse. Casi todas aparecen en algún punto del recorrido de un pedido:

```mermaid
flowchart LR
    N["Navegador"] -->|"pedido"| R["Ruta<br/>/pedido/15"]
    R --> C1{"1. ¿Hay sesión?"}
    C1 -->|No| X1["Ir al login"]
    C1 -->|Sí| C2{"2. ¿El rol alcanza?"}
    C2 -->|No| X2["Prohibido"]
    C2 -->|Sí| C3{"3. ¿El dato es suyo?"}
    C3 -->|No| X3["Prohibido"]
    C3 -->|Sí| L["Valida lo que<br/>escribió el usuario"]
    L --> DB[("Consulta<br/>parametrizada")]
    DB --> P["Muestra el resultado<br/>escapado"]
    P --> N
```

| Vulnerabilidad | Qué pasa | Cómo se ve en el código | Cómo se corrige |
|---|---|---|---|
| **Falta de control de acceso** | Alguien entra a una pantalla sin login, o un usuario común ve el panel de administración | Una ruta sin control de sesión o de rol | Las preguntas 1 y 2 del diagrama, **en cada ruta** |
| **Ver datos ajenos** (IDOR) | Cambiando un número en la dirección (`/pedido/15` → `/pedido/16`) se ve el registro de otra persona | La consulta busca solo por número | Buscar por número **y** por usuario conectado (pregunta 3) |
| **Inyección SQL** | Escribiendo instrucciones en un formulario se entra sin clave o se lee la base completa | SQL armado pegando texto: `"... WHERE usuario = '" + usuario + "'"` | Consultas con parámetros: `"... WHERE usuario = ?", (usuario,)` |
| **XSS** | Un texto cargado por un usuario ejecuta código en el navegador de otro | `\|safe`, `unsafe_allow_html=True`, `innerHTML` | Dejar que la plantilla "escape" el contenido |
| **Contraseñas en texto plano** | Si se filtra la base, se filtran todas las claves | La columna `clave` guarda la contraseña tal cual | Guardar un **hash** (`generate_password_hash`) |
| **Secretos en el código** | Quien lea el código o un backup tiene las claves | `api_key = "sk-..."` | Variables de entorno y `.env` |
| **Debug activado** | Ante un error, la app muestra su código y a veces una consola | `debug=True` | `DEBUG=False` en producción, desde el `.env` |
| **Escucha en toda la red** | La app responde a cualquier equipo de la red, no solo al proxy | `host="0.0.0.0"` | `127.0.0.1` detrás de un proxy inverso |
| **Archivos con rutas del usuario** | Con `../` se descarga cualquier archivo del servidor | `open(carpeta + nombre_que_escribió_el_usuario)` | Lista de archivos permitidos, funciones seguras |
| **Dependencias sin versión** | Una actualización trae un error o una falla conocida | `flask` sin número en `requirements.txt` | Fijar versiones y revisarlas con `pip-audit` |

Estas categorías forman parte de la lista **OWASP Top 10**, la referencia internacional de riesgos en aplicaciones web.

> **Control:** de esta tabla, ¿cuáles creés que tiene tu aplicación? Anotalas: en la Parte 2 vas a comprobar si acertaste.

---

# Parte 2 · Auditar tu aplicación

## 8. Antes de empezar: la regla de la auditoría

Vas a auditar con el mismo Claude Code con el que hiciste la aplicación.

- **Lo bueno:** Claude conoce los problemas comunes, y es posible que al construir la app ya haya cubierto algunos.
- **El riesgo:** Claude también escribió el código que va a revisar, y tiende a describir lo que **cree** que hizo. "La app tiene login" puede ser cierto en cinco pantallas y falso en la sexta.

> **Confiar, pero verificar.** Toda afirmación de Claude, esté bien o mal, tiene que venir con `archivo:línea`. Si no puede mostrar la línea, es una **sospecha**, no un **hecho**.

### Reglas de trabajo

- Todo se hace sobre la **copia**. La aplicación en uso no se toca.
- **No** se prueban ataques contra la aplicación en uso, aunque sea tuya.
- **No** se muestran en el TV contraseñas, IP públicas, usuarios reales ni datos de clientes.
- Si aparece un secreto real, se anota "secreto en archivo X, línea Y" y se avisa al responsable. No se copia el valor en ningún lado, tampoco en el chat de Claude.

### Organización en equipo

Cada equipo audita la app de un integrante. El **dueño** explica cómo funciona; los otros dos **conducen la auditoría**: quien hizo la app tiende a ver lo que quiso hacer, no lo que hizo. Si sobra tiempo, siguen con la app de otro integrante.

## 9. Las herramientas

| Herramienta | Qué hace | Archivo |
|---|---|---|
| **`CLAUDE.md`** | Reglas de seguridad que Claude lee al empezar cada sesión | [kit_claude/CLAUDE.md](kit_claude/CLAUDE.md) |
| **Permisos** | Impiden que Claude lea `.env`, claves o bases de datos, y piden confirmación antes de `git push`, `pip install`, `curl`, `rm` | [kit_claude/.claude/settings.json](kit_claude/.claude/settings.json) |
| **Skill `/auditoria-seguridad`** | Auditoría completa con regla de evidencia | [SKILL.md](kit_claude/.claude/skills/auditoria-seguridad/SKILL.md) |
| **Skill `/configurar-secretos`** | Saca secretos del código, crea `.env.example` y ajusta `.gitignore`, sin leer tu `.env` | [SKILL.md](kit_claude/.claude/skills/configurar-secretos/SKILL.md) |
| **Plantillas** | `.env.example` y `.gitignore` listos para adaptar | [.env.example](kit_claude/.env.example) · [plantilla.gitignore](kit_claude/plantilla.gitignore) |
| **Auditor automático** | Busca patrones de riesgo sin modificar nada y sin mostrar secretos | [laboratorio/auditar_proyecto.py](laboratorio/auditar_proyecto.py) |
| **Modo Plan** (`Shift + Tab`) | Claude propone los cambios antes de tocar archivos | Incluido en Claude Code |
| **`/security-review`** | Revisa la seguridad de los **cambios pendientes** del repositorio | Incluido en Claude Code |

```mermaid
flowchart LR
    A["Auditor automático<br/>encuentra PATRONES"] --> F["Ficha de auditoría"]
    B["/auditoria-seguridad<br/>razona la LÓGICA"] --> F
    F --> C["Corrección en la copia<br/>(modo Plan)"]
    C --> D["/security-review<br/>revisa lo que cambiaste"]
```

El auditor automático encuentra rápido lo evidente (claves escritas, `debug=True`, SQL armado con texto), pero no entiende si una pantalla debería pedir login. La skill sí puede razonarlo, pero puede equivocarse. Juntas, una controla a la otra.

## 10. Procedimiento paso a paso

```mermaid
flowchart LR
    P1["1 · Preparar<br/>la copia"] --> P2["2 · Mapa<br/>de la app"] --> P3["3 · Auditar"] --> P4["4 · Verificar<br/>con evidencia"] --> P5["5 · Priorizar"] --> P6["6 · Corregir<br/>y probar"]
```

Registrá cada paso en la [ficha de auditoría](laboratorio/ficha_auditoria.md).

### Paso 1 · Preparar la copia (5 min)

1. Abrí la **copia** en VS Code.
2. Si no es un repositorio Git, crealo. **Antes** del commit, revisá con `git status` que no aparezca ningún `.env` ni base de datos; si aparecen, copiá `plantilla.gitignore` del kit como `.gitignore`.

   ```bash
   git init
   git status
   git add .
   git commit -m "estado inicial antes de la auditoria"
   ```

3. Copiá del kit: `CLAUDE.md`, la carpeta `.claude/` y `.env.example`. Si tu proyecto ya tenía `CLAUDE.md`, agregá las reglas al final en lugar de reemplazarlo.
4. Abrí Claude Code en esa carpeta y escribí `/`: tienen que aparecer `auditoria-seguridad` y `configurar-secretos`.

**Ficha:** Parte 0.

### Paso 2 · Mapa de la aplicación (10 min)

```text
Explicame esta aplicación para alguien de soporte técnico que no programa:
qué hace, cómo se arranca, qué datos guarda y dónde, y por dónde entran
datos del usuario (formularios, URL, archivos, webhooks).
Listá todas las rutas o pantallas en una tabla. No cambies nada.
```

El dueño confirma o corrige. Si Claude describe algo que la app no hace, o se olvida de una pantalla, anotalo: también puede equivocarse en la auditoría.

Con el mapa y las secciones 2 a 5 de este manual, completá:

**Ficha:** Parte 1 (dónde vive la app: servidor, VPN, HTTPS, backups) y Parte 2 (cómo está armada).

### Paso 3 · Auditar (10 min)

1. **Auditor automático**, desde la carpeta del curso:

   ```bash
   python clase_12/laboratorio/auditar_proyecto.py "<ruta-a-la-copia>"
   ```

   Revisá cada hallazgo ALTA: ¿es real o es un falso positivo?

2. **Auditoría con Claude:**

   ```text
   /auditoria-seguridad
   ```

   Después pedile: *"Guardá el informe en AUDITORIA.md"*.

**Ficha:** Parte 3.

### Paso 4 · Verificar con evidencia (15 min)

Es el paso más importante. Tomá la tabla **Controles verificados** del informe y desafiala:

```text
Marcaste "login en todas las páginas" como Confirmado. Mostrame, ruta por
ruta, la línea exacta donde se controla. ¿Hay alguna ruta, API o archivo
al que se llegue sin sesión?
```

```text
Para la pantalla que muestra un registro por número: ¿qué pasa si un usuario
cambia el número por el de otra persona? Mostrame la consulta y decime si
filtra por el usuario conectado.
```

```text
Pensá como un atacante que tiene una cuenta de VPN: ¿cuáles serían sus tres
primeros intentos para ver datos que no le corresponden? No los ejecutes,
solo describilos y decime qué línea del código lo permitiría o lo impediría.
```

```text
Este código lo escribiste vos en sesiones anteriores. No asumas que está bien.
¿Qué diste por bueno solo por el nombre de una función o por un comentario,
sin leer su contenido? ¿Qué no revisaste?
```

**Ficha:** Parte 4, cada control como Confirmado, Parcial o No encontrado, siempre con evidencia.

### Paso 5 · Priorizar (5 min)

Pasá los hallazgos a la Parte 5 de la ficha y ordenalos:

```mermaid
flowchart TD
    H["Hallazgo"] --> Q1{"¿Hay señales de que<br/>alguien ya lo aprovechó?"}
    Q1 -->|Sí| E1["No tocar nada.<br/>Escalar a seguridad YA"]
    Q1 -->|No| Q2{"¿Se corrige<br/>en el código?"}
    Q2 -->|Sí| C1["Corregir en la copia (paso 6)<br/>y pedir autorización para publicar"]
    Q2 -->|"No: VPN, HTTPS,<br/>servidor, cuentas"| E2["Escalar a infraestructura<br/>con la ficha"]
```

Dentro de lo que se corrige en el código, este orden suele dar más seguridad con menos riesgo de romper algo:

| Orden | Hallazgo | Cómo pedirlo |
|---:|---|---|
| 1 | Secretos en el código | `/configurar-secretos` |
| 2 | `debug=True` o `0.0.0.0` | "Hacé que debug y host se lean del .env, apagados por defecto" |
| 3 | Rutas sin control de sesión, rol o dueño | "Agregá el control que falta en la ruta X: sesión, rol y dueño del dato" |
| 4 | SQL armado con texto | "Reemplazá esta consulta por una parametrizada" |
| 5 | Contenido sin escapar | "Quitá el contenido sin escapar y explicame qué cambia en pantalla" |
| 6 | Contraseñas sin hash | **Solo planificar.** Afecta a los usuarios existentes y necesita un plan de migración |

### Paso 6 · Corregir y probar (15 min)

Corregí **al menos dos** hallazgos. Para cada uno:

1. **Plan**, en modo Plan (`Shift + Tab`):

   ```text
   Proponé cómo corregir el hallazgo #N de AUDITORIA.md. Explicá el impacto:
   ¿algo deja de funcionar para los usuarios? ¿hay que cambiar datos
   existentes? ¿hace falta una dependencia nueva? No cambies nada todavía.
   ```

2. **Aplicar** solo si entendés el plan. Si no, pedí que lo explique con un ejemplo.
3. **Probar** que la app sigue funcionando: arrancá la copia con un `.env` de desarrollo y datos ficticios, y hacé el recorrido normal de un usuario. Si no se puede arrancar en clase, anotá "pendiente de prueba".
4. **Revisar el cambio**, antes del commit:

   ```text
   /security-review
   ```

5. **Guardar** si la revisión no encontró problemas nuevos:

   ```bash
   git add .
   git commit -m "corrige hallazgo #N"
   ```

**Ficha:** marcá las casillas de la Parte 5.

## 11. Consejos para auditar

1. **Empezá por los datos.** Cuanto más sensibles, más estricta la auditoría.
2. **El dueño explica, otro audita.**
3. **Sin `archivo:línea` no hay hecho.**
4. **Revisá las rutas una por una.** Los problemas suelen estar en la que se agregó al final "rápido".
5. **Mirá lo que no es código:** `static/`, backups, archivos `.db`, JSON exportados de n8n, notebooks con salidas.
6. **Preguntá por el historial de Git:** un secreto borrado hoy puede seguir en un commit viejo.
7. **Una corrección por vez**, con prueba después de cada una.
8. **Desconfiá de "listo, todo seguro".** Preguntá: *"¿Qué no revisaste?"*
9. **Lo que no está en el código también cuenta:** VPN, HTTPS, cuentas, backups, logs. Va a la ficha aunque no lo corrijas vos.
10. **Anotá todo.** La ficha es la base del mensaje para infraestructura.

## 12. Autorización y escalamiento

| Situación | ¿Lo podés hacer vos? | Qué hacer |
|---|---|---|
| Auditar y corregir la copia de desarrollo | Sí | Procedimiento de la sección 10 |
| Publicar la corrección en la app en uso | **Requiere autorización** | Avisar a los usuarios, tener backup, poder volver atrás |
| Migrar contraseñas a hash en la app en uso | **Requiere autorización** | Plan de migración |
| Poner HTTPS, cambiar la VPN o el firewall | **No** | Escalar a infraestructura con la ficha |
| Instalar túneles o servicios de acceso remoto | **No** | Proponerlo a seguridad |
| Probar ataques contra la app en uso | **No, sin autorización escrita** | Describir el riesgo en la ficha |
| Encontrar un secreto real expuesto | No lo uses ni lo copies | Escalar: hay que rotarlo |
| Sospechar que alguien ya entró | **No toques nada** | Escalar de inmediato; no borrar ni reiniciar |

## 13. Si algo no sale como esperabas

| Situación | Cómo interpretarla |
|---|---|
| El auditor automático no encontró nada | No significa que la app sea segura: no ve errores de lógica |
| Claude dice "no encontré vulnerabilidades" | Pedí la tabla de controles con evidencia, ruta por ruta |
| Claude marca un problema y el dueño dice que no lo es | Pedí que muestre cómo se aprovecharía. Si no puede, queda como sospecha |
| Claude propone una corrección que no entendés | No la apliques. Pedí que la explique con un ejemplo |
| Claude intenta leer `.env` y se bloquea | Es lo esperado: los permisos del kit lo impiden |
| La app no arranca después de crear el `.env` | Falta una variable o hay espacios o comillas de más. Compará con `.env.example` |
| `/security-review` dice que no hay cambios | No hay cambios pendientes: se ejecuta antes del commit |
| No aparecen las skills al escribir `/` | La carpeta `.claude/` no quedó en la raíz del proyecto, o Claude Code se abrió en otra carpeta |
| La app no tiene login porque "es interna" | Con VPN de red completa, "interno" incluye a cualquiera que tenga una cuenta VPN |
| No sabés cómo está configurada la VPN o si hay HTTPS | Es un hallazgo: anotá "no sé" y a quién preguntar |

---

# Cierre

## Puesta en común

Cada equipo, 2 minutos en el TV:

1. Qué app auditaron y qué datos maneja (sin datos sensibles).
2. Un control que Claude dio por bueno y la verificación confirmó o desmintió.
3. Los tres hallazgos prioritarios y los que corrigieron en la copia.
4. Qué tiene que escalar el dueño de la app y a quién.

## Resumen

```text
  Funciona             ≠  es seguro
  "Interno" o "VPN"    ≠  protegido            → login en cada pantalla
  VPN                  ≠  HTTPS                → la VPN cifra hasta la empresa, no hasta la app
  Claude dice que sí   ≠  verificado           → archivo:línea
  Código               →  Git
  Secretos y datos     →  nunca a Git          → .env y backup
  Desarrollo           ≠  producción           → nunca en el mismo equipo
```

## Próximos 30 días

Completá la Parte 6 de la ficha:

- **Esta semana:** instalar el kit en todas tus apps y auditarlas con este mismo procedimiento.
- **En 15 días:** enviar el mensaje de la Parte 7 a infraestructura (HTTPS, acceso, servidor, backups).
- **En 30 días:** correcciones ALTA publicadas con autorización; la app en camino de salir de la PC personal.

Todo lo construido en el curso (automatizaciones en n8n, integraciones, agentes) sigue la misma regla: **antes de que lo use otra persona, se audita, se prueba fuera de producción y se publica con autorización.** Las skills del kit pueden crecer con lo que aprendas; por ejemplo, sumar a `/auditoria-seguridad` una revisión específica de workflows de n8n.

---

## Materiales

| Archivo | Para qué |
|---|---|
| [laboratorio/ficha_auditoria.md](laboratorio/ficha_auditoria.md) | Ficha de auditoría, plan de 30 días y mensaje de escalamiento |
| [laboratorio/auditar_proyecto.py](laboratorio/auditar_proyecto.py) | Auditor automático de solo lectura |
| [kit_claude/CLAUDE.md](kit_claude/CLAUDE.md) | Reglas de seguridad para cada proyecto |
| [kit_claude/.claude/settings.json](kit_claude/.claude/settings.json) | Permisos de Claude Code |
| [kit_claude/.claude/skills/auditoria-seguridad/SKILL.md](kit_claude/.claude/skills/auditoria-seguridad/SKILL.md) | Skill de auditoría |
| [kit_claude/.claude/skills/configurar-secretos/SKILL.md](kit_claude/.claude/skills/configurar-secretos/SKILL.md) | Skill para pasar secretos a `.env` |
| [kit_claude/.env.example](kit_claude/.env.example) | Plantilla de `.env.example` |
| [kit_claude/plantilla.gitignore](kit_claude/plantilla.gitignore) | Plantilla de `.gitignore` (copiarla como `.gitignore`) |

### Herramientas complementarias

| Herramienta | Para qué | Comando |
|---|---|---|
| `pip-audit` | Fallas conocidas en dependencias de Python | `pip-audit -r requirements.txt` |
| `npm audit` | Lo mismo para JavaScript | `npm audit` |
| `gitleaks` | Secretos en todo el historial de Git | `gitleaks detect` |
| Dependabot (GitHub) | Avisa cuando una dependencia tiene una falla conocida | Configuración del repositorio |

### Para seguir aprendiendo

- [OWASP Top 10](https://owasp.org/www-project-top-ten/): los riesgos más comunes en aplicaciones web.
- [Seguridad en Claude Code](https://code.claude.com/docs/en/security): permisos, sandbox y buenas prácticas.
- [claude-code-security-review](https://github.com/anthropics/claude-code-security-review): revisión de seguridad automática en cada pull request de GitHub.

## Glosario

| Término | Significado |
|---|---|
| **Cliente / servidor** | El navegador que pide / el equipo donde corre la app y responde |
| **Producción** | El sistema que usan las personas para trabajar |
| **Desarrollo** | El lugar donde se construye y prueba, con datos ficticios |
| **HTTP / HTTPS** | El idioma de la web / el mismo idioma dentro de un canal cifrado |
| **TLS / certificado** | El cifrado de HTTPS / el documento que prueba la identidad del servidor |
| **VPN** | Túnel cifrado que conecta un equipo externo a la red de la empresa |
| **Proxy inverso** | Servidor que recibe las conexiones, aplica HTTPS y registra accesos antes de pasarlas a la app |
| **Zero Trust** | Cada acceso se verifica por identidad, sin confiar en "estar dentro de la red" |
| **MFA** | Segundo factor: además de la clave, un código en el celular |
| **Mínimo privilegio** | Dar acceso solo a lo necesario para la tarea |
| **Variable de entorno** | Valor de configuración que la app recibe al arrancar, en lugar de tenerlo escrito en el código |
| **`.env` / `.gitignore`** | Archivo con la configuración y los secretos / lista de lo que Git no debe guardar |
| **Vulnerabilidad** | Error que permite hacer algo que no debería poder hacerse |
| **Inyección SQL** | Colar instrucciones en una consulta a la base de datos a través de un formulario |
| **XSS** | Colar código que se ejecuta en el navegador de otra persona |
| **IDOR** | Acceder a un registro ajeno cambiando su número en la dirección |
| **Hash** | Transformación irreversible de una contraseña que permite verificarla sin guardarla |
| **Falso positivo** | Algo que una herramienta marca como problema y no lo es |
| **Rotar un secreto** | Reemplazar una clave expuesta por una nueva e invalidar la anterior |
