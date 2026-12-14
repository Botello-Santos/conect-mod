"""Genera los paquetes de CONECT Mod (estudiantes) a partir de src/.

    python build.py

La versión se lee de `const VERSION = '...'` en src/conect-mod.js.

Salida:
    ANDROID Y CHROME/conect-mod-estudiantes-chrome.zip
    FIREFOX/conect-mod-estudiantes-firefox.zip
    SAFARI/conect-mod.user.js
"""
import json
import pathlib
import re
import zipfile

RAIZ = pathlib.Path(__file__).resolve().parent
SRC = RAIZ / "src"
CODIGO = (SRC / "conect-mod.js").read_text(encoding="utf-8")
VERSION = re.search(r"const VERSION = '([\d.]+)'", CODIGO).group(1)


def manifest(nombre):
    m = json.loads((SRC / nombre).read_text(encoding="utf-8"))
    m["version"] = VERSION
    return m


def empaquetar(destino, man):
    destino.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(man, ensure_ascii=False, indent=2))
        z.write(SRC / "conect-mod.js", "conect-mod.js")
        z.write(SRC / "lib" / "bootstrap.bundle.min.js", "lib/bootstrap.bundle.min.js")
        for icono in sorted((SRC / "iconos").glob("*.png")):
            z.write(icono, f"iconos/{icono.name}")
    print("OK", destino.relative_to(RAIZ), VERSION)


def main():
    empaquetar(RAIZ / "ANDROID Y CHROME" / "conect-mod-estudiantes-chrome.zip", manifest("manifest.chrome.json"))
    empaquetar(RAIZ / "FIREFOX" / "conect-mod-estudiantes-firefox.zip", manifest("manifest.firefox.json"))
    cabecera = (SRC / "userscript-header.txt").read_text(encoding="utf-8")
    cabecera = re.sub(r"(// @version\s+)[\d.]+", lambda m: m.group(1) + VERSION, cabecera)
    safari = RAIZ / "SAFARI" / "conect-mod.user.js"
    safari.write_text(cabecera.rstrip("\n") + "\n\n" + CODIGO, encoding="utf-8")
    print("OK", safari.relative_to(RAIZ), VERSION)


if __name__ == "__main__":
    main()
