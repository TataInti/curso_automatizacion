# De aplicaciones separadas a datos conectados

## Claves principales, claves foráneas e integración segura

**Duración:** 2 horas  
**Nivel:** inicial. No hace falta experiencia en bases de datos.  
**Forma de trabajo:** primero vas a entender los conceptos con una aplicación clásica de clientes y servicios; después vas a analizarlos en una aplicación que ya desarrollaste.

---

## ¿Qué vas a poder hacer al terminar?

Al finalizar esta clase vas a poder:

- reconocer qué información guarda una aplicación y cómo la organiza;
- identificar una clave principal y una clave foránea;
- explicar cómo se conectan clientes, servicios y solicitudes;
- detectar cuándo dos aplicaciones podrían estar hablando del mismo cliente o servicio;
- dibujar una idea inicial para consultar información de varias aplicaciones;
- explicar por qué conviene probar integraciones fuera de producción y cómo separar consultas de escrituras.

> La meta de hoy es comprender y dibujar una integración posible. No vamos a conectarnos a bases de producción ni a modificar datos reales.

---

## Recorrido de la clase

| Tiempo | Etapa | Resultado |
|---:|---|---|
| 10 min | Mirar el problema | Identificás por qué varias aplicaciones pueden necesitar datos relacionados. |
| 15 min | Reconocer tablas y datos | Hacés un inventario simple de una aplicación. |
| 20 min | Entender PK y FK | Marcás cómo se identifican y se relacionan los registros. |
| 15 min | Encontrar datos compartidos | Detectás si dos aplicaciones representan los mismos datos con identificadores distintos. |
| 15 min | Lecturas, escrituras y producción | Comprendés los riesgos y las alternativas de consulta. |
| 35 min | Diseñar una integración | Dibujás un flujo posible entre tus aplicaciones y una capa central de consulta. |
| 10 min | Explicar y revisar | Explicás la lógica del diseño y anotás qué habría que verificar. |

---

# 1. El desafío: varias aplicaciones, información relacionada

Imaginá una organización que usa varias aplicaciones:

- un sistema de **clientes**;
- un catálogo de **servicios**;
- una aplicación para registrar **solicitudes o contrataciones**;
- otra para consultar actividad, atención o reportes.

Cada aplicación puede funcionar por separado. El desafío aparece cuando queremos responder preguntas que cruzan información:

- ¿qué servicios solicitó cada cliente?
- ¿cuántas solicitudes están pendientes?
- ¿qué clientes contrataron un servicio determinado?
- ¿cómo consultar datos de varias aplicaciones sin copiarlos y pegarlos manualmente?

## Idea clave

Integrar aplicaciones significa definir cómo intercambian o relacionan información. **No significa necesariamente que todas tengan que guardar todo en una única tabla o en una única base de datos.**

### Pausa breve

Pensá en las aplicaciones que ya desarrollaste:

1. ¿Qué información guarda cada una?
2. ¿Hay datos de clientes, servicios, solicitudes u otros elementos que aparezcan en más de una aplicación?
3. ¿Qué te gustaría poder consultar en conjunto?

Anotá una respuesta para cada pregunta. Más adelante vas a volver sobre estas ideas.

---

# 2. Antes de hablar de claves: ¿qué es una tabla?

Una tabla organiza información de un mismo tipo. En una aplicación clásica de clientes y servicios, podríamos encontrar:

**`clientes`**

| id_cliente | nombre | correo |
|---:|---|---|
| 101 | Alex Pérez | alex@example.com |
| 102 | Samira López | samira@example.com |

**`servicios`**

| id_servicio | nombre | precio_base |
|---:|---|---:|
| 7 | Mantenimiento mensual | 25000 |
| 8 | Asesoría inicial | 18000 |

- Cada **columna** describe un dato: `nombre`, `correo`, `precio_base`.
- Cada **fila** contiene la información de un cliente o de un servicio.
- El conjunto de tablas forma parte de una base de datos.

Una aplicación puede tener varias tablas porque administra distintos tipos de información y las relaciones entre ellos.

## Ejercicio 1 — Inventario de una aplicación tuya

Elegí una aplicación que hayas desarrollado y completá:

| Pregunta | Tu respuesta |
|---|---|
| ¿Cómo se llama la aplicación? | |
| ¿Para qué sirve? | |
| ¿Qué tipos de información guarda? | |
| ¿Qué tablas tiene o podría tener? | |
| Elegí una tabla: ¿qué representa cada fila? | |

Si la herramienta que usaste no muestra tablas directamente, describí qué objetos o registros guarda. La idea es identificar los tipos de datos, aunque la estructura haya sido generada automáticamente.

---

# 3. Clave principal: cómo reconocer un registro

Una **clave principal**, también llamada **PK** por *Primary Key*, es el dato que identifica de manera única una fila de una tabla.

En la tabla `clientes`, `id_cliente` identifica cada registro:

| id_cliente | nombre | correo |
|---:|---|---|
| 101 | Alex Pérez | alex@example.com |
| 102 | Samira López | samira@example.com |

## ¿Por qué no usar solamente el nombre o el correo?

Los nombres pueden repetirse o cambiar. Un correo puede modificarse. Un identificador creado para el registro ayuda a seguir refiriéndose al mismo cliente aunque cambien algunos de sus datos.

Una PK suele cumplir estas características:

- identifica una sola fila;
- no se repite dentro de la tabla;
- se mantiene estable durante la vida del registro.

## Ejercicio 2 — Buscá la clave

Volvé a la aplicación que elegiste.

1. ¿Qué campo identifica cada registro?
2. ¿Ese campo podría repetirse?
3. ¿Podría cambiar si cambia el nombre o una descripción?
4. Si no encontrás un campo claro, anotá que tu diseño necesita definir uno.

Completá:

```text
Tabla elegida:
Qué representa cada fila:
Posible clave principal:
Por qué identifica una fila:
```

> Pensá la PK como el número único de un registro: sirve para identificarlo aunque otros datos cambien.

---

# 4. Clave foránea: cómo conectar registros

Una **clave foránea**, también llamada **FK** por *Foreign Key*, es un campo que guarda la referencia a una fila de otra tabla.

La tabla `solicitudes_servicio` puede registrar qué cliente solicitó qué servicio:

| id_solicitud | id_cliente | id_servicio | estado |
|---:|---:|---:|---|
| 5001 | 101 | 7 | Pendiente |
| 5002 | 102 | 8 | Confirmada |
| 5003 | 101 | 8 | Pendiente |

- `clientes.id_cliente` es la PK de `clientes`.
- `servicios.id_servicio` es la PK de `servicios`.
- `solicitudes_servicio.id_solicitud` es la PK de `solicitudes_servicio`.
- `solicitudes_servicio.id_cliente` es una FK que apunta a `clientes.id_cliente`.
- `solicitudes_servicio.id_servicio` es una FK que apunta a `servicios.id_servicio`.

La solicitud 5001 corresponde al cliente 101 y al servicio 7. Las relaciones permiten recuperar los nombres y otros detalles cuando hacen falta.

## Diagrama de las tablas

```mermaid
erDiagram
    CLIENTES ||--o{ SOLICITUDES_SERVICIO : realiza
    SERVICIOS ||--o{ SOLICITUDES_SERVICIO : incluye

    CLIENTES {
        int id_cliente PK
        string nombre
        string correo
    }
    SERVICIOS {
        int id_servicio PK
        string nombre
        decimal precio_base
    }
    SOLICITUDES_SERVICIO {
        int id_solicitud PK
        int id_cliente FK
        int id_servicio FK
        string estado
    }
```

La notación indica:

- un cliente puede realizar ninguna, una o muchas solicitudes;
- cada solicitud corresponde a un cliente;
- un servicio puede aparecer en ninguna, una o muchas solicitudes;
- cada solicitud refiere a un servicio.

## ¿Qué aporta esta relación?

En vez de copiar el nombre, correo y precio en cada solicitud, se guardan referencias a los registros relacionados. Después, una consulta puede presentar los datos juntos.

```text
clientes.id_cliente     ← solicitudes_servicio.id_cliente
      PK                                FK

servicios.id_servicio   ← solicitudes_servicio.id_servicio
      PK                                FK
```

## Reglas que conviene revisar

- La FK debe apuntar al registro correcto.
- El valor de la FK debería existir en la tabla referenciada, de acuerdo con las reglas de la base.
- Borrar o cambiar un registro relacionado puede afectar otros datos; esa decisión requiere una regla explícita.

Una relación no es solo una línea en un diagrama: define cómo se interpreta y se mantiene la conexión entre los datos.

## Ejercicio 3 — Dibujá una relación en tu aplicación

Buscá dos tipos de información que podrían estar conectados. Por ejemplo, clientes y solicitudes; servicios y solicitudes; usuarios y permisos.

Completá:

```text
Tabla A:
Qué representa cada fila:
PK de la tabla A:

Tabla B:
Qué representa cada fila:
PK de la tabla B:

Campo de la tabla B que podría ser FK:
¿A qué PK apuntaría?
```

Dibujá la relación:

```text
Tabla A.PK  ←  Tabla B.FK
```

---

# 5. Cuando dos aplicaciones representan el mismo cliente o servicio

Ahora imaginá dos aplicaciones independientes.

El sistema de clientes tiene:

| id_cliente | nombre |
|---:|---|
| 101 | Alex Pérez |

El sistema de facturación tiene:

| codigo_cliente | nombre |
|---|---|
| CLI-884 | Alex Pérez |

Las dos filas podrían representar al mismo cliente, pero cada sistema usa un identificador diferente. El nombre ayuda a reconocer una posible coincidencia, pero no alcanza como regla segura: puede repetirse o cambiar.

Al integrar sistemas hay que decidir cómo resolver esa identidad. Algunas posibilidades son:

- mantener una tabla de correspondencias entre el ID de cada sistema y un ID común;
- usar un identificador común acordado por los sistemas, cuando exista y sea apropiado;
- consultar una API o servicio que ya resuelva esa correspondencia;
- dejar el dato sin vincular hasta contar con una forma confiable de identificarlo.

Ejemplo de tabla de correspondencias:

| sistema_origen | id_origen | id_comun |
|---|---|---|
| Clientes | 101 | cliente-0008 |
| Facturación | CLI-884 | cliente-0008 |

## Ejercicio 4 — Encontrá un dato compartido

Elegí dos aplicaciones que conozcas o hayas desarrollado y completá:

| Pregunta | Aplicación A | Aplicación B |
|---|---|---|
| ¿Qué entidad podría aparecer en ambas? | | |
| ¿Qué campo la identifica? | | |
| ¿El identificador es el mismo en ambos sistemas? | | |
| ¿Qué dato permitiría confirmar que es el mismo cliente, servicio u otro registro? | | |

Si todavía no conocés la respuesta, anotá **“falta validar”**. Distinguir un hecho confirmado de una suposición ayuda a evitar que una integración mezcle registros distintos.

---

# 6. Lecturas y escrituras: ¿qué puede competir?

- Una **escritura** agrega, cambia o elimina información.
- Una **lectura** consulta información.

Las bases de datos modernas están preparadas para que varias operaciones ocurran al mismo tiempo. Sin embargo, una lectura no es siempre gratis: una consulta muy pesada puede consumir memoria, procesador o disco. Dependiendo del motor, la configuración y la operación, algunas lecturas también pueden esperar por bloqueos o competir con escrituras.

Por eso, conviene preguntar:

- ¿qué consulta se ejecuta y con qué frecuencia?
- ¿cuántos datos tiene que recorrer?
- ¿la consulta ocurre sobre la base que usa la aplicación para trabajar?
- ¿qué impacto tendría una demora para quienes están registrando o actualizando datos?
- ¿se puede consultar una copia o una réplica destinada a lectura?

## Producción y ambientes de prueba

**Producción** es el ambiente que utilizan las personas y los sistemas para trabajar con datos reales.

Para diseñar y probar integraciones, se pueden usar alternativas separadas:

- **datos ficticios:** permiten ensayar una lógica sin copiar información real;
- **copia de desarrollo o prueba:** sirve para experimentar de manera aislada;
- **réplica de lectura:** recibe cambios desde la base principal y atiende consultas; puede tener cierto retraso;
- **capa central de consulta:** reúne información para búsquedas, reportes o conocimiento, mientras las aplicaciones originales siguen gestionando sus datos.

Un backup es una copia para recuperación. Puede servir como punto de partida para crear un ambiente de prueba, pero no siempre está configurado directamente para ejecutar consultas.

## Idea clave sobre concurrencia

> Una base central no elimina automáticamente la competencia entre lecturas y escrituras. Si todas las aplicaciones consultan y modifican la misma base central, esa base puede concentrar la carga. Una réplica o una capa central alimentada para consultas puede separar mejor los trabajos, con decisiones adicionales sobre actualización y retrasos.

---

# 7. Capa central de consulta: una opción para integrar

Una arquitectura posible conserva las aplicaciones que registran clientes, servicios y solicitudes, y prepara otra capa para consultar información de varias fuentes:

```mermaid
flowchart LR
    A[Aplicación de clientes] --> DBA[(Base operacional de clientes)]
    B[Aplicación de servicios] --> DBB[(Base operacional de servicios)]
    C[Aplicación de solicitudes] --> DBC[(Base operacional de solicitudes)]

    DBA -->|API, eventos o sincronización| HUB[(Capa central de consulta)]
    DBB -->|API, eventos o sincronización| HUB
    DBC -->|API, eventos o sincronización| HUB

    HUB --> Q[Consultas, reportes o búsqueda]
```

La capa central puede organizar datos para consultas comunes. Para que funcione bien, el diseño debe aclarar:

- qué aplicación es responsable de actualizar cada tipo de dato;
- qué identificadores permiten vincular clientes, servicios y solicitudes;
- cómo llegan los cambios a la capa central;
- cada cuánto se actualiza;
- quién tiene permiso para consultar o modificar;
- qué hacer cuando dos sistemas tienen información diferente.

Esta es una alternativa para analizar, no una receta universal. Una integración real puede usar APIs, eventos, sincronizaciones programadas, réplicas u otras herramientas. La decisión depende de las aplicaciones y de cuánto importa tener los datos actualizados al instante.

## Motores y conectores, en pocas palabras

El **motor de base de datos** es el software que guarda, organiza y permite consultar información. Algunos ejemplos son PostgreSQL, MySQL, SQL Server y SQLite.

Una aplicación puede comunicarse con un motor mediante una conexión, un controlador o un servicio intermedio. El recorrido simplificado se ve así:

```mermaid
flowchart LR
    APP[Aplicación] -->|solicita una operación| CON[Conector, API o servicio]
    CON -->|envía solicitud y credenciales| DB[(Motor de base de datos)]
    DB -->|devuelve resultado| CON
    CON -->|presenta el resultado| APP
```

No hace falta que todas las aplicaciones usen el mismo motor para poder integrarse. Sí hace falta definir cómo se comunican, qué datos comparten y cómo se relacionan sus identificadores.

---

# 8. Taller: diseñá una integración posible para tus aplicaciones

Usá el inventario y las relaciones que completaste. Elegí dos aplicaciones propias o conocidas. Dibujá una propuesta inicial para consultar información relacionada.

## Paso A — Identificá las fuentes

```text
Aplicación 1:
Qué información administra:
Qué tabla o entidad te interesa:

Aplicación 2:
Qué información administra:
Qué tabla o entidad te interesa:
```

## Paso B — Marcá las claves

Para cada tabla que uses, anotá:

| Tabla | Qué representa una fila | PK | FK, si existe |
|---|---|---|---|
| | | | |
| | | | |

## Paso C — Buscá una relación entre aplicaciones

```text
¿Qué dato podría representar lo mismo en ambos sistemas?
¿Qué identificador tiene en el primer sistema?
¿Qué identificador tiene en el segundo?
¿Cómo se podría confirmar que se trata del mismo registro?
¿Qué dato o correspondencia falta definir?
```

## Paso D — Decidí qué se escribe y qué se consulta

| Dato | Aplicación que lo modifica | Aplicaciones que lo necesitan consultar |
|---|---|---|
| | | |
| | | |

La aplicación que modifica un dato puede ser su **fuente de verdad**: el lugar autorizado para mantener ese dato actualizado.

## Paso E — Dibujá el flujo

Incluí:

- las aplicaciones de origen;
- sus bases o conjuntos de datos;
- la capa central de consulta, si la proponés;
- las flechas que indiquen lectura, escritura o sincronización;
- las PK y FK o correspondencias necesarias.

Podés usar este esquema Mermaid y reemplazar los nombres por los de tus aplicaciones:

```mermaid
flowchart LR
    A[Mi aplicación A] --> DBA[(Base de A)]
    B[Mi aplicación B] --> DBB[(Base de B)]
    DBA -->|mecanismo por definir| HUB[(Capa central de consulta)]
    DBB -->|mecanismo por definir| HUB
    HUB --> Q[Consulta que quiero resolver]
```

## Paso F — Elegí un ambiente de prueba

Respondé:

1. ¿Cómo probarías la relación sin conectarte a producción?
2. ¿Usarías datos ficticios, una copia o una réplica de lectura? ¿Por qué?
3. ¿Qué permiso mínimo necesitaría la prueba?
4. ¿Qué posible retraso o diferencia entre datos tendrías que contemplar?

---

# 9. Revisión de la propuesta

Usá estas preguntas para revisar tu diseño:

- ¿Cada tabla tiene una PK clara?
- ¿Las FK apuntan a la tabla y clave correctas?
- ¿Identificaste si dos aplicaciones usan IDs diferentes para el mismo cliente, servicio u otro elemento?
- ¿Quedó claro qué sistema puede modificar cada dato?
- ¿La capa central recibe datos de una forma definida?
- ¿Separaste las consultas de la base operacional cuando el volumen o el impacto lo justifican?
- ¿La prueba se puede hacer fuera de producción?
- ¿Anotaste qué decisiones todavía necesitan confirmación?

## Explicación de cierre

Completá y explicá en tus palabras:

> “En mi propuesta, la PK de __________ identifica __________. La FK __________ relaciona __________ con __________. La aplicación __________ es responsable de actualizar __________. Para consultar información de varias aplicaciones, propongo __________. Voy a probarlo en __________ para cuidar el ambiente de producción.”

---

# 10. Resumen

- Una tabla organiza registros de un mismo tipo.
- La PK identifica de manera única una fila.
- La FK conecta una fila con otra tabla.
- Una aplicación de clientes y servicios puede relacionar clientes, servicios y solicitudes mediante PK y FK.
- Dos aplicaciones pueden tener identificadores distintos para un mismo cliente o servicio; esa correspondencia se diseña y se valida.
- Integrar no siempre significa reemplazar las bases existentes por una única base.
- Las lecturas y escrituras pueden competir por recursos, según el motor, la consulta y la carga.
- Una réplica de lectura o una capa central de consulta puede ayudar a separar cargas, pero también requiere pensar en actualización, retraso, permisos e identidad de los datos.
- Las pruebas se diseñan fuera de producción, con datos y accesos adecuados.

## Glosario corto

| Término | Explicación sencilla |
|---|---|
| Tabla | Conjunto organizado de registros de un mismo tipo. |
| Registro o fila | Un elemento guardado en una tabla. |
| PK / clave principal | Campo que identifica una fila de manera única. |
| FK / clave foránea | Campo que referencia una fila de otra tabla. |
| Motor de base de datos | Software que guarda y permite consultar datos. |
| Producción | Ambiente operativo que utilizan personas y sistemas con datos reales. |
| Copia de prueba | Ambiente aislado para experimentar sin modificar producción. |
| Réplica de lectura | Copia que recibe cambios de otra base y se usa principalmente para consultas. |
| Fuente de verdad | Sistema responsable de mantener actualizado un dato determinado. |
| Capa central de consulta | Lugar preparado para consultar datos que llegan de varias fuentes. |
