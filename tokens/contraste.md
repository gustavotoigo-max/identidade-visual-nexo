# Contraste (WCAG 2.2)

Gerado por `scripts/gerar_tokens.py`. AA pede 4,5:1 para texto normal e 3:1 para texto
grande (≥ 18,66 px em 600) e elementos gráficos. AAA pede 7:1.

| Par | Frente | Fundo | Razão | Texto normal | Texto grande / gráfico |
|---|---|---|---|---|---|
| Texto sobre superfície | `#0F172A` | `#FFFFFF` | 17.85:1 | AAA | AA |
| Texto suave sobre superfície | `#475569` | `#FFFFFF` | 7.58:1 | AAA | AA |
| Texto sutil sobre superfície | `#64748B` | `#FFFFFF` | 4.76:1 | AA | AA |
| Texto sutil sobre fundo | `#64748B` | `#F4F6FA` | 4.40:1 | não usar | AA |
| Azul sobre branco (link, botão) | `#2563EB` | `#FFFFFF` | 5.17:1 | AA | AA |
| Branco sobre azul (botão principal) | `#FFFFFF` | `#2563EB` | 5.17:1 | AA | AA |
| Branco sobre navy | `#F8FAFC` | `#0B1733` | 16.94:1 | AAA | AA |
| Ciano sobre navy | `#22D3EE` | `#0B1733` | 9.81:1 | AAA | AA |
| Cinza sobre navy (rodapé) | `#94A3B8` | `#0B1733` | 6.91:1 | AA | AA |
| Ciano sobre branco | `#22D3EE` | `#FFFFFF` | 1.81:1 | não usar | não usar |
| Erro sobre branco | `#DC2626` | `#FFFFFF` | 4.83:1 | AA | AA |
| Texto de sucesso sobre fundo suave | `#166534` | `#DCFCE7` | 6.49:1 | AA | AA |
| Texto de aviso sobre fundo suave | `#92400E` | `#FEF3C7` | 6.37:1 | AA | AA |
| Texto de erro sobre fundo suave | `#991B1B` | `#FEE2E2` | 6.80:1 | AA | AA |
| Escuro: texto sobre superfície | `#E6ECF5` | `#111B2E` | 14.49:1 | AAA | AA |
| Escuro: texto suave sobre superfície | `#A9B5C9` | `#111B2E` | 8.31:1 | AAA | AA |
| Escuro: azul sobre superfície | `#3B82F6` | `#111B2E` | 4.68:1 | AA | AA |
| Escuro: branco sobre azul | `#FFFFFF` | `#3B82F6` | 3.68:1 | não usar | AA |

Conclusões: o ciano nunca é cor de texto sobre fundo claro (só detalhe ou sobre navy);
o branco sobre o azul `#2563EB` passa AA e é a combinação do botão principal.

Pontos de atenção herdados dos apps:
- Texto sutil `#64748B` direto no fundo `#F4F6FA` fica em 4,40:1. Em texto pequeno sobre o fundo
  da janela, use o texto suave `#475569`; o sutil fica para dentro de cartões (fundo branco).
- No tema escuro, branco sobre `#3B82F6` fica em 3,68:1. Para novos projetos, o botão principal
  escuro deve manter o preenchimento `#2563EB` (5,17:1); `#3B82F6` fica para links, foco e bordas.
