"""
Auditoría rápida de un proyecto — SOLO LECTURA.

Recorre una carpeta y busca señales de riesgo frecuentes en aplicaciones
hechas con asistencia de IA (Flask, Streamlit, HTML/JS, workflows de n8n).

- No modifica ni borra nada.
- No envía nada por la red.
- No muestra el valor de los secretos que encuentra: solo archivo y línea.

Uso:
    python auditar_proyecto.py                 # audita la carpeta actual
    python auditar_proyecto.py C:\\ruta\\a\\mi_app   # audita tu proyecto

IMPORTANTE: es un detector de pistas, no un auditor completo.
- Puede marcar cosas que no son un problema (falsos positivos).
- No encuentra fallas de lógica, como un permiso mal pensado.
Cada hallazgo se verifica a mano o con Claude antes de concluir algo.
"""

import re
import subprocess
import sys
from pathlib import Path

CARPETAS_IGNORADAS = {".git", ".venv", "venv", "env", "node_modules", "__pycache__",
                      ".ipynb_checkpoints", "dist", "build", ".next",
                      ".claude"}  # kit de Claude: contiene las reglas, no código de la app
ARCHIVOS_IGNORADOS = {"CLAUDE.md", "AUDITORIA.md"}  # reglas e informe de auditoría
EXTENSIONES_TEXTO = {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".htm", ".json",
                     ".yml", ".yaml", ".toml", ".ini", ".cfg", ".env", ".txt", ".md",
                     ".ps1", ".sh", ".bat", ".sql", ".php", ".ipynb"}
TAMANO_MAXIMO = 2_000_000  # bytes

# (severidad, código, descripción, expresión regular)
REGLAS = [
    ("ALTA", "SECRETO", "Posible clave, token o contraseña escrita en el código",
     re.compile(r"""(?i)(password|passwd|clave|contrase(ñ|n)a|secret|secret_key|api_?key|token|auth)\s*[:=]\s*['"][^'"\s]{4,}['"]""")),
    ("ALTA", "SECRETO", "Formato típico de clave de servicio (OpenAI/Anthropic/GitHub/AWS/Google)",
     re.compile(r"(sk-[A-Za-z0-9_\-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{30,})")),
    ("ALTA", "SECRETO", "Clave privada incluida en un archivo",
     re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("ALTA", "SQL", "Consulta SQL armada pegando texto (posible inyección SQL)",
     re.compile(r"""(?i)(execute|executemany|query|raw)\s*\(\s*(f['"]|['"][^'"]*(select|insert|update|delete)[^'"]*['"]\s*(\+|%|\.format))""")),
    ("ALTA", "SQL", "Consulta SQL con + o f-string",
     re.compile(r"""(?i)['"]\s*(select|insert into|update|delete from)\b[^'"]*['"]+\s*\+""")),
    ("ALTA", "EJECUCION", "Ejecución de código o comandos con datos variables",
     re.compile(r"\b(eval|exec)\s*\(|shell\s*=\s*True|os\.system\s*\(")),
    ("MEDIA", "DEBUG", "Modo debug activado",
     re.compile(r"debug\s*=\s*True|DEBUG\s*=\s*True|FLASK_DEBUG\s*=\s*1")),
    ("MEDIA", "EXPOSICION", "Escucha en todas las interfaces de red (0.0.0.0)",
     re.compile(r"0\.0\.0\.0")),
    ("MEDIA", "XSS", "Contenido mostrado sin escapar (posible XSS)",
     re.compile(r"\|\s*safe\b|unsafe_allow_html\s*=\s*True|\.innerHTML\s*=|Markup\(|dangerouslySetInnerHTML")),
    ("MEDIA", "TLS", "Verificación de certificados desactivada",
     re.compile(r"verify\s*=\s*False|rejectUnauthorized\s*:\s*false")),
    ("MEDIA", "CORS", "CORS abierto a cualquier origen",
     re.compile(r"""Access-Control-Allow-Origin['"]?\s*[:,]\s*['"]\*|CORS\([^)]*\)\s*$|origins\s*=\s*['"]\*""")),
    ("MEDIA", "ARCHIVOS", "Ruta de archivo construida con datos del pedido (posible path traversal)",
     re.compile(r"(open|send_file|send_from_directory|os\.path\.join)\s*\([^)]*request\.")),
    ("BAJA", "DESERIALIZACION", "Carga de datos con pickle/yaml inseguro",
     re.compile(r"pickle\.loads?\(|yaml\.load\((?![^)]*SafeLoader)")),
]


def es_texto(ruta):
    return ruta.suffix.lower() in EXTENSIONES_TEXTO or ruta.name.startswith(".env")


def recorrer(raiz):
    for ruta in raiz.rglob("*"):
        if any(parte in CARPETAS_IGNORADAS for parte in ruta.relative_to(raiz).parts):
            continue
        if ruta.is_file():
            yield ruta


def raiz_git(carpeta):
    try:
        salida = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=carpeta,
                                capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return Path(salida.stdout.strip()) if salida.returncode == 0 else None


def archivos_versionados(raiz):
    """Devuelve el conjunto de archivos que Git está siguiendo (si es un repo)."""
    try:
        salida = subprocess.run(["git", "ls-files"], cwd=raiz, capture_output=True,
                                text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if salida.returncode != 0:
        return None
    return {(raiz / linea).resolve() for linea in salida.stdout.splitlines()}


def revisar_contenido(raiz, hallazgos):
    for ruta in recorrer(raiz):
        if not es_texto(ruta) or ruta.stat().st_size > TAMANO_MAXIMO:
            continue
        if ruta.resolve() == Path(__file__).resolve() or ruta.name in ARCHIVOS_IGNORADOS:
            continue  # no auditarse a sí mismo ni a los archivos del kit
        try:
            lineas = ruta.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for n, linea in enumerate(lineas, start=1):
            siguiente = lineas[n] if n < len(lineas) else ""
            for severidad, codigo, descripcion, patron in REGLAS:
                # Para SQL se mira también la línea siguiente: muchas consultas
                # se arman en varias líneas ("SELECT ... '" + variable).
                texto = linea + " " + siguiente.strip() if codigo == "SQL" else linea
                if patron.search(texto):
                    hallazgos.append((severidad, codigo, descripcion,
                                      f"{ruta.relative_to(raiz)}:{n}"))


def revisar_archivos_sensibles(raiz, hallazgos):
    versionados = archivos_versionados(raiz)
    repo = raiz_git(raiz)
    candidatos = [raiz / ".gitignore"] + ([repo / ".gitignore"] if repo else [])
    existentes = [g for g in candidatos if g.exists()]
    reglas_ignore = "\n".join(g.read_text(encoding="utf-8", errors="ignore") for g in existentes)

    for ruta in recorrer(raiz):
        nombre = ruta.name.lower()
        rel = ruta.relative_to(raiz)
        if nombre.startswith(".env") and nombre not in {".env.example", ".env.ejemplo"}:
            if versionados is not None and ruta.resolve() in versionados:
                hallazgos.append(("ALTA", "SECRETO", "Archivo .env incluido en Git (se publica con el repo)", str(rel)))
            elif ".env" not in reglas_ignore:
                hallazgos.append(("MEDIA", "SECRETO", "Archivo .env sin regla en .gitignore", str(rel)))
        if ruta.suffix.lower() in {".db", ".sqlite", ".sqlite3", ".bak", ".dump", ".sql", ".csv", ".xlsx"}:
            hallazgos.append(("MEDIA", "DATOS", "Datos o backup dentro de la carpeta del proyecto", str(rel)))
        if ruta.suffix.lower() in {".pem", ".key", ".pfx", ".p12", ".ovpn"}:
            hallazgos.append(("ALTA", "SECRETO", "Certificado, clave o perfil VPN dentro del proyecto", str(rel)))

    if not existentes and versionados is not None:
        hallazgos.append(("MEDIA", "SECRETO", "El repositorio no tiene .gitignore", "."))


def revisar_dependencias(raiz, hallazgos):
    req = raiz / "requirements.txt"
    if req.exists():
        for n, linea in enumerate(req.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            limpia = linea.split("#")[0].strip()
            if limpia and not limpia.startswith("-") and not re.search(r"[=<>~!]", limpia):
                hallazgos.append(("BAJA", "DEPENDENCIAS",
                                  f"Dependencia sin versión fijada: {limpia}", f"requirements.txt:{n}"))
    elif any(raiz.glob("*.py")):
        hallazgos.append(("BAJA", "DEPENDENCIAS",
                          "Proyecto Python sin requirements.txt (no se sabe qué versiones usa)", "."))


def main():
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    destino = destino.resolve()
    if not destino.is_dir():
        sys.exit(f"No existe la carpeta {destino}")

    hallazgos = []
    revisar_contenido(destino, hallazgos)
    revisar_archivos_sensibles(destino, hallazgos)
    revisar_dependencias(destino, hallazgos)

    orden = {"ALTA": 0, "MEDIA": 1, "BAJA": 2}
    hallazgos = sorted(set(hallazgos), key=lambda h: (orden[h[0]], h[1], h[3]))

    print(f"\nAuditoría rápida de: {destino}\n")
    if not hallazgos:
        print("Sin hallazgos automáticos. Eso NO significa que el proyecto sea seguro:")
        print("seguí con la ficha de auditoría y la revisión con Claude.\n")
        return

    for severidad, codigo, descripcion, ubicacion in hallazgos:
        print(f"  {severidad:<5} {codigo:<15} {ubicacion:<40} {descripcion}")

    resumen = {s: sum(1 for h in hallazgos if h[0] == s) for s in orden}
    print(f"\nTotal: {len(hallazgos)}  ·  ALTA {resumen['ALTA']}  ·  MEDIA {resumen['MEDIA']}  ·  BAJA {resumen['BAJA']}")
    print("\nPróximo paso: anotá cada hallazgo en la ficha como HECHO (lo viste en el")
    print("archivo) o como PISTA (hay que verificar). No borres ni cambies nada en un")
    print("sistema en uso sin autorización: primero se corrige en una copia de prueba.\n")


if __name__ == "__main__":
    main()
