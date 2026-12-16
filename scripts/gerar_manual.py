"""Gera manual/index.html (manual da marca) a partir dos tokens, ícones e arquivos da marca.
Uso: python scripts/gerar_manual.py"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
from gerar_tokens import contraste  # noqa: E402
from gerar_icones import ICONES  # noqa: E402

T = json.loads((RAIZ / "tokens" / "nexotool.tokens.json").read_text(encoding="utf-8"))


def svg_inline(rel):
    s = (RAIZ / rel).read_text(encoding="utf-8")
    return re.sub(r'\swidth="[\d.]+" height="[\d.]+"', "", s, count=1)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def cmyk(h):
    r, g, b = (c / 255 for c in rgb(h))
    k = 1 - max(r, g, b)
    if k >= 1:
        return (0, 0, 0, 100)
    return tuple(round(x * 100) for x in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


def amostra(nome, hexa, papel, grande=False, claro_txt=None):
    txt = claro_txt or ("#FFFFFF" if contraste("#FFFFFF", hexa) > contraste("#0F172A", hexa) else "#0F172A")
    r, g, b = rgb(hexa)
    c, m, y, k = cmyk(hexa)
    return (f'<div class="sw{" sw--g" if grande else ""}"><div class="sw__cor" style="background:{hexa};color:{txt}">'
            f'<b>{nome}</b><span>{papel}</span></div><dl><dt>HEX</dt><dd>{hexa}</dd><dt>RGB</dt><dd>{r} {g} {b}</dd>'
            f'<dt>CMYK*</dt><dd>{c} {m} {y} {k}</dd></dl></div>')


def secao(num, id_, titulo, intro, corpo):
    return (f'<section id="{id_}" class="sec"><div class="sec__cab"><span class="sec__num">{num:02d}</span>'
            f'<h2>{titulo}</h2><p class="lead">{intro}</p></div>{corpo}</section>')


def contraste_tab():
    pares = [("Texto", "#0F172A", "#FFFFFF"), ("Texto suave", "#475569", "#FFFFFF"), ("Azul", "#2563EB", "#FFFFFF"),
             ("Branco no azul", "#FFFFFF", "#2563EB"), ("Branco no navy", "#F8FAFC", "#0B1733"), ("Ciano no navy", "#22D3EE", "#0B1733"),
             ("Ciano no branco", "#22D3EE", "#FFFFFF"), ("Erro", "#DC2626", "#FFFFFF")]
    linhas = ""
    for n, a, b in pares:
        r = contraste(a, b)
        sel = "AAA" if r >= 7 else "AA" if r >= 4.5 else "Só gráfico" if r >= 3 else "Não usar"
        cls = "ok" if r >= 4.5 else "no"
        linhas += f'<div class="ct" style="background:{b};color:{a}"><b>Aa</b><span>{n}</span><em class="{cls}">{r:.1f}:1 · {sel}</em></div>'
    return f'<div class="cts">{linhas}</div>'


CSS = r"""
:root{--navy:#0B1733;--azul:#2563EB;--ciano:#22D3EE;--fundo:#F4F6FA;--borda:#E2E8F0;--texto:#0F172A;--suave:#475569;--sutil:#64748B;--grad:linear-gradient(90deg,#2563EB,#22D3EE);
--f-marca:"Inter Display",Inter,"Segoe UI Variable Display","Segoe UI",system-ui,sans-serif;--f-ui:Inter,"Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;--f-mono:"Cascadia Mono",Consolas,Menlo,monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:var(--f-ui);color:var(--texto);background:#fff;font-size:15px;line-height:1.6}
a{color:var(--azul);text-decoration:none}a:hover{text-decoration:underline}
h1,h2,h3{font-family:var(--f-marca);font-weight:600;letter-spacing:-.02em;margin:0;color:var(--navy)}
.lateral{position:fixed;inset:0 auto 0 0;width:248px;background:var(--navy);color:#94A3B8;padding:28px 0;overflow:auto}
.lateral img{height:34px;margin:0 24px 28px}.lateral a{display:flex;gap:12px;padding:7px 24px;color:#CBD5E1;font-size:13.5px}
.lateral a span{color:#4E6390;font-variant-numeric:tabular-nums;width:18px}.lateral a:hover{background:#132447;text-decoration:none;color:#fff}
.lateral .ver{margin:28px 24px 0;font-size:12px;color:#64748B}
main{margin-left:248px}
.capa{min-height:min(88vh,680px);background:linear-gradient(90deg,#0B1733 45%,rgba(11,23,51,.55)),url(../marca/elementos/padrao-rede-navy.svg) right/520px,#0B1733;color:#F8FAFC;padding:96px 88px;display:flex;flex-direction:column;justify-content:space-between;position:relative}
.capa::after{content:"";position:absolute;left:0;right:0;bottom:0;height:6px;background:var(--grad)}
.capa h1{color:#fff;font-size:64px;line-height:1.04;max-width:760px}.capa .sobre{color:var(--ciano)}
.capa p{color:#A9B5C9;font-size:20px;max-width:620px}.capa img{height:56px}
.sobre{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--azul);margin-bottom:14px}
.sec{padding:88px;border-bottom:1px solid var(--borda)}.sec:nth-child(even){background:var(--fundo)}
.sec__cab{max-width:760px;margin-bottom:40px}.sec__num{font-family:var(--f-marca);font-weight:600;font-size:15px;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.sec h2{font-size:40px;line-height:1.1;margin:6px 0 14px}.lead{font-size:18px;color:var(--suave);margin:0}
h3{font-size:21px;margin:44px 0 14px;letter-spacing:-.01em}p{max-width:760px}
.grade{display:grid;gap:20px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}.g4{grid-template-columns:repeat(4,1fr)}
.cx{border:1px solid var(--borda);border-radius:12px;background:#fff;padding:28px;position:relative}
.cx--navy{background:var(--navy);border-color:var(--navy)}.cx--azul{background:var(--azul);border-color:var(--azul)}.cx--fundo{background:var(--fundo)}
.cx--logo{display:grid;place-items:center;min-height:200px}.cx--logo img{max-width:80%;max-height:90px}
.leg{font-size:12.5px;color:var(--sutil);margin-top:10px}.leg b{color:var(--texto);font-weight:600}
.valores{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}.valores div{border-top:3px solid;border-image:var(--grad) 1;padding-top:14px}
.valores b{font-family:var(--f-marca);font-size:19px;display:block;color:var(--navy);margin-bottom:6px}.valores p{margin:0;color:var(--suave);font-size:14px}
.constr{position:relative;width:320px;height:320px;background:#fff;border:1px solid var(--borda);border-radius:12px;overflow:hidden}
.constr svg{position:absolute;inset:0;width:100%;height:100%}
.protecao{display:inline-block;padding:34px;border:1px dashed #94A3B8;background:repeating-linear-gradient(45deg,#EFF6FF 0 6px,#fff 6px 12px);border-radius:4px}
.protecao div{background:#fff;padding:0}.protecao img{display:block;height:64px}
.erro{position:relative;overflow:hidden}.erro::before,.erro::after{content:"";position:absolute;top:14px;right:14px;width:22px;height:22px;border-radius:50%;background:#DC2626}
.erro::after{background:none;width:22px;height:22px;display:grid;place-items:center;color:#fff;content:"✕";font-size:12px;font-weight:600;border-radius:50%;text-align:center;line-height:22px}
.sws{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px}
.sw{border:1px solid var(--borda);border-radius:12px;overflow:hidden;background:#fff}.sw__cor{height:120px;padding:16px;display:flex;flex-direction:column;justify-content:flex-end}
.sw--g .sw__cor{height:180px}.sw__cor b{font-family:var(--f-marca);font-weight:600;font-size:17px}.sw__cor span{font-size:12.5px;opacity:.85}
.sw dl{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;margin:0;padding:12px 16px;font-size:12.5px}.sw dt{color:var(--sutil);font-weight:600;font-size:11px;padding-top:2px}.sw dd{margin:0;font-family:var(--f-mono);font-size:12px}
.prop{display:flex;height:64px;border-radius:12px;overflow:hidden;margin-top:8px}.prop div{display:grid;place-items:center;font-size:12.5px;font-weight:600}
.cts{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.ct{border:1px solid var(--borda);border-radius:10px;padding:16px}.ct b{font-family:var(--f-marca);font-size:30px;display:block;line-height:1.1}
.ct span{font-size:13px;display:block}.ct em{font-style:normal;font-size:11.5px;font-weight:600;display:inline-block;margin-top:8px;padding:2px 8px;border-radius:14px;background:#DCFCE7;color:#166534}.ct em.no{background:#FEE2E2;color:#991B1B}
.fonte{display:grid;grid-template-columns:1fr 2fr;gap:28px;align-items:center;border:1px solid var(--borda);border-radius:12px;background:#fff;padding:32px;margin-bottom:16px}
.fonte .aa{font-size:96px;line-height:1;color:var(--navy)}.fonte h4{margin:0 0 4px;font-size:16px;font-weight:600}.fonte p{margin:0;color:var(--suave);font-size:14px}
.fonte .alf{font-size:20px;margin-top:12px;color:var(--texto);word-break:break-all}
.escala{border:1px solid var(--borda);border-radius:12px;background:#fff}.escala div{display:grid;grid-template-columns:150px 1fr;align-items:baseline;gap:20px;padding:14px 24px;border-bottom:1px solid var(--borda)}
.escala div:last-child{border:0}.escala code{font-family:var(--f-mono);font-size:12px;color:var(--sutil)}
.icones{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:12px}.icones div{border:1px solid var(--borda);border-radius:10px;background:#fff;padding:18px 8px 10px;text-align:center;font-size:11.5px;color:var(--sutil)}
.icones svg{width:28px;height:28px;color:var(--navy);display:block;margin:0 auto 10px;stroke:currentColor;fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.lista{margin:0;padding:0;list-style:none}.lista li{padding:8px 0 8px 28px;position:relative;border-bottom:1px solid var(--borda)}.lista li::before{content:"";position:absolute;left:4px;top:17px;width:8px;height:8px;border-radius:50%;background:var(--azul)}
.lista.nao li::before{background:#DC2626}
.tom{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--borda);border-radius:12px;overflow:hidden;font-size:14px}.tom th{background:var(--navy);color:#fff;text-align:left;font-weight:600;padding:12px 16px}
.tom td{padding:12px 16px;border-top:1px solid var(--borda);vertical-align:top}.tom td:first-child{color:#991B1B}.tom td:last-child{color:#166534}
.apl img{width:100%;display:block;border-radius:8px;border:1px solid var(--borda)}.apl .cx{padding:16px}
.arquivos{width:100%;border-collapse:collapse;font-size:14px;background:#fff}.arquivos td{padding:10px 14px;border-bottom:1px solid var(--borda)}.arquivos td:first-child{font-family:var(--f-mono);font-size:12.5px;white-space:nowrap}
.ui-mock{border:1px solid var(--borda);border-radius:12px;overflow:hidden;background:var(--fundo)}
.ui-mock .tb{height:36px;background:var(--navy);display:flex;align-items:center;gap:10px;padding:0 14px;color:#F8FAFC;font-size:13px;font-weight:600}.ui-mock .tb span{color:#94A3B8;font-weight:400}
.ui-mock .ln{height:2px;background:var(--grad)}.ui-mock .bd{padding:22px 28px}.ui-mock .cd{background:#fff;border:1px solid var(--borda);border-radius:12px;padding:20px}
.ui-mock .rw{display:grid;grid-template-columns:90px 1fr auto;gap:10px;align-items:center;margin-bottom:12px;font-size:13px;font-weight:600}.ui-mock input{min-width:0;width:100%;height:36px;border:1px solid #CBD5E1;border-radius:8px;padding:0 12px;font:inherit;font-weight:400}
.ui-mock button{height:36px;border-radius:8px;border:1px solid #CBD5E1;background:#fff;font:600 13px var(--f-ui);padding:0 16px;min-width:120px}.ui-mock .pri{background:var(--azul);border-color:var(--azul);color:#fff}
.ui-mock .ft{height:34px;background:var(--navy);color:#94A3B8;font-size:12px;display:flex;align-items:center;padding:0 14px}
footer{padding:40px 88px;color:var(--sutil);font-size:13px;display:flex;justify-content:space-between}
@media(max-width:1000px){.lateral{display:none}main{margin:0}.g3,.g4,.valores,.cts{grid-template-columns:repeat(2,1fr)}.sec,.capa{padding:48px 24px}}
@media print{.lateral{display:none}main{margin:0}.sec{break-inside:avoid-page}}
"""


def construcao():
    # grade 64 com 8 divisões, contêiner, traço e nós
    linhas = "".join(f'<line x1="{i * 8}" y1="0" x2="{i * 8}" y2="64" stroke="#DBEAFE" stroke-width=".25"/><line x1="0" y1="{i * 8}" x2="64" y2="{i * 8}" stroke="#DBEAFE" stroke-width=".25"/>' for i in range(1, 8))
    return (f'<svg viewBox="-8 -8 80 80">{linhas}<rect width="64" height="64" rx="14" fill="#0B1733" opacity=".08"/>'
            '<rect width="64" height="64" rx="14" fill="none" stroke="#2563EB" stroke-width=".4" stroke-dasharray="1.5 1"/>'
            '<path d="M20 44V20L44 44V20" fill="none" stroke="#0B1733" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
            '<path d="M20 44V20L44 44V20" fill="none" stroke="#22D3EE" stroke-width=".4"/>'
            '<circle cx="20" cy="44" r="5.5" fill="#2563EB"/><circle cx="44" cy="20" r="5.5" fill="#22D3EE"/>'
            '<g font-family="Inter,sans-serif" font-size="3" fill="#2563EB"><text x="0" y="-3">64 × 64 · raio 14</text>'
            '<text x="46" y="48">traço 6</text><text x="50" y="17">nó ⌀ 11</text><text x="2" y="70">N: 20,44 → 20,20 → 44,44 → 44,20</text></g></svg>')


def html():
    m = T["marca"]
    nav = [("essencia", "Essência"), ("logotipo", "Logotipo"), ("cores", "Cores"), ("tipografia", "Tipografia"),
           ("icones", "Ícones"), ("elementos", "Elementos gráficos"), ("imagens", "Imagens"), ("voz", "Voz e tom"),
           ("interface", "Interface"), ("aplicacoes", "Aplicações"), ("arquivos", "Arquivos")]
    lateral = "".join(f'<a href="#{i}"><span>{n + 1:02d}</span>{t}</a>' for n, (i, t) in enumerate(nav))

    essencia = secao(1, "essencia", "Essência",
        "A Nexotool faz ferramentas de software para quem trabalha com projetos, arquivos técnicos e dados. A marca precisa transmitir o mesmo que os produtos: precisão, clareza e confiança.",
        f'''<div class="grade g2"><div class="cx"><div class="sobre">Propósito</div><h3 style="margin:0 0 8px">Tirar o trabalho repetitivo do caminho.</h3>
<p style="margin:0;color:var(--suave)">Ferramentas que resolvem uma tarefa concreta, de ponta a ponta, sem exigir que a pessoa entenda o que acontece por trás.</p></div>
<div class="cx cx--navy"><div class="sobre" style="color:var(--ciano)">Assinatura</div><h3 style="margin:0 0 8px;color:#fff">{m["assinatura"]}</h3>
<p style="margin:0;color:#A9B5C9">“Nexo” é ligação. O símbolo é um N de traço único que conecta dois pontos: o problema e a solução, o arquivo e o resultado.</p></div></div>
<h3>Personalidade</h3><div class="valores">
<div><b>Precisa</b><p>Diz exatamente o que faz. Números, estados e resultados claros.</p></div>
<div><b>Sóbria</b><p>Azul-marinho, muito espaço em branco, poucos efeitos. Nada de enfeite sem função.</p></div>
<div><b>Prestativa</b><p>Antecipa a dúvida, confirma antes de apagar, sempre mostra o resumo no fim.</p></div>
<div><b>Moderna</b><p>Degradê azul→ciano como assinatura tecnológica, usado com moderação.</p></div></div>''')

    def cx_logo(arq, cls="", leg=""):
        return f'<div><div class="cx cx--logo {cls}"><img src="../marca/svg/{arq}" alt=""></div><div class="leg">{leg}</div></div>'

    logo = secao(2, "logotipo", "Logotipo",
        "A marca é formada pelo símbolo (o N que liga dois nós) e pelo logotipo “nexotool” em Inter Display SemiBold, convertido em curvas. “nexo” vai em azul-marinho e “tool” em azul.",
        f'''<div class="grade g2">{cx_logo("nexotool-horizontal-cor.svg", "", "<b>Principal · horizontal.</b> Use sempre que houver espaço.")}
{cx_logo("nexotool-horizontal-negativo.svg", "cx--navy", "<b>Negativo.</b> Sobre azul-marinho ou fotos escuras. “tool” passa a ciano.")}</div>
<div class="grade g4" style="margin-top:20px">{cx_logo("nexotool-vertical-cor.svg", "", "<b>Vertical.</b> Espaços quadrados, capas.")}
{cx_logo("nexotool-simbolo-cor.svg", "", "<b>Símbolo.</b> Ícone de app, favicon, avatar.")}
{cx_logo("nexotool-horizontal-mono-escuro.svg", "", "<b>Monocromático escuro.</b> Impressão a uma cor, gravação.")}
{cx_logo("nexotool-horizontal-mono-claro.svg", "cx--azul", "<b>Monocromático claro.</b> Sobre fundos de cor ou fotos.")}</div>
<h3>Construção do símbolo</h3><div class="grade g2" style="align-items:center"><div class="constr">{construcao()}</div>
<div><p>Grade de 64 × 64 com contêiner de raio 14 (o mesmo arredondamento dos cartões, em escala). O N é um único caminho com traço 6, pontas e cantos arredondados. O nó de partida é azul e o de chegada é ciano; o traço leva o degradê entre os dois.</p>
<p>No favicon (16–48 px) os nós são retirados e o traço engrossa para 9, para continuar legível.</p></div></div>
<h3>Área de proteção e tamanho mínimo</h3><div class="grade g2" style="align-items:center"><div><div class="protecao"><div><img src="../marca/svg/nexotool-horizontal-cor.svg" alt=""></div></div>
<div class="leg">Área livre = altura do “n” do logotipo em todos os lados (no símbolo isolado, 1/4 da largura).</div></div>
<div><ul class="lista"><li>Horizontal: mínimo <b>{m["tamanho-minimo"]["horizontal"]["tela-px"]} px</b> de largura na tela ou <b>{m["tamanho-minimo"]["horizontal"]["impresso-mm"]} mm</b> impresso.</li>
<li>Símbolo: mínimo <b>{m["tamanho-minimo"]["simbolo"]["tela-px"]} px</b> (use o favicon) ou <b>{m["tamanho-minimo"]["simbolo"]["impresso-mm"]} mm</b>.</li>
<li>Abaixo disso, use só o símbolo. Nunca reduza o logotipo sozinho.</li></ul></div></div>
<h3>Assinatura de produto</h3><div class="grade g2">{cx_logo("produto-dwg-cleaner-cor.svg", "", "Símbolo + nexotool + divisória + nome do produto em Inter Display Regular, cor de texto suave.")}
{cx_logo("produto-dwg-cleaner-negativo.svg", "cx--navy", "Mesmo arranjo no negativo. Gere outras com <code>scripts/gerar_marca.py</code>.")}</div>
<p>Os ícones dos aplicativos (ex.: DWG Cleaner) continuam com ilustração própria em azul; a assinatura acima é usada no instalador, no site e nos materiais do produto.</p>
<h3>Usos incorretos</h3><div class="grade g4">
<div><div class="cx cx--logo erro"><img src="../marca/svg/nexotool-horizontal-cor.svg" style="transform:scaleX(1.5)" alt=""></div><div class="leg">Não distorcer.</div></div>
<div><div class="cx cx--logo erro"><img src="../marca/svg/nexotool-horizontal-cor.svg" style="transform:rotate(-12deg)" alt=""></div><div class="leg">Não girar.</div></div>
<div><div class="cx cx--logo erro"><img src="../marca/svg/nexotool-horizontal-cor.svg" style="filter:hue-rotate(140deg)" alt=""></div><div class="leg">Não trocar as cores.</div></div>
<div><div class="cx cx--logo erro"><img src="../marca/svg/nexotool-horizontal-cor.svg" style="filter:drop-shadow(4px 6px 4px rgba(0,0,0,.5))" alt=""></div><div class="leg">Não aplicar sombra, brilho ou contorno.</div></div>
<div><div class="cx cx--logo erro cx--navy"><img src="../marca/svg/nexotool-horizontal-cor.svg" alt=""></div><div class="leg">Não usar a versão colorida em fundo escuro.</div></div>
<div><div class="cx cx--logo erro" style="background:url(../marca/elementos/padrao-rede-claro.svg) center/120px,repeating-linear-gradient(45deg,#FDE68A 0 10px,#BFDBFE 10px 20px)"><img src="../marca/svg/nexotool-horizontal-cor.svg" alt=""></div><div class="leg">Não aplicar sobre fundo poluído.</div></div>
<div><div class="cx cx--logo erro"><span style="font:700 34px Georgia,serif;color:#0B1733">Nexotool</span></div><div class="leg">Não reescrever com outra fonte.</div></div>
<div><div class="cx cx--logo erro"><img src="../marca/svg/nexotool-horizontal-cor.svg" style="opacity:.35" alt=""></div><div class="leg">Não usar transparência.</div></div></div>''')

    n = T["cor"]["neutro"]
    cores = secao(3, "cores", "Cores",
        "Uma paleta de três cores de marca sobre neutros frios. O azul-marinho dá peso e confiança; o azul é a cor de ação; o ciano é só detalhe.",
        f'''<div class="sws" style="grid-template-columns:repeat(3,1fr)">{amostra("Navy", "#0B1733", "Marca · cabeçalhos, fundos escuros", True)}{amostra("Azul", "#2563EB", "Ação · links, botão principal", True)}{amostra("Ciano", "#22D3EE", "Detalhe · foco, degradê, sobre navy", True)}</div>
<div class="sws" style="margin-top:16px">{amostra("Navy 2", "#132447", "Superfície sobre navy")}{amostra("Navy 3", "#1E3260", "Bordas sobre navy")}{amostra("Azul escuro", "#1E40AF", "Pressionado, texto info")}
{amostra("Azul suave", "#EFF6FF", "Destaque leve")}{amostra("Fundo", n["fundo-app"]["claro"], "Fundo de janela e site")}{amostra("Superfície", "#FFFFFF", "Cartões")}
{amostra("Borda", n["borda"]["claro"], "Divisórias")}{amostra("Texto", n["texto"]["claro"], "Texto principal")}{amostra("Texto suave", n["texto-suave"]["claro"], "Subtítulos")}{amostra("Texto sutil", n["texto-sutil"]["claro"], "Legendas")}</div>
<h3>Estados</h3><div class="sws">{amostra("Sucesso", "#16A34A", "Concluído")}{amostra("Aviso", "#D97706", "Atenção")}{amostra("Erro", "#DC2626", "Falha, excluir")}{amostra("Informação", "#2563EB", "Neutro informativo")}</div>
<h3>Degradê da marca</h3><div style="height:64px;border-radius:12px;background:var(--grad)"></div>
<p class="leg">Azul <code>#2563EB</code> → ciano <code>#22D3EE</code>, 90°, sempre nessa ordem. Só em linhas finas (2–6 px), barras de progresso, aba ativa e no N do símbolo. Nunca como fundo de área grande nem atrás de texto.</p>
<h3>Proporção</h3><div class="prop"><div style="flex:60;background:#F4F6FA;color:#475569">Neutros 60%</div><div style="flex:30;background:#0B1733;color:#fff">Navy 30%</div><div style="flex:8;background:#2563EB;color:#fff">Azul</div><div style="flex:2;background:#22D3EE"></div></div>
<h3>Contraste (WCAG 2.2)</h3>{contraste_tab()}
<p class="leg">* CMYK aproximado por conversão direta; peça prova de cor à gráfica. Tabela completa em <a href="../tokens/contraste.md">tokens/contraste.md</a>. Tema escuro: veja <a href="../tokens/nexotool.tokens.json">os tokens</a>.</p>''')

    esc_m = "".join(f'<div><code>{k} · {v["tamanho"]}/{v["peso"]}</code><span style="font-family:var(--f-marca);font-size:{v["tamanho"]}px;font-weight:{v["peso"]};letter-spacing:{v.get("espacamento-letras", "0")};line-height:1.15;{"text-transform:uppercase;color:#2563EB;" if k == "sobrelinha" else ""}">{"Ferramentas que conectam" if v["tamanho"] > 20 else "Texto de exemplo para leitura corrida, em português."}</span></div>' for k, v in T["tipografia"]["escala-marca"].items())
    esc_u = "".join(f'<div><code>{k} · {v["tamanho"]}/{v["peso"]}</code><span style="font-family:\'Segoe UI Variable Text\',\'Segoe UI\',var(--f-ui);font-size:{v["tamanho"]}px;font-weight:{v["peso"]};{"text-transform:uppercase;letter-spacing:.06em;color:#64748B;" if k == "rotulo-secao" else ""}">{v.get("uso", "")}</span></div>' for k, v in T["tipografia"]["escala"].items())
    tipo = secao(4, "tipografia", "Tipografia",
        "Duas famílias com o mesmo desenho humanista e sem serifa: Inter na comunicação (site, impressos, apresentações) e Segoe UI Variable nos aplicativos Windows. Cascadia Mono para caminhos, chaves e logs.",
        f'''<div class="fonte"><div class="aa" style="font-family:var(--f-marca);font-weight:600">Aa</div><div><h4>Inter Display / Inter · marca e comunicação</h4><p>SemiBold 600 em títulos, Regular 400 em texto. Livre (SIL OFL), funciona em Windows, Mac e web. Download: rsms.me/inter.</p><div class="alf" style="font-family:var(--f-marca)">ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 áéíóú ãõ ç</div></div></div>
<div class="fonte"><div class="aa" style="font-family:'Segoe UI Variable Display','Segoe UI',sans-serif;font-weight:600">Aa</div><div><h4>Segoe UI Variable · interface dos aplicativos</h4><p>Fonte do sistema Windows 11 (no Windows 10, Segoe UI). Só pesos 400 e 600. Na web, a interface usa a mesma pilha, que cai para a fonte do sistema.</p><div class="alf" style="font-family:'Segoe UI Variable Text','Segoe UI',sans-serif">ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789</div></div></div>
<div class="fonte"><div class="aa" style="font-family:var(--f-mono)">Aa</div><div><h4>Cascadia Mono · dados técnicos</h4><p>Caminhos de arquivo, chaves de licença, log, código. Consolas como alternativa.</p><div class="alf" style="font-family:var(--f-mono);font-size:16px">C:\\Projetos\\Obra-0421\\plantas\\térreo.dwg · NXT-4F2A-91C0</div></div></div>
<h3>Escala de comunicação (Inter)</h3><div class="escala">{esc_m}</div>
<h3>Escala de interface (Segoe UI)</h3><div class="escala">{esc_u}</div>
<h3>Regras</h3><ul class="lista">{"".join(f"<li>{r}</li>" for r in T["tipografia"]["regras"])}<li>Títulos com espaçamento de letras negativo (−0,01 a −0,02 em); sobrelinhas em maiúsculas com +0,08 em.</li><li>Linhas de texto com 60 a 80 caracteres; alinhamento sempre à esquerda, nunca justificado.</li></ul>''')

    ic = "".join(f'<div><svg viewBox="0 0 24 24">{c}</svg>{k}</div>' for k, c in ICONES.items())
    icones = secao(5, "icones", "Ícones",
        f"{len(ICONES)} ícones próprios desenhados na mesma lógica do símbolo: grade de 24 px, traço de 1,5 px, pontas e cantos arredondados, sem preenchimento.",
        f'''<div class="icones">{ic}</div>
<div class="grade g2" style="margin-top:28px"><ul class="lista"><li>Tamanhos: 16, 20 e 24 px (traço sempre 1,5 px na grade de 24).</li><li>Cor herdada do texto (<code>currentColor</code>). Em destaque: azul sobre azul suave, em quadrado de raio 10.</li><li>Nos apps WPF, continue com Segoe Fluent Icons; use estes no site, documentos e apresentações.</li></ul>
<ul class="lista"><li>Arquivos soltos em <code>icones/svg/</code>; sprite para web em <code>icones/nexotool-icones.svg</code>.</li><li>Uso na web: <code>&lt;svg&gt;&lt;use href="nexotool-icones.svg#nx-pasta"/&gt;&lt;/svg&gt;</code></li><li>Para criar ícones novos, siga a grade e acrescente em <code>scripts/gerar_icones.py</code>.</li></ul></div>''')

    elementos = secao(6, "elementos", "Elementos gráficos",
        "Três recursos de apoio, todos derivados do símbolo. Use um por peça, no máximo dois.",
        '''<div class="grade g3"><div><div class="cx" style="padding:40px 28px"><div style="height:4px;border-radius:2px;background:var(--grad)"></div></div><div class="leg"><b>Linha degradê.</b> 2 px sob o cabeçalho dos apps e do site, 3 px no topo de diálogos, 6 px na base de capas e posts.</div></div>
<div><div class="cx" style="height:150px;background:url(../marca/elementos/padrao-rede-navy.svg) center/240px"></div><div class="leg"><b>Padrão de rede.</b> Pontos em grade de 40 com ligações em N. Fundo de capas, sempre esmaecido para o lado do texto.</div></div>
<div><div class="cx cx--navy" style="height:150px;overflow:hidden"><svg viewBox="0 0 64 64" style="position:absolute;right:-30px;top:-10px;height:200px;opacity:.3"><defs><linearGradient id="sg" x1="20" y1="44" x2="44" y2="20" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#2563EB"/><stop offset="1" stop-color="#22D3EE"/></linearGradient></defs><path d="M20 44V20L44 44V20" fill="none" stroke="url(#sg)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="20" cy="44" r="5.5" fill="#2563EB"/><circle cx="44" cy="20" r="5.5" fill="#22D3EE"/></svg></div><div class="leg"><b>Supergráfico.</b> O N ampliado e cortado pela borda, com 15–30% de opacidade, em fundos navy.</div></div></div>''')

    imagens = secao(7, "imagens", "Imagens e fotografia",
        "As imagens mostram o trabalho real: telas do produto, projetos, plantas, obras e pessoas trabalhando. Nunca banco de imagem genérico.",
        '''<div class="grade g2"><div><h3 style="margin-top:0">Fazer</h3><ul class="lista"><li>Capturas de tela reais, no tema claro, com dados de exemplo plausíveis.</li><li>Fotos com luz natural, tons frios e neutros, foco no assunto.</li><li>Sobrepor um véu navy (60–80%) quando houver texto sobre foto.</li><li>Moldura de tela: raio 12, borda 1 px <code>#E2E8F0</code>, sombra flutuante só em destaque.</li></ul></div>
<div><h3 style="margin-top:0">Evitar</h3><ul class="lista nao"><li>Pessoas apontando para telas, apertos de mão, cenas posadas.</li><li>Filtros quentes, saturados ou com granulação.</li><li>Ilustrações 3D genéricas; ícones de app são a exceção.</li><li>Dados reais de clientes em capturas de tela.</li></ul></div></div>''')

    voz = secao(8, "voz", "Voz e tom",
        "Falamos como um colega experiente: direto, educado e específico. Em português do Brasil, frases curtas, voz ativa e verbos no início das ações.",
        '''<div class="valores"><div><b>Claro</b><p>Uma ideia por frase. Sem jargão quando existe palavra comum.</p></div><div><b>Específico</b><p>Números e nomes reais: “12 arquivos reparados”, não “processo concluído”.</p></div><div><b>Calmo</b><p>Erros explicam o que houve e o que fazer, sem culpar nem alarmar.</p></div><div><b>Respeitoso</b><p>“Você”, sem gírias, sem exclamações em sequência.</p></div></div>
<h3>Exemplos</h3><table class="tom"><tr><th>Evite</th><th>Prefira</th></tr>
<tr><td>Operação realizada com sucesso!!!</td><td>Pronto. 12 arquivos reparados e 3 ignorados.</td></tr>
<tr><td>Erro fatal: exceção não tratada.</td><td>Não foi possível abrir “térreo.dwg”. O arquivo está em uso por outro programa.</td></tr>
<tr><td>OK / Cancelar</td><td>Excluir 8 arquivos / Cancelar</td></tr>
<tr><td>Clique aqui para mais informações.</td><td>Ver o relatório completo</td></tr>
<tr><td>A solução definitiva e revolucionária para seus DWGs.</td><td>Analisa e limpa pastas inteiras de DWG em minutos.</td></tr></table>
<h3>Regras de escrita</h3><ul class="lista"><li>Botões começam com verbo: “Analisar”, “Exportar relatório”, “Comprar licença”.</li><li>Títulos sem ponto final; frases completas com ponto.</li><li>Datas por extenso (16 de dezembro de 2026) em textos, 16/12/2026 em tabelas.</li><li>Números com separador brasileiro: 1.240 arquivos, 3,5 MB.</li><li>“Nexotool” com N maiúsculo em texto corrido; o logotipo é sempre em minúsculas.</li></ul>''')

    interface = secao(9, "interface", "Interface",
        "Os aplicativos e o site seguem a biblioteca Nexotool UI, extraída dos apps em C# (WinPortal.Ui). Este é o resumo; os componentes completos estão em ui/.",
        '''<div class="grade g2" style="align-items:start"><div class="ui-mock"><div class="tb"><img src="../marca/favicon/favicon.svg" height="18" alt="">DWG Cleaner <span>· Limpeza de arquivos DWG</span></div><div class="ln"></div>
<div class="bd"><div style="font:600 22px var(--f-ui);color:#0F172A">Limpeza de DWG</div><div style="font-size:13.5px;color:#475569;margin-bottom:18px">Analisa a pasta e remove arquivos corrompidos.</div>
<div class="cd"><div class="rw">Pasta<input value="C:\\Projetos\\Obra-0421"><button>Selecionar…</button></div><div style="padding-left:100px;display:flex;gap:10px"><button class="pri">Analisar</button><button>Cancelar</button></div></div></div><div class="ft">Nexotool · versão 2.0</div></div>
<div><ul class="lista"><li>Janela: cabeçalho navy 36 px → linha degradê 2 px → conteúdo em fundo <code>#F4F6FA</code> → rodapé navy 34 px.</li><li>Cartões brancos, raio 12, borda 1 px, sem sombra; 16 px entre cartões.</li><li>Formulário com coluna de rótulos de 150 px; controles com 36 px de altura e raio 8.</li><li>Ordem dos cartões: Entrada → Progresso → Resultados.</li><li>Foco por teclado: anel ciano de 2 px; campo em foco: borda azul de 2 px.</li><li>Tema automático (segue o sistema), claro ou escuro.</li></ul>
<p><a href="../ui/web/guia-visual.html"><b>Abrir o guia visual de componentes →</b></a><br><span class="leg">WPF: <code>ui/wpf/Nexotool.Ui</code> · Web: <code>ui/web/nexotool.css</code> · Python: <code>ui/python/nexotool_theme.py</code></span></p></div></div>''')

    def apl(img, leg):
        return f'<div class="apl"><div class="cx"><img src="{img}" alt=""></div><div class="leg">{leg}</div></div>'

    aplic = secao(10, "aplicacoes", "Aplicações",
        "Modelos prontos para editar. As peças em SVG abrem no Figma, Illustrator, Inkscape ou no navegador; as em HTML imprimem direto em PDF.",
        f'''<div class="grade g2">{apl("../aplicacoes/cartao-de-visita/frente.svg", "<b>Cartão de visita · frente</b> (90 × 50 mm)")}{apl("../aplicacoes/cartao-de-visita/verso.svg", "<b>Cartão de visita · verso</b>. Converta textos em curvas antes de enviar à gráfica.")}</div>
<div class="grade g3" style="margin-top:20px">{apl("../aplicacoes/digital/post-quadrado-1080.svg", "<b>Post quadrado</b> 1080 × 1080")}{apl("../aplicacoes/digital/post-vertical-1080x1350.svg", "<b>Post vertical</b> 1080 × 1350")}{apl("../aplicacoes/digital/og-imagem-1200x630.svg", "<b>Imagem de compartilhamento</b> (Open Graph) 1200 × 630")}</div>
<div style="margin-top:20px">{apl("../aplicacoes/digital/capa-linkedin-1584x396.svg", "<b>Capa LinkedIn</b> 1584 × 396")}</div>
<div class="grade g3" style="margin-top:20px"><div class="cx"><b>Papel timbrado</b><p class="leg">A4, margem de 20 mm, rodapé navy. <a href="../aplicacoes/papelaria/papel-timbrado.html">Abrir modelo</a></p></div>
<div class="cx"><b>Apresentação 16:9</b><p class="leg">Capa, seção, conteúdo, números e encerramento. <a href="../aplicacoes/apresentacao/modelo-apresentacao.html">Abrir modelo</a></p></div>
<div class="cx"><b>Assinatura de e-mail</b><p class="leg">Tabela com estilos inline, pronta para Outlook e Gmail. <a href="../aplicacoes/email/assinatura-email.html">Abrir modelo</a></p></div></div>''')

    arqs = [("marca/svg/", "Logotipo e símbolo em SVG: horizontal, vertical, logotipo, símbolo × cor, negativo, mono escuro, mono claro; assinaturas de produto"),
            ("marca/png/", "Os mesmos em PNG transparente (64 a 1024 px)"), ("marca/favicon/", "favicon.svg, favicon.ico, apple-touch-icon, ícones 192/512, nexotool-app.ico (16–256) para apps Windows"),
            ("marca/elementos/", "Padrão de rede (navy e claro) e linha degradê"), ("tokens/", "nexotool.tokens.json (fonte única), CSS, SCSS, paletas ASE (Adobe) e GPL (GIMP/Inkscape), tabela de contraste"),
            ("icones/", f"{len(ICONES)} ícones SVG e sprite para web"), ("ui/", "Biblioteca Nexotool UI: WPF (.NET 8), CSS, Python (CustomTkinter), guia visual e originais"),
            ("aplicacoes/", "Cartão de visita, papel timbrado, assinatura de e-mail, apresentação, posts e capas"), ("scripts/", "Geradores: marca, PNG, tokens, ícones, aplicações e este manual")]
    arquivos = secao(11, "arquivos", "Arquivos",
        "Tudo neste repositório é gerado a partir dos tokens e dos scripts. Para mudar uma cor, edite tokens/nexotool.tokens.json e rode os scripts.",
        '<table class="arquivos">' + "".join(f'<tr><td><a href="../{p}">{p}</a></td><td>{d}</td></tr>' for p, d in arqs) + "</table>")

    return f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Manual da marca · Nexotool</title><link rel="icon" href="../marca/favicon/favicon.svg"><style>{CSS}</style></head>
<body><nav class="lateral"><img src="../marca/svg/nexotool-horizontal-negativo.svg" alt="Nexotool">{lateral}<div class="ver">Manual da marca · v2.0<br>Dezembro de 2026</div></nav>
<main><header class="capa"><div><div class="sobre">Manual da marca · v2.0</div><h1>Identidade visual Nexotool</h1>
<p>Logotipo, cores, tipografia, ícones, voz e aplicações. Uma só identidade para os aplicativos, o site e todo material da empresa.</p></div>
<img src="../marca/svg/nexotool-horizontal-negativo.svg" alt="Nexotool"></header>
{essencia}{logo}{cores}{tipo}{icones}{elementos}{imagens}{voz}{interface}{aplic}{arquivos}
<footer><span>Nexotool · Manual da marca v2.0</span><span>Gerado por scripts/gerar_manual.py</span></footer></main></body></html>
'''


if __name__ == "__main__":
    (RAIZ / "manual" / "index.html").write_text(html(), encoding="utf-8")
    print("manual/index.html gerado")
