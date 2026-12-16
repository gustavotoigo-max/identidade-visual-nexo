# Como aplicar a identidade Nexotool num projeto

Guia curto para quem (pessoa ou IA) vai criar ou ajustar um projeto com esta identidade.
Fonte única de valores: `tokens/nexotool.tokens.json`. Nunca invente cores, fontes ou raios
fora dos tokens.

## 1. Identifique o tipo de projeto

| Projeto | Use | Copie para o projeto |
|---|---|---|
| App WPF / .NET | `ui/wpf/Nexotool.Ui` | O projeto inteiro + referência; `marca/favicon/nexotool-app.ico` como ícone |
| Site / web app | `ui/web/nexotool.css` (componentes `nx-`) ou `tokens/css/nexotool-variaveis.css` (só variáveis `--nexo-*`) | CSS, `marca/svg/*`, `marca/favicon/*`, `icones/nexotool-icones.svg` |
| Python (CustomTkinter) | `ui/python/nexotool_theme.py` | O módulo + PNG do símbolo |
| Documento, apresentação, post | `aplicacoes/` | O modelo correspondente |

## 2. Regras que não mudam

1. **Cores**: navy `#0B1733` (cabeçalho, rodapé, fundos escuros), azul `#2563EB` (ação, link,
   foco de campo), ciano `#22D3EE` só como detalhe ou sobre navy. Fundo `#F4F6FA`, cartões
   brancos com borda `#E2E8F0`. Ciano nunca é texto sobre fundo claro.
2. **Degradê** azul→ciano, 90°, só em linhas finas (2 px sob cabeçalho, 3 px no topo de diálogos),
   barras de progresso e aba ativa.
3. **Fontes**: interface com `"Segoe UI Variable Text", "Segoe UI", system-ui`; site/marketing
   com `"Inter Display", Inter` nos títulos; dados técnicos com `"Cascadia Mono", Consolas`.
   Só pesos 400 e 600.
4. **Medidas**: grade de 4 px; controles com 36 px de altura e raio 8; cartão com raio 12,
   padding 20, sem sombra; 16 px entre cartões; coluna de rótulos de 150 px em formulários.
5. **Logotipo**: use os arquivos de `marca/svg/` (nunca redigite “nexotool” em texto).
   Fundo claro → versão `cor`; fundo navy → `negativo`. Área livre = altura do “n”.
6. **Tela de app**: cabeçalho navy 36 px → linha degradê 2 px → conteúdo → rodapé navy 34 px.
   Cartões na ordem Entrada → Progresso → Resultados.
7. **Textos** em português do Brasil, botões começando com verbo, mensagens específicas
   (“12 arquivos reparados”), confirmação antes de apagar.
8. **Tema**: automático (segue o sistema), claro ou escuro; valores escuros nos tokens.

## 3. Checklist de entrega

- [ ] Favicon / ícone do app trocado pelos de `marca/favicon/`
- [ ] Nenhuma cor fora dos tokens (procure por `#` no código novo)
- [ ] Contraste conferido com `tokens/contraste.md`
- [ ] Foco por teclado visível (anel ciano 2 px ou borda azul 2 px)
- [ ] Tema escuro testado
- [ ] Textos revisados pelas regras de voz e tom do manual (cap. 8)
