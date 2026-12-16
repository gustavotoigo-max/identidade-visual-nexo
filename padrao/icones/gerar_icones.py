"""Gera o ícone de cada software nas duas marcas: SVG, PNG (16 a 256) e .ico do Windows.

    python gerar_icones.py            (precisa de PyQt5 e Pillow)

Mesmo glifo nas duas marcas (o software é reconhecível), moldura da marca em volta:
- Nexotool: contêiner navy #0B1733, raio 14 (grade 64), glifo em degradê azul→ciano e o nó ciano do símbolo.
- Datarestore: contêiner em degradê 120° #03235C→#0662E6, raio 16, glifo branco e os "cantos de mira" #00AEF6.
"""
import io
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TAMANHOS = (16, 20, 24, 32, 40, 48, 64, 128, 256)

# Glifos na grade 64 (área útil 14..50). Só traços: ficam nítidos de 16 a 256 px.
GLIFOS = {
    # cilindro de banco + chama (Firebird)
    "banco-firebird": '<ellipse cx="28" cy="20" rx="12" ry="5"/><path d="M16 20v22c0 2.8 5.4 5 12 5"/><path d="M40 20v9"/><path d="M16 31c0 2.8 5.4 5 12 5"/>'
                      '<path d="M44 50c-5 0-8-3.2-8-7.4 0-4 3-6.1 4.4-9.6 1 2.1 2.6 3 3.6 1.4 2.6 2.5 4 5.4 4 8.2 0 4.2-3 7.4-4 7.4z"/>',
    # cilindro de banco + seta circular (restaurar)
    "banco-sql": '<ellipse cx="28" cy="20" rx="12" ry="5"/><path d="M16 20v22c0 2.8 5.4 5 12 5"/><path d="M40 20v8"/><path d="M16 31c0 2.8 5.4 5 12 5"/>'
                 '<path d="M50 42a8 8 0 1 1-2.3-5.7"/><path d="M48.6 31.5v5h-5"/>',
    # cilindro + chave de reparo
    "banco-reparo": '<ellipse cx="28" cy="20" rx="12" ry="5"/><path d="M16 20v22c0 2.8 5.4 5 12 5"/><path d="M40 20v8"/><path d="M16 31c0 2.8 5.4 5 12 5"/>'
                    '<path d="M37 49l8-8"/><path d="M45.5 33.5a5 5 0 0 0 5 6.5l-3-3 1.4-3.4 3.4-1.4 3 3a5 5 0 0 0-6.5-5"/>',
    # dois blocos de bytes lado a lado + setas ⇄
    "comparar": '<rect x="13" y="16" width="16" height="32" rx="3"/><rect x="35" y="16" width="16" height="32" rx="3"/>'
                '<path d="M18 24h6M18 30h6M18 36h3M40 24h6M40 30h3M40 36h6"/><path d="M27 42l5 4 5-4"/>',
    # quadro de filme com play
    "video": '<rect x="12" y="17" width="40" height="30" rx="4"/><path d="M12 24h40M12 40h40"/><path d="M19 17v7M27 17v7M37 17v7M45 17v7M19 40v7M27 40v7M37 40v7M45 40v7"/>'
             '<path d="M28.5 28.5v7l6-3.5z"/>',
    # nuvem com seta de envio
    "nuvem-envio": '<path d="M22 44h-3a8 8 0 0 1-1.3-15.9A11 11 0 0 1 39 24.5a9 9 0 0 1 7 17.3"/><path d="M32 50V33"/><path d="M25.5 39.5L32 33l6.5 6.5"/>',
    # dois documentos + seta rápida
    "copia": '<rect x="13" y="14" width="22" height="28" rx="3"/><path d="M41 22h5a3 3 0 0 1 3 3v22a3 3 0 0 1-3 3H27a3 3 0 0 1-3-3v-1"/>'
             '<path d="M19 24h10M19 30h10M19 36h6"/>',
    # árvore de pastas / listagem
    "listagem": '<path d="M14 18h10l3 3h9"/><path d="M19 18v26M19 30h8M19 44h8"/><rect x="28" y="25" width="22" height="10" rx="2.5"/>'
                '<rect x="28" y="39" width="22" height="10" rx="2.5"/><path d="M33 30h10M33 44h10"/>',
    # câmera de CFTV
    "camera": '<path d="M13 23l26-8 4 12-26 8z"/><path d="M43 23l7-2v10l-7-2"/><path d="M22 33l2 7h-9"/><path d="M15 36v8"/><circle cx="21" cy="25" r="1.5"/>',
}


def svg_nexotool(glifo: str, pequeno: bool = False) -> str:
    traco = "5" if pequeno else "3.6"
    no = "" if pequeno else '<circle cx="54" cy="10" r="3.2" fill="#22D3EE"/>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
            '<defs><linearGradient id="g" x1="12" y1="52" x2="52" y2="12" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#2563EB"/><stop offset="1" stop-color="#22D3EE"/></linearGradient></defs>'
            '<rect width="64" height="64" rx="14" fill="#0B1733"/>'
            f'<g fill="none" stroke="url(#g)" stroke-width="{traco}" stroke-linecap="round" stroke-linejoin="round">{glifo}</g>'
            f'{no}</svg>')


def svg_datarestore(glifo: str, pequeno: bool = False) -> str:
    traco = "5" if pequeno else "3.6"
    cantos = "" if pequeno else '<path d="M6 13V6h7M51 6h7v7M58 51v7h-7M13 58H6v-7"/>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
            '<defs><linearGradient id="f" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#03235C"/><stop offset="1" stop-color="#0662E6"/></linearGradient></defs>'
            '<rect width="64" height="64" rx="16" fill="url(#f)"/>'
            f'<g fill="none" stroke="#00AEF6" stroke-width="2.4" stroke-linecap="round">{cantos}</g>'
            f'<g fill="none" stroke="#FFFFFF" stroke-width="{traco}" stroke-linecap="round" stroke-linejoin="round">{glifo}</g></svg>')


def renderizar(svg: str, tam: int):
    from PyQt5 import QtCore, QtGui, QtSvg
    from PIL import Image

    r = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode()))
    img = QtGui.QImage(tam, tam, QtGui.QImage.Format_ARGB32)
    img.fill(0)
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    r.render(p, QtCore.QRectF(0, 0, tam, tam))
    p.end()
    buf = QtCore.QBuffer()
    buf.open(QtCore.QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return Image.open(io.BytesIO(bytes(buf.data()))).convert("RGBA")


def main() -> int:
    from PyQt5 import QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)  # noqa: F841
    programas = json.loads((AQUI.parent / "programas.json").read_text(encoding="utf-8"))["programas"]
    for prog in programas:
        glifo = GLIFOS[prog["glifo"]]
        for marca, fazer in (("nexotool", svg_nexotool), ("datarestore", svg_datarestore)):
            pasta = AQUI / prog["id"]
            pasta.mkdir(parents=True, exist_ok=True)
            svg = fazer(glifo)
            (pasta / f"{marca}.svg").write_text(svg, encoding="utf-8")
            # até 24 px: traço mais grosso e sem os detalhes da moldura, para continuar legível
            imagens = {t: renderizar(fazer(glifo, pequeno=t <= 24), t) for t in TAMANHOS}
            imagens[256].save(pasta / f"{marca}-256.png")
            imagens[256].save(pasta / f"{marca}.ico", sizes=[(t, t) for t in TAMANHOS],
                              append_images=[imagens[t] for t in TAMANHOS if t != 256])
    print(f"{len(programas)} programas x 2 marcas gerados em {AQUI}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
