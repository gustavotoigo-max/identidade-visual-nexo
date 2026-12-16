"""Gera variáveis CSS/SCSS, paletas (ASE, GPL) e a tabela de contraste a partir de
tokens/nexotool.tokens.json. Uso: python scripts/gerar_tokens.py"""
import json
import struct
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
T = json.loads((RAIZ / "tokens" / "nexotool.tokens.json").read_text(encoding="utf-8"))
SAIDA = RAIZ / "tokens"


def lum(hexcor):
    r, g, b = (int(hexcor[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def cores_planas():
    """Lista (nome, claro, escuro) de todas as cores."""
    out = []
    for nome, v in T["cor"]["marca"].items():
        if v["valor"].startswith("#"):
            out.append((nome, v["valor"], v.get("escuro", v["valor"])))
    for nome, v in T["cor"]["neutro"].items():
        out.append((nome, v["claro"], v["escuro"]))
    for estado, grupo in T["cor"]["estado"].items():
        for papel, v in grupo.items():
            if isinstance(v, dict):
                out.append((f"{estado}-{papel}", v["claro"], v["escuro"]))
    return out


def css():
    cores = cores_planas()
    linhas = ["/* Gerado por scripts/gerar_tokens.py a partir de tokens/nexotool.tokens.json. Não edite à mão. */",
              ":root {"]
    linhas += [f"  --nexo-{n}: {c};" for n, c, _ in cores]
    linhas.append(f"  --nexo-degrade: {T['cor']['marca']['degrade']['valor']};")
    f = T["tipografia"]["familia"]
    linhas += [f"  --nexo-fonte-marca: {f['marca']['web']};", f"  --nexo-fonte-ui: {f['ui']['web']};",
               f"  --nexo-fonte-mono: {f['mono']['web']};"]
    for n, v in T["tipografia"]["escala-marca"].items():
        linhas.append(f"  --nexo-fs-{n}: {v['tamanho']}px;")
    for n, v in T["tipografia"]["escala"].items():
        linhas.append(f"  --nexo-fs-{n}: {v['tamanho']}px;")
    for n, v in T["raio"].items():
        linhas.append(f"  --nexo-raio-{n}: {v}px;")
    linhas.append("}")
    escuro = [f"  --nexo-{n}: {e};" for n, c, e in cores if c != e]
    linhas += ["", "@media (prefers-color-scheme: dark) {", "  :root:not([data-theme=\"light\"]) {"]
    linhas += ["  " + l for l in escuro] + ["  }", "}", "", ":root[data-theme=\"dark\"] {"] + escuro + ["}", ""]
    (SAIDA / "css").mkdir(exist_ok=True)
    (SAIDA / "css" / "nexotool-variaveis.css").write_text("\n".join(linhas), encoding="utf-8")

    scss = ["// Gerado por scripts/gerar_tokens.py. Não edite à mão."]
    scss += [f"$nexo-{n}: {c};" for n, c, _ in cores]
    scss += [f"$nexo-{n}-escuro: {e};" for n, c, e in cores if c != e]
    scss.append(f"$nexo-degrade: {T['cor']['marca']['degrade']['valor']};")
    (SAIDA / "scss").mkdir(exist_ok=True)
    (SAIDA / "scss" / "_nexotool.scss").write_text("\n".join(scss) + "\n", encoding="utf-8")


def paletas():
    (SAIDA / "paletas").mkdir(exist_ok=True)
    principais = [("Nexo Navy", "#0B1733"), ("Nexo Azul", "#2563EB"), ("Nexo Ciano", "#22D3EE"),
                  ("Navy 2", "#132447"), ("Navy 3", "#1E3260"), ("Azul Escuro", "#1E40AF"),
                  ("Fundo", "#F4F6FA"), ("Superficie", "#FFFFFF"), ("Borda", "#E2E8F0"),
                  ("Borda Forte", "#CBD5E1"), ("Texto", "#0F172A"), ("Texto Suave", "#475569"),
                  ("Texto Sutil", "#64748B"), ("Sucesso", "#16A34A"), ("Aviso", "#D97706"),
                  ("Erro", "#DC2626")]
    # GIMP / Inkscape / Krita
    gpl = ["GIMP Palette", "Name: Nexotool", "Columns: 4", "#"]
    for n, c in principais:
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        gpl.append(f"{r:3d} {g:3d} {b:3d}\t{n}")
    (SAIDA / "paletas" / "nexotool.gpl").write_text("\n".join(gpl) + "\n", encoding="utf-8")
    # Adobe Swatch Exchange (Illustrator, Photoshop, InDesign, Affinity)
    blocos = b""
    for n, c in principais:
        nome = (n + "\0").encode("utf-16-be")
        r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
        dados = struct.pack(">H", len(nome) // 2) + nome + b"RGB " + struct.pack(">fff", r, g, b) + struct.pack(">H", 2)
        blocos += struct.pack(">HI", 0x0001, len(dados)) + dados
    ase = b"ASEF" + struct.pack(">HHI", 1, 0, len(principais)) + blocos
    (SAIDA / "paletas" / "nexotool.ase").write_bytes(ase)


def tabela_contraste():
    pares = [
        ("Texto sobre superfície", "#0F172A", "#FFFFFF"), ("Texto suave sobre superfície", "#475569", "#FFFFFF"),
        ("Texto sutil sobre superfície", "#64748B", "#FFFFFF"), ("Texto sutil sobre fundo", "#64748B", "#F4F6FA"),
        ("Azul sobre branco (link, botão)", "#2563EB", "#FFFFFF"), ("Branco sobre azul (botão principal)", "#FFFFFF", "#2563EB"),
        ("Branco sobre navy", "#F8FAFC", "#0B1733"), ("Ciano sobre navy", "#22D3EE", "#0B1733"),
        ("Cinza sobre navy (rodapé)", "#94A3B8", "#0B1733"), ("Ciano sobre branco", "#22D3EE", "#FFFFFF"),
        ("Erro sobre branco", "#DC2626", "#FFFFFF"), ("Texto de sucesso sobre fundo suave", "#166534", "#DCFCE7"),
        ("Texto de aviso sobre fundo suave", "#92400E", "#FEF3C7"), ("Texto de erro sobre fundo suave", "#991B1B", "#FEE2E2"),
        ("Escuro: texto sobre superfície", "#E6ECF5", "#111B2E"), ("Escuro: texto suave sobre superfície", "#A9B5C9", "#111B2E"),
        ("Escuro: azul sobre superfície", "#3B82F6", "#111B2E"), ("Escuro: branco sobre azul", "#FFFFFF", "#3B82F6"),
    ]
    linhas = ["# Contraste (WCAG 2.2)", "", "Gerado por `scripts/gerar_tokens.py`. AA pede 4,5:1 para texto normal e 3:1 para texto",
              "grande (≥ 18,66 px em 600) e elementos gráficos. AAA pede 7:1.", "",
              "| Par | Frente | Fundo | Razão | Texto normal | Texto grande / gráfico |", "|---|---|---|---|---|---|"]
    for n, a, b in pares:
        r = contraste(a, b)
        tn = "AAA" if r >= 7 else "AA" if r >= 4.5 else "não usar"
        tg = "AA" if r >= 3 else "não usar"
        linhas.append(f"| {n} | `{a}` | `{b}` | {r:.2f}:1 | {tn} | {tg} |")
    linhas += ["", "Conclusões: o ciano nunca é cor de texto sobre fundo claro (só detalhe ou sobre navy);",
               "o branco sobre o azul `#2563EB` passa AA e é a combinação do botão principal.",
               "", "Pontos de atenção herdados dos apps:",
               "- Texto sutil `#64748B` direto no fundo `#F4F6FA` fica em 4,40:1. Em texto pequeno sobre o fundo",
               "  da janela, use o texto suave `#475569`; o sutil fica para dentro de cartões (fundo branco).",
               "- No tema escuro, branco sobre `#3B82F6` fica em 3,68:1. Para novos projetos, o botão principal",
               "  escuro deve manter o preenchimento `#2563EB` (5,17:1); `#3B82F6` fica para links, foco e bordas."]
    (SAIDA / "contraste.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return pares


if __name__ == "__main__":
    css(); paletas(); tabela_contraste()
    print("Tokens gerados.")
