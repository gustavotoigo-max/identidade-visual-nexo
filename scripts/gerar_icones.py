"""Gera o conjunto de ícones Nexotool: grade 24 px, área útil 20 px, traço 1,5 px,
pontas e junções arredondadas, cor = currentColor. Uso: python scripts/gerar_icones.py"""
from pathlib import Path

SAIDA = Path(__file__).resolve().parents[1] / "icones" / "svg"

ICONES = {
    "pasta": '<path d="M3 7.5A1.5 1.5 0 0 1 4.5 6h4l2 2h9A1.5 1.5 0 0 1 21 9.5v8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"/>',
    "arquivo": '<path d="M6.5 3h7l4.5 4.5v12A1.5 1.5 0 0 1 16.5 21h-10A1.5 1.5 0 0 1 5 19.5v-15A1.5 1.5 0 0 1 6.5 3z"/><path d="M13.5 3v4.5H18"/>',
    "buscar": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/>',
    "analisar": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "reparar": '<path d="M19.6 8.4a5 5 0 0 1-6.4 5.8l-6.6 6.6a1.9 1.9 0 0 1-2.7-2.7l6.6-6.6a5 5 0 0 1 5.8-6.4l-3 3 .4 2.9 2.9.4z"/>',
    "limpar": '<path d="M14 3l-4 9"/><path d="M6 12h9l1.5 9h-12z"/><path d="M9 16v5M12 16v5"/>',
    "exportar": '<path d="M12 15V3M7 8l5-5 5 5"/><path d="M4 14v5.5A1.5 1.5 0 0 0 5.5 21h13a1.5 1.5 0 0 0 1.5-1.5V14"/>',
    "importar": '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M4 14v5.5A1.5 1.5 0 0 0 5.5 21h13a1.5 1.5 0 0 0 1.5-1.5V14"/>',
    "configuracoes": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5"/><circle cx="12" cy="7.75" r=".5" fill="currentColor"/>',
    "aviso": '<path d="M10.3 4.2 2.7 17.5A2 2 0 0 0 4.4 20.5h15.2a2 2 0 0 0 1.7-3L13.7 4.2a2 2 0 0 0-3.4 0z"/><path d="M12 9.5v4.5"/><circle cx="12" cy="17" r=".5" fill="currentColor"/>',
    "erro": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6M15 9l-6 6"/>',
    "sucesso": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.5 2.5L16 9.5"/>',
    "fechar": '<path d="M6 6l12 12M18 6 6 18"/>',
    "mais": '<path d="M12 5v14M5 12h14"/>',
    "menos": '<path d="M5 12h14"/>',
    "executar": '<path d="M7 4.5v15a.8.8 0 0 0 1.2.7l12-7.5a.8.8 0 0 0 0-1.4l-12-7.5A.8.8 0 0 0 7 4.5z"/>',
    "parar": '<rect x="5" y="5" width="14" height="14" rx="2"/>',
    "atualizar": '<path d="M20 11a8 8 0 0 0-14.6-4.5L4 8"/><path d="M4 3.5V8h4.5"/><path d="M4 13a8 8 0 0 0 14.6 4.5L20 16"/><path d="M20 20.5V16h-4.5"/>',
    "licenca": '<circle cx="8" cy="15" r="4.5"/><path d="M11.2 11.8 20 3M16.5 6.5l3 3M14 9l2 2"/>',
    "usuario": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "banco-de-dados": '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "desenho-cad": '<path d="M12 2.5 20.5 7v10L12 21.5 3.5 17V7z"/><path d="M3.5 7 12 11.5 20.5 7M12 11.5v10"/>',
    "terminal": '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M6.5 9l3 3-3 3M12 15h5"/>',
    "lixeira": '<path d="M4 6.5h16M9.5 6.5V4.5A1 1 0 0 1 10.5 3.5h3a1 1 0 0 1 1 1v2"/><path d="M6 6.5l1 13A1.5 1.5 0 0 0 8.5 21h7a1.5 1.5 0 0 0 1.5-1.5l1-13"/><path d="M10 10.5v6.5M14 10.5v6.5"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3.5-3.5a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3.5 3.5a4 4 0 0 0 5.7 5.7l1-1"/>',
    "conexao": '<circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="5.5" r="2.5"/><path d="M5.5 16V6.5L18.5 17.5V8"/>',
    "seta-direita": '<path d="M4 12h16M14 6l6 6-6 6"/>',
    "seta-baixo": '<path d="M6 9l6 6 6-6"/>',
    "copiar": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V4.5A1.5 1.5 0 0 0 14.5 3h-10A1.5 1.5 0 0 0 3 4.5v10A1.5 1.5 0 0 0 4.5 16H8"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "email": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M3 6.5l9 6.5 9-6.5"/>',
    "telefone": '<path d="M5 3.5h3.5l2 5-2.5 1.5a11 11 0 0 0 6 6l1.5-2.5 5 2v3.5a2 2 0 0 1-2 2A17 17 0 0 1 3 5.5a2 2 0 0 1 2-2z"/>',
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9c-2.5-2.5-3.8-5.5-3.8-9S9.5 5.5 12 3z"/>',
}


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, corpo in ICONES.items():
        (SAIDA / f"{nome}.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            f"{corpo}</svg>\n", encoding="utf-8")
    # sprite para web: <svg><use href="nexotool-icones.svg#nx-pasta"/></svg>
    simbolos = "".join(f'<symbol id="nx-{n}" viewBox="0 0 24 24">{c}</symbol>' for n, c in ICONES.items())
    (SAIDA.parent / "nexotool-icones.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round" style="display:none">{simbolos}</svg>\n', encoding="utf-8")
    print(len(ICONES), "ícones")


if __name__ == "__main__":
    main()
