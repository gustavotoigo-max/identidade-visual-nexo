"""Gera os elementos gráficos e as peças de aplicação da marca (SVG).
Depende de marca/svg (rode antes scripts/gerar_marca.py). Uso: python scripts/gerar_aplicacoes.py"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MARCA = RAIZ / "marca" / "svg"
APL = RAIZ / "aplicacoes"
ELEM = RAIZ / "marca" / "elementos"
NAVY, NAVY2, NAVY3, AZUL, CIANO = "#0B1733", "#132447", "#1E3260", "#2563EB", "#22D3EE"
FONTE = "'Inter Display', Inter, 'Segoe UI Variable Display', 'Segoe UI', Arial, sans-serif"
FONTE_TXT = "Inter, 'Segoe UI Variable Text', 'Segoe UI', Arial, sans-serif"


def emb(nome, x, y, h=None, w=None, sufixo=""):
    """Insere um SVG da marca dentro de outro, na posição e altura (ou largura) dadas."""
    s = (MARCA / nome).read_text(encoding="utf-8")
    vw, vh = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    if h is None:
        h = w * vh / vw
    w = h * vw / vh
    s = re.sub(r'<svg [^>]*?viewBox="([^"]+)"[^>]*>', rf'<svg x="{x:g}" y="{y:g}" width="{w:.2f}" height="{h:.2f}" viewBox="\1">', s, count=1)
    s = re.sub(r'<title>.*?</title>', "", s)
    s = re.sub(r'id="(\w+)"', rf'id="\1{sufixo}"', s)
    s = re.sub(r'url\(#(\w+)\)', rf'url(#\1{sufixo})', s)
    return s.strip(), w


def padrao_nos(id_="nos", passo=40, cor_ponto=NAVY3, opac_linha=0.35):
    """Padrão de rede (elemento gráfico de apoio): pontos em grade de 40 com algumas ligações."""
    p = passo
    linhas = [(0.5, 2.5, 0.5, 1.5), (0.5, 1.5, 1.5, 2.5), (1.5, 2.5, 1.5, 1.5), (2.5, 0.5, 3.5, 0.5), (3.5, 0.5, 3.5, 1.5), (2.5, 3.5, 3.5, 2.5)]
    pontos = "".join(f'<circle cx="{(i + .5) * p:g}" cy="{(j + .5) * p:g}" r="1.6" fill="{cor_ponto}"/>' for i in range(4) for j in range(4))
    lig = "".join(f'<line x1="{a * p:g}" y1="{b * p:g}" x2="{c * p:g}" y2="{d * p:g}" stroke="url(#{id_}g)" stroke-width="1.5" stroke-linecap="round" opacity="{opac_linha}"/>' for a, b, c, d in linhas)
    nos = "".join(f'<circle cx="{a * p:g}" cy="{b * p:g}" r="3" fill="{c}" opacity=".7"/>' for a, b, c in [(0.5, 2.5, AZUL), (1.5, 1.5, CIANO), (2.5, 0.5, AZUL), (3.5, 1.5, CIANO), (2.5, 3.5, AZUL)])
    return (f'<linearGradient id="{id_}g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{AZUL}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>'
            f'<pattern id="{id_}" width="{4 * p}" height="{4 * p}" patternUnits="userSpaceOnUse">{lig}{pontos}{nos}</pattern>')


def supergrafico(cx, cy, tam, opac=0.22, id_="sg"):
    """O "N" do símbolo ampliado, como grafismo de fundo (sem o contêiner)."""
    k = tam / 24
    d = (f'<linearGradient id="{id_}" x1="{cx - 12*k:g}" y1="{cy + 12*k:g}" x2="{cx + 12*k:g}" y2="{cy - 12*k:g}" gradientUnits="userSpaceOnUse">'
         f'<stop offset="0" stop-color="{AZUL}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>')
    c = (f'<g opacity="{opac}"><path d="M{cx - 12*k:g} {cy + 12*k:g}V{cy - 12*k:g}L{cx + 12*k:g} {cy + 12*k:g}V{cy - 12*k:g}" fill="none" stroke="url(#{id_})" '
         f'stroke-width="{6*k:g}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<circle cx="{cx - 12*k:g}" cy="{cy + 12*k:g}" r="{5.5*k:g}" fill="{AZUL}"/><circle cx="{cx + 12*k:g}" cy="{cy - 12*k:g}" r="{5.5*k:g}" fill="{CIANO}"/></g>')
    return d, c


def grad(id_):
    return f'<linearGradient id="{id_}" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{AZUL}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>'


def salvar(pasta, nome, w, h, defs, corpo, unidade=""):
    pasta.mkdir(parents=True, exist_ok=True)
    tam = f'width="{w}{unidade}" height="{h}{unidade}"' if unidade else f'width="{w}" height="{h}"'
    vb = (w * 10, h * 10) if unidade == "mm" else (w, h)
    (pasta / nome).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" {tam} viewBox="0 0 {vb[0]:g} {vb[1]:g}"><defs>{defs}</defs>{corpo}</svg>\n', encoding="utf-8")
    print("ok", nome)


def elementos():
    salvar(ELEM, "padrao-rede-navy.svg", 640, 640, padrao_nos(), f'<rect width="640" height="640" fill="{NAVY}"/><rect width="640" height="640" fill="url(#nos)"/>')
    salvar(ELEM, "padrao-rede-claro.svg", 640, 640, padrao_nos(cor_ponto="#CBD5E1", opac_linha=.5), '<rect width="640" height="640" fill="#F4F6FA"/><rect width="640" height="640" fill="url(#nos)"/>')
    salvar(ELEM, "linha-degrade.svg", 1200, 4, grad("l"), '<rect width="1200" height="4" fill="url(#l)"/>')


def cartao():
    # 90 × 50 mm; unidades internas em décimos de milímetro (900 × 500)
    logo, w = emb("nexotool-horizontal-negativo.svg", 0, 0, h=110)
    logo, _ = emb("nexotool-horizontal-negativo.svg", (900 - w) / 2, 195, h=110)
    frente = (f'<rect width="900" height="500" fill="{NAVY}"/><rect width="900" height="500" fill="url(#nos)" opacity=".8"/>'
              f'{logo}<rect y="488" width="900" height="12" fill="url(#l)"/>')
    salvar(APL / "cartao-de-visita", "frente.svg", 90, 50, padrao_nos(passo=50) + grad("l"), frente, "mm")
    simb, _ = emb("nexotool-simbolo-cor.svg", 780, 50, h=70)
    t = lambda y, txt, tam, cor, peso=400, fam=FONTE_TXT: f'<text x="60" y="{y}" font-family="{fam}" font-size="{tam}" font-weight="{peso}" fill="{cor}">{txt}</text>'
    verso = (f'<rect width="900" height="500" fill="#FFFFFF"/><rect width="10" height="500" fill="url(#lv)"/>{simb}'
             + t(118, "Nome Sobrenome", 46, NAVY, 600, FONTE) + t(166, "Cargo · Área", 28, "#475569")
             + f'<rect x="60" y="214" width="60" height="4" rx="2" fill="url(#l)"/>'
             + t(300, "+55 (00) 00000-0000", 26, "#0F172A") + t(345, "nome@nexotool.com.br", 26, "#0F172A")
             + t(390, "nexotool.com.br", 26, AZUL, 600))
    defs = grad("l") + f'<linearGradient id="lv" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{AZUL}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>'
    salvar(APL / "cartao-de-visita", "verso.svg", 90, 50, defs, verso, "mm")


def digital(nome, W, H, sobrelinha, titulo, sub, escala=1.0):
    s = escala
    linhas = titulo.split("|")
    tt = "".join(f'<tspan x="{int(80*s)}" dy="{0 if i == 0 else int(64*s)}">{l}</tspan>' for i, l in enumerate(linhas))
    alt_tit = int(150 * s) + len(linhas) * int(64 * s)
    logo, _ = emb("nexotool-horizontal-negativo.svg", 80 * s, H - 80 * s - 56 * s, h=56 * s)
    sgd, sgc = supergrafico(W * 0.84, H * 0.56, min(W, H) * 0.34, 0.16)
    corpo = (f'<rect width="{W}" height="{H}" fill="{NAVY}"/><rect width="{W}" height="{H}" fill="url(#nos)" opacity=".9"/>'
             f'<rect width="{W}" height="{H}" fill="url(#fade)"/>{sgc}'
             f'<text x="{int(80*s)}" y="{int(130*s)}" font-family="{FONTE_TXT}" font-size="{int(20*s)}" font-weight="600" letter-spacing="{1.6*s:.1f}" fill="{CIANO}">{sobrelinha}</text>'
             f'<text x="{int(80*s)}" y="{int(200*s)}" font-family="{FONTE}" font-size="{int(56*s)}" font-weight="600" letter-spacing="-1" fill="#F8FAFC">{tt}</text>'
             f'<text x="{int(80*s)}" y="{alt_tit + int(70*s)}" font-family="{FONTE_TXT}" font-size="{int(24*s)}" fill="#A9B5C9">{sub}</text>'
             f'{logo}<rect y="{H - 6*s:g}" width="{W}" height="{6*s:g}" fill="url(#l)"/>')
    fade = f'<linearGradient id="fade" x1="0" x2="1"><stop offset=".35" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></linearGradient>'
    salvar(APL / "digital", nome, W, H, padrao_nos() + grad("l") + fade + sgd, corpo)


def capa_linkedin():
    W, H = 1584, 396
    logo, _ = emb("nexotool-horizontal-negativo.svg", 1584 - 80 - 300, H / 2 - 41, h=82)
    corpo = (f'<rect width="{W}" height="{H}" fill="{NAVY}"/><rect width="{W}" height="{H}" fill="url(#nos)"/>'
             f'<rect width="{W}" height="{H}" fill="url(#fade)"/>{logo}'
             f'<text x="{W - 80}" y="{H / 2 + 80}" text-anchor="end" font-family="{FONTE_TXT}" font-size="22" fill="#A9B5C9">Ferramentas que conectam o seu trabalho.</text>'
             f'<rect y="{H - 6}" width="{W}" height="6" fill="url(#l)"/>')
    fade = f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}" stop-opacity="0"/><stop offset=".6" stop-color="{NAVY}"/></linearGradient>'
    salvar(APL / "digital", "capa-linkedin-1584x396.svg", W, H, padrao_nos() + grad("l") + fade, corpo)


if __name__ == "__main__":
    elementos()
    cartao()
    digital("post-quadrado-1080.svg", 1080, 1080, "NOVA VERSÃO", "DWG Cleaner 2.0|limpa pastas inteiras|em minutos.", "Análise, reparo e relatório em uma só tela.", 1.6)
    digital("post-vertical-1080x1350.svg", 1080, 1350, "DICA NEXOTOOL", "Verifique os bancos|antes de abrir|o projeto.", "Evita arquivos corrompidos e retrabalho.", 1.6)
    digital("og-imagem-1200x630.svg", 1200, 630, "NEXOTOOL", "Ferramentas que|conectam o seu trabalho.", "Software para engenharia e projetos.", 1.15)
    capa_linkedin()
