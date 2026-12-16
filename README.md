# Identidade visual Nexotool

Identidade visual completa da Nexotool: marca, cores, tipografia, ícones, voz, aplicações e
componentes de interface. Uma só identidade para os aplicativos (WPF/C#, Python), o site e
todo material da empresa.

![Manual da marca](docs/manual-capa.png)

**Comece pelo manual:** abra [`manual/index.html`](manual/index.html) no navegador.
Para aplicar a identidade num projeto, veja [`docs/como-aplicar.md`](docs/como-aplicar.md).

## Resumo

| | |
|---|---|
| **Conceito** | “Nexo” é ligação. O símbolo é um N de traço único que liga dois nós: partida (azul) e chegada (ciano). |
| **Assinatura** | Ferramentas que conectam o seu trabalho. |
| **Cores de marca** | Navy `#0B1733` · Azul `#2563EB` · Ciano `#22D3EE` · degradê azul→ciano |
| **Neutros** | Fundo `#F4F6FA` · Superfície `#FFFFFF` · Borda `#E2E8F0` · Texto `#0F172A` / `#475569` / `#64748B` |
| **Estados** | Sucesso `#16A34A` · Aviso `#D97706` · Erro `#DC2626` · Info `#2563EB` |
| **Proporção** | 60% neutros · 30% navy · 8% azul · 2% ciano |
| **Fontes** | Inter Display / Inter (marca, site, impressos) · Segoe UI Variable (apps Windows) · Cascadia Mono (dados) |
| **Pesos** | Só 400 e 600 |
| **Raios** | 8 controle · 12 cartão · 14 contêiner do símbolo |

![Logotipos](docs/logotipos.png)

## Padrão de janela comum (Nexotool e Data Restore)

Todos os softwares saem em duas versões, uma por marca, com a mesma estrutura de janela. As medidas comuns e o que muda por marca estão em [`padrao/PADRAO-DE-JANELA.md`](padrao/PADRAO-DE-JANELA.md) e [`padrao/padrao-janela.json`](padrao/padrao-janela.json), arquivos idênticos nos dois repositórios de identidade.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| [`manual/`](manual/index.html) | Manual da marca (HTML, 11 capítulos) |
| [`marca/svg/`](marca/svg) | Símbolo, logotipo, horizontal e vertical nas versões cor, negativo, mono escuro e mono claro; assinaturas de produto |
| [`marca/png/`](marca/png) | Os mesmos em PNG transparente (64–1024 px) |
| [`marca/favicon/`](marca/favicon) | `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, ícones 192/512, `nexotool-app.ico` para apps Windows |
| [`marca/elementos/`](marca/elementos) | Padrão de rede (navy e claro) e linha degradê |
| [`tokens/`](tokens) | `nexotool.tokens.json` (fonte única), CSS, SCSS, paletas ASE (Adobe) e GPL (GIMP/Inkscape), tabela de contraste WCAG |
| [`icones/`](icones) | 34 ícones SVG (grade 24, traço 1,5) e sprite para web |
| [`ui/`](ui) | Biblioteca de interface Nexotool UI: WPF (.NET 8), CSS `nx-`, Python (CustomTkinter), guia visual de componentes |
| [`aplicacoes/`](aplicacoes) | Cartão de visita, papel timbrado, assinatura de e-mail, apresentação 16:9, posts, Open Graph, capa LinkedIn |
| [`scripts/`](scripts) | Geradores de tudo acima |

![Aplicações](docs/aplicacoes.png)

## Regerar os arquivos

Tudo é gerado a partir de `tokens/nexotool.tokens.json` e dos scripts. Requer Python 3.10+,
`fonttools`, a fonte Inter instalada, Google Chrome e ImageMagick (só para PNG/ICO).

```bash
pip install fonttools
python scripts/gerar_marca.py          # SVG do símbolo e do logotipo (texto em curvas)
python scripts/gerar_tokens.py         # CSS, SCSS, ASE, GPL e tabela de contraste
python scripts/gerar_icones.py         # ícones e sprite
python scripts/gerar_aplicacoes.py     # padrões, cartão, posts, capas
python scripts/gerar_manual.py         # manual/index.html
./scripts/exportar_png.sh              # PNG, favicon.ico e nexotool-app.ico
```

Ao mudar a identidade: edite os tokens primeiro e mantenha as três traduções de interface
(WPF, CSS, Python em `ui/`) em sincronia.

## Observações

- O tema WPF foi validado como XML, mas ainda não foi compilado; compile uma vez no Visual Studio.
- CMYK do manual é aproximado. Peça prova de cor à gráfica antes de imprimir.
- Para a gráfica, converta os textos do cartão de visita em curvas (o logotipo já está em curvas).
- A assinatura de e-mail precisa que o PNG do símbolo esteja publicado num endereço público.
