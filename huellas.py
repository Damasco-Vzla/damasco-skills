#!/usr/bin/env python3
"""Huellas y manifiesto de una versión publicada de las skills.

Uso, desde la raíz del repositorio con el tag ya descargado:
    python3 huellas.py vX.Y.Z [--zips CARPETA] > huellas.json

Comprueba que:
  1. El tag apunta al commit que se ha sacado (HEAD).
  2. Todos los manifiestos llevan la versión del tag.
  3. Cada fichero de dacuotas/skills es un blob normal y de tamaño razonable.
  4. Con --zips, cada zip publicado contiene exactamente los ficheros de su
     skill en ese commit (sin agents/, como hace empaquetar.sh), byte a byte.

Imprime el manifiesto: sha256 de cada fichero de dacuotas/skills, con la ruta
relativa a esa carpeta, y sha256_manifiesto, el sha256 del JSON ordenado de
esas huellas. Es el mismo cálculo que hace el servicio que incrusta las guías,
así que los dos lados se pueden comparar sin confiar el uno en el otro.

No usa red ni escribe ficheros. Un fallo sólo muestra una etiqueta, nunca el
contenido de una guía.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

REPO = "https://github.com/Damasco-Vzla/damasco-skills"
PREFIJO = "dacuotas/skills/"
MAX_BYTES = 1_000_000
VERSION_RE = r"v[0-9]+\.[0-9]+\.[0-9]+(?:-rc(?:\.[0-9]+)?)?"
# Ficheros que declaran la versión del complemento, con la ruta de cada campo.
MANIFIESTOS = {
    "dacuotas/plugin.json": [("version",)],
    "dacuotas/.claude-plugin/plugin.json": [("version",)],
    "dacuotas/.cursor-plugin/plugin.json": [("version",)],
    ".claude-plugin/marketplace.json": [("plugins", 0, "version")],
    ".cursor-plugin/marketplace.json": [("metadata", "version")],
}


class Fallo(ValueError):
    """Error con sólo una etiqueta de control."""


def exigir(prueba: bool, mensaje: str) -> None:
    if not prueba:
        raise Fallo(mensaje)


def git(*args: str) -> bytes:
    return subprocess.run(["git", "--no-replace-objects", *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30).stdout


def campo(dato, ruta):
    for paso in ruta:
        dato = dato[paso]
    return dato


def leer(tag: str) -> tuple[str, dict[str, bytes]]:
    exigir(bool(re.fullmatch(VERSION_RE, tag)), "Versión inválida")
    commit = git("rev-parse", "--verify", "refs/tags/" + tag + "^{commit}").decode().strip()
    exigir(commit == git("rev-parse", "HEAD").decode().strip(), "El tag no es el commit sacado")
    for ruta, campos in MANIFIESTOS.items():
        datos = json.loads(git("show", commit + ":" + ruta))
        for c in campos:
            exigir(campo(datos, c) == tag[1:], "Versión distinta en " + ruta)
    archivos: dict[str, bytes] = {}
    for linea in git("ls-tree", "-rlz", commit, "--", PREFIJO).split(b"\0"):
        if not linea:
            continue
        cabecera, ruta = linea.decode().split("\t", 1)
        modo, tipo, oid, tam = cabecera.split()
        exigir(modo == "100644" and tipo == "blob" and 0 < int(tam) <= MAX_BYTES, "Objeto inesperado")
        archivos[ruta.removeprefix(PREFIJO)] = git("cat-file", "blob", oid)
    exigir(bool(archivos), "No hay skills")
    return commit, archivos


def comprobar_zips(carpeta: Path, archivos: dict[str, bytes]) -> int:
    temas = sorted({n.split("/", 1)[0] for n in archivos})
    exigir(sorted(p.stem for p in carpeta.glob("*.zip")) == temas, "Zips distintos de las skills")
    for tema in temas:
        esperado = {n: b for n, b in archivos.items()
                    if n.startswith(tema + "/") and not n.startswith(tema + "/agents/")}
        with zipfile.ZipFile(carpeta / (tema + ".zip")) as z:
            dentro = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
        exigir(dentro == esperado, "El zip de una skill no coincide con el tag")
    return len(temas)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tag")
    p.add_argument("--zips", type=Path, help="Carpeta con los zips descargados de la Release")
    a = p.parse_args()
    try:
        commit, archivos = leer(a.tag)
        zips = comprobar_zips(a.zips, archivos) if a.zips else 0
    except (ValueError, KeyError, IndexError, TypeError, OSError,
            zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        raise SystemExit("Fallo: " + (str(exc) if isinstance(exc, Fallo) else type(exc).__name__)) from None
    huellas = {n: hashlib.sha256(b).hexdigest() for n, b in sorted(archivos.items())}
    json.dump({
        "repositorio": REPO, "tag": a.tag, "commit": commit,
        "guias": sorted({n.split("/", 1)[0] for n in archivos}),
        "archivos": huellas,
        "sha256_manifiesto": hashlib.sha256(json.dumps(huellas, sort_keys=True).encode()).hexdigest(),
        "zips_comprobados": zips,
    }, sys.stdout, indent=2, sort_keys=True)
    print()


if __name__ == "__main__":
    main()

def canario_rojo(:
