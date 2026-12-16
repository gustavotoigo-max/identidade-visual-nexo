"""Gera os arquivos SVG da marca Nexotool (símbolo, logotipo e assinaturas).

O logotipo é convertido em curvas a partir da fonte Inter Display SemiBold, de modo que
os SVG não dependem de nenhuma fonte instalada. Uso:

    python scripts/gerar_marca.py [caminho/InterDisplay-SemiBold.otf]
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "marca" / "svg"
FONTE = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"

NAVY, AZUL, CIANO, BRANCO = "#0B1733", "#2563EB", "#22D3EE", "#FFFFFF"
TRACKING = -0.015  # em

# ---------------------------------------------------------------- símbolo
# Grade de 64 × 64. O "N" é um caminho único que liga dois nós: o ponto de partida
# (azul, embaixo à esquerda) e o de chegada (ciano, em cima à direita). Ideia: nexo = ligação.
N_PATH = "M20 44V20L44 44V20"


def simbolo(x=0, y=0, s=1.0, variante="cor", uid="a"):
    """Retorna (defs, corpo) do símbolo em 64×64 escalado por s, na posição x, y."""
    t = f'transform="translate({x:g} {y:g}) scale({s:g})"'
    if variante == "cor":
        defs = (f'<linearGradient id="g{uid}" x1="20" y1="44" x2="44" y2="20" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{AZUL}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>')
        corpo = (f'<g {t}><rect width="64" height="64" rx="14" fill="{NAVY}"/>'
                 f'<path d="{N_PATH}" fill="none" stroke="url(#g{uid})" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<circle cx="20" cy="44" r="5.5" fill="{AZUL}"/><circle cx="44" cy="20" r="5.5" fill="{CIANO}"/></g>')
        return defs, corpo
    if variante == "negativo":  # sobre fundo navy: contêiner com borda sutil
        defs = (f'<linearGradient id="g{uid}" x1="20" y1="44" x2="44" y2="20" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>')
        corpo = (f'<g {t}><rect x=".75" y=".75" width="62.5" height="62.5" rx="13.25" fill="#132447" stroke="#1E3260" stroke-width="1.5"/>'
                 f'<path d="{N_PATH}" fill="none" stroke="url(#g{uid})" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<circle cx="20" cy="44" r="5.5" fill="#3B82F6"/><circle cx="44" cy="20" r="5.5" fill="{CIANO}"/></g>')
        return defs, corpo
    cor = NAVY if variante == "mono-escuro" else BRANCO
    furo = BRANCO if variante == "mono-escuro" else NAVY
    # Monocromático: contêiner sólido e "N" vazado (máscara), funciona em qualquer fundo.
    defs = (f'<mask id="m{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
            f'<rect width="64" height="64" fill="#fff"/>'
            f'<path d="{N_PATH}" fill="none" stroke="#000" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="20" cy="44" r="5.5"/><circle cx="44" cy="20" r="5.5"/></mask>')
    corpo = f'<g {t}><rect width="64" height="64" rx="14" fill="{cor}" mask="url(#m{uid})"/></g>'
    _ = furo
    return defs, corpo


# ---------------------------------------------------------------- logotipo
_font = TTFont(FONTE)
_gs = _font.getGlyphSet()
_cmap = _font.getBestCmap()
UPM = _font["head"].unitsPerEm
ASC_L = 1490  # altura do "l" em unidades da fonte


def palavra(texto, x, base, tam):
    """Caminho SVG do texto, com baseline em `base` e corpo `tam` px. Retorna (d, largura)."""
    esc = tam / UPM
    pen = SVGPathPen(_gs)
    cursor = 0.0
    for i, ch in enumerate(texto):
        nome = _cmap[ord(ch)]
        tp = TransformPen(pen, (esc, 0, 0, -esc, x + cursor * esc, base))
        _gs[nome].draw(tp)
        cursor += _gs[nome].width + (TRACKING * UPM if i < len(texto) - 1 else 0)
    return pen.getCommands(), cursor * esc


def logotipo(x, base, tam, cor_nexo, cor_tool):
    d1, w1 = palavra("nexo", x, base, tam)
    d2, w2 = palavra("tool", x + w1 + TRACKING * tam, base, tam)
    corpo = f'<path fill="{cor_nexo}" d="{d1}"/><path fill="{cor_tool}" d="{d2}"/>'
    return corpo, w1 + TRACKING * tam + w2


CORES_TEXTO = {
    "cor": (NAVY, AZUL),
    "negativo": (BRANCO, CIANO),
    "mono-escuro": (NAVY, NAVY),
    "mono-claro": (BRANCO, BRANCO),
}


def svg(w, h, defs, corpo, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{titulo}">'
            f'<title>{titulo}</title><defs>{defs}</defs>{corpo}</svg>\n')


def salvar(nome, conteudo):
    (SAIDA / nome).write_text(conteudo, encoding="utf-8")
    print("ok", nome)


def gerar():
    SAIDA.mkdir(parents=True, exist_ok=True)
    tam = 40  # corpo do logotipo ao lado de um símbolo de 64
    alt_l = ASC_L / UPM * tam
    for v, (c1, c2) in CORES_TEXTO.items():
        # símbolo
        d, c = simbolo(variante=v, uid="s")
        salvar(f"nexotool-simbolo-{v}.svg", svg(64, 64, d, c, "Nexotool"))
        # horizontal: símbolo + 16 + logotipo, texto centralizado na altura do símbolo
        base = 32 + alt_l / 2
        corpo_txt, wt = logotipo(64 + 16, base, tam, c1, c2)
        d, c = simbolo(variante=v, uid="h")
        salvar(f"nexotool-horizontal-{v}.svg", svg(64 + 16 + wt, 64, d, c + corpo_txt, "Nexotool"))
        # vertical: símbolo centralizado sobre o logotipo
        tv = 34
        alt_v = ASC_L / UPM * tv
        _, wv = logotipo(0, 0, tv, c1, c2)
        largura = max(wv, 64)
        d, c = simbolo(x=(largura - 64) / 2, y=0, variante=v, uid="v")
        corpo_txt, _ = logotipo((largura - wv) / 2, 64 + 14 + alt_v, tv, c1, c2)
        salvar(f"nexotool-vertical-{v}.svg", svg(largura, 64 + 14 + alt_v + 2, d, c + corpo_txt, "Nexotool"))
        # só o logotipo
        corpo_txt, wt = logotipo(0, alt_l, tam, c1, c2)
        salvar(f"nexotool-logotipo-{v}.svg", svg(wt, alt_l + 1, "", corpo_txt, "Nexotool"))

    # favicon: símbolo sem cantos internos, traço mais grosso para 16 px
    fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs>'
           f'<linearGradient id="g" x1="18" y1="46" x2="46" y2="18" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="{CIANO}"/></linearGradient></defs>'
           f'<rect width="64" height="64" rx="14" fill="{NAVY}"/>'
           f'<path d="M18 46V18L46 46V18" fill="none" stroke="url(#g)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
    (RAIZ / "marca" / "favicon" / "favicon.svg").write_text(fav, encoding="utf-8")
    print("ok favicon.svg")


def assinatura_produto(produto, variante="cor"):
    """Assinatura de produto: símbolo + nexotool + divisória + nome do produto (Inter Display Regular)."""
    c1, c2 = CORES_TEXTO[variante]
    tam = 40
    alt_l = ASC_L / UPM * tam
    base = 32 + alt_l / 2
    corpo_txt, wt = logotipo(80, base, tam, c1, c2)
    x_div = 80 + wt + 18
    claro = variante in ("cor", "mono-escuro")
    cor_div = "#CBD5E1" if claro else "#33456A"
    cor_prod = "#475569" if claro else "#A9B5C9"
    reg = TTFont(FONTE.replace("SemiBold", "Regular"))
    global _gs, _cmap
    gs_old, cmap_old = _gs, _cmap
    _gs, _cmap = reg.getGlyphSet(), reg.getBestCmap()
    dprod, wp = palavra(produto, x_div + 18, base, tam)
    _gs, _cmap = gs_old, cmap_old
    d, c = simbolo(variante=variante, uid="p")
    corpo = (c + corpo_txt + f'<rect x="{x_div:.2f}" y="14" width="2" height="36" rx="1" fill="{cor_div}"/>'
             f'<path fill="{cor_prod}" d="{dprod}"/>')
    slug = produto.lower().replace(" ", "-")
    salvar(f"produto-{slug}-{variante}.svg", svg(x_div + 18 + wp, 64, d, corpo, f"Nexotool {produto}"))


if __name__ == "__main__":
    gerar()
    for v in ("cor", "negativo"):
        assinatura_produto("DWG Cleaner", v)
