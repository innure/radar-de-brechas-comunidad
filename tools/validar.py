"""Revisión local de propuestas públicas. No consulta los enlaces ni ejecuta aportaciones."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import urlsplit

RUTA = re.compile(r"(avisos|mejoras)/[a-z][a-z0-9-]{1,60}\.json")
MAX_BYTES = 8192
# Mismos campos y límites de la propuesta descargable del portal.
AVISO = {"version", "entidad", "caso", "url", "comentario"}
MEJORA = {"version", "titulo", "problema", "propuesta"}
SENSIBLE = re.compile(
    r"[@<>\\]|(?:\d[\s()+.-]*){7}|\b[xyz]?\d{7,8}[a-z]\b|"
    r"\b[a-z]{2}\d{2}(?:\s*\d){10,}|\b(?:calle|avenida|domicilio en)\b|"
    r"https?://|www\.|[a-z0-9_-]{32,}", re.I
)


def exigir(condicion):
    if not condicion:
        raise ValueError


def unico(pares):
    objeto = dict(pares)
    exigir(len(objeto) == len(pares))
    return objeto


def texto(valor, minimo, maximo):
    exigir(type(valor) is str and minimo <= len(valor) <= maximo)
    exigir(valor == valor.strip() and valor.isprintable())
    exigir(not SENSIBLE.search(unicodedata.normalize("NFKC", valor)))


def fuente(url):
    exigir(type(url) is str and len(url) <= 300)
    exigir(re.fullmatch(r"https://[a-z0-9.-]+/[a-zA-Z0-9._/-]+", url))
    partes = urlsplit(url)
    host = partes.hostname
    exigir(re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", host))
    exigir(not host.endswith((".local", ".internal", ".localhost")))
    exigir(not re.search(r"(?:^|\.)(?:x\.com|twitter\.com|t\.co|bit\.ly|tinyurl\.com|onion)$", host))
    exigir(".." not in url and "//" not in partes.path and partes.path.strip("/"))
    exigir(not re.search(r"/(?:reset|login|token|private)(?:/|$)", partes.path, re.I))
    ruta = re.sub(r"\b(?:[0-3]\d-[01]\d-20\d\d|20\d\d-[01]\d-[0-3]\d)\b", "fecha", partes.path)
    exigir(not SENSIBLE.search(host + ruta.replace("-", " ")))
    return url.rstrip("/").lower()


def validar(ruta, contenido):
    ruta_ok = RUTA.fullmatch(ruta)
    exigir(ruta_ok and 0 < len(contenido) <= MAX_BYTES)
    exigir(not SENSIBLE.search(ruta.replace("-", " ")))
    item = json.loads(contenido.decode("utf-8"), object_pairs_hook=unico)
    exigir(type(item) is dict and type(item.get("version")) is int and item["version"] == 1)
    if ruta_ok[1] == "avisos":
        exigir(set(item) == AVISO)
        texto(item["entidad"], 2, 85)
        texto(item["comentario"], 0, 380)
        texto(item["caso"], 0, 56)
        exigir(not item["caso"] or re.fullmatch(r"[a-z][a-z0-9-]{1,55}", item["caso"]))
        return ("aviso", item["caso"], fuente(item["url"]))
    exigir(set(item) == MEJORA)
    texto(item["titulo"], 5, 85)
    texto(item["problema"], 10, 380)
    texto(item["propuesta"], 10, 380)
    return ("mejora", item["titulo"].casefold())


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL, timeout=20)


def revisar(base, candidato):
    exigir(all(re.fullmatch("[a-f0-9]{40}", sha) for sha in (base, candidato)))
    # El árbol de la PR se lee como objetos Git. Nunca se extrae su contenido.
    filas = git("diff-tree", "-r", "--raw", "--no-abbrev", "--no-renames", "-z", base, candidato).split(b"\0")
    exigir(3 <= len(filas) <= 11 and filas[-1] == b"")
    vistos = set()
    for cabecera, ruta in zip(filas[0:-1:2], filas[1:-1:2]):
        meta = re.fullmatch(rb":000000 100644 0{40} ([a-f0-9]{40}) A", cabecera)
        exigir(meta and RUTA.fullmatch(ruta.decode("ascii")))
        oid = meta[1].decode("ascii")
        exigir(int(git("cat-file", "-s", oid)) <= MAX_BYTES)
        clave = validar(ruta.decode("ascii"), git("cat-file", "blob", oid))
        exigir(clave not in vistos)
        vistos.add(clave)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pr", nargs=2)
    parser.add_argument("archivo", nargs="?")
    args = parser.parse_args()
    try:
        if args.pr and not args.archivo:
            revisar(*args.pr)
        else:
            exigir(args.archivo and not args.pr)
            p = Path(args.archivo)
            exigir(RUTA.fullmatch(args.archivo) and not p.is_symlink() and not p.parent.is_symlink())
            exigir(p.is_file() and p.stat().st_size <= MAX_BYTES)
            validar(args.archivo, p.read_bytes())
    except (ValueError, RecursionError, OSError, subprocess.SubprocessError):
        sys.exit("Propuesta no admitida. Comprueba el formato, los datos sensibles, la fuente y el alcance en CONTRIBUTING.md.")
    print("Formato válido. Pendiente de comprobación editorial.")
