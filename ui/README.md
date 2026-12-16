# Nexotool UI · componentes de interface

Componentes de interface da identidade Nexotool (veja o manual da marca em `../manual/index.html`). Padrão visual dos aplicativos Nexotool, pronto para reutilizar em novos projetos (desktop
WPF, sites e ferramentas Python). Extraído de `aplicativos\csharp\shared\WinPortal.Ui`
(Theme.xaml, ThemeManager.cs, Shell e Controls) e ampliado com novos elementos no mesmo
desenho. Guia visual com tudo funcionando: `web/guia-visual.html`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `../tokens/nexotool.tokens.json` | Fonte única (fica na raiz do repositório): cores (claro/escuro), fontes, escala de texto, espaços, raios, tamanhos |
| `wpf/Nexotool.Ui/` | Projeto .NET 8 / WPF: `Themes/Nexotool.Theme.xaml`, componentes (`Controls`), tema escuro (`Common/ThemeManager.cs`), `MessageDialog` |
| `web/nexotool.css` | Mesma identidade para web, classes com prefixo `nx-` |
| `web/guia-visual.html` | Catálogo visual de todos os elementos (abre no navegador) |
| `python/nexotool_theme.py` | Tokens e atalhos para CustomTkinter |
| `referencia-original/` | Cópia sem alterações dos arquivos de origem do WinPortal.Ui |

## Identidade em uma página

**Cores de marca**: azul-marinho `#0B1733` (cabeçalho, rodapé, log, dica), azul `#2563EB`
(ação principal, links, foco de campo; `#3B82F6` no escuro), ciano `#22D3EE` só em
detalhes (anel de foco, ponto "em execução"), degradê azul→ciano na linha de 2 px sob o
cabeçalho, na barra de progresso e na aba ativa.

**Neutros (claro / escuro)**: fundo `#F4F6FA`/`#0A1222`, cartão `#FFFFFF`/`#111B2E`,
superfície alternativa `#F8FAFC`/`#16223A`, borda `#E2E8F0`/`#24324E`, borda de campo
`#CBD5E1`/`#33456A`, texto `#0F172A`/`#E6ECF5`, texto suave `#475569`/`#A9B5C9`, texto
sutil `#64748B`/`#8090A8`.

**Estados**: sucesso `#16A34A`, aviso `#D97706`, erro `#DC2626`, informação `#2563EB`,
cada um com fundo suave, cor de texto e borda (ver tokens).

**Fontes**: Segoe UI Variable Text → Segoe UI (interface), Cascadia Mono → Consolas
(chaves, caminhos, log), Segoe Fluent Icons (ícones). Só pesos 400 e 600.

| Papel | Tamanho / peso | Estilo WPF | Classe web |
|---|---|---|---|
| Título da página | 22 / 600 | `PageTitleText` | `nx-page-title` |
| Título de bloqueio | 18 / 600 | — | `nx-lock__title` |
| Título de janela | 17 / 600 | — | `nx-dialog__header-navy h3` |
| Título de diálogo | 16 / 600 | `DialogTitleText` | `nx-dialog__title` |
| Subtítulo | 13,5 / 400 | `PageSubtitleText` | `nx-page-subtitle` |
| Rótulo de campo, botões | 13 / 600 | `FieldLabelText` | `nx-field-label` |
| Corpo | 13 / 400 | `StatusText` | `nx-status` |
| Tabela, link | 12,5 / 400 | DataGrid, `LinkButton` | `nx-table`, `nx-link` |
| Secundário | 12 / 400 | — | rodapé, resumo |
| Dica | 11,5 / 400 | `HintText` | `nx-hint` |
| Rótulo de seção | 11 / 600, MAIÚSCULAS | `SectionLabelText` | `nx-section-label` |

**Medidas**: grade de 4 px · margem da página 22/28/24 · cartão com padding 20 (16×20 em
progresso e resultados) · 16 entre cartões · 18 do título ao primeiro cartão · 12 entre
linhas de formulário · coluna de rótulos fixa de **150 px** · 10 entre botões (8 entre os
de seleção de arquivo) · controles com 36 de altura · botão com largura mínima 120 ·
barra de título 36 · rodapé 34 · menu lateral 248 · linha de tabela 34, cabeçalho 38.

**Raios**: 8 controle · 12 cartão · 10 log/diálogo/alerta · 14 selo · 5 caixa de seleção ·
4 barra de progresso.

**Interação**: hover troca o fundo; clique = opacidade 0,88; desabilitado = 0,45; foco por
teclado = anel ciano de 2 px a 3 px de distância; campo com foco = borda azul de 2 px.
Cartões sem sombra (só borda de 1 px); sombra apenas no que flutua.

## Alinhamento e layout de tela

1. Janela: cabeçalho azul-marinho 36 px (logo 20 px, nome, "·", frase curta; à direita
   Configurações, selo de licença e botões da janela) → linha degradê 2 px → faixa de
   aviso opcional → conteúdo → rodapé azul-marinho 34 px (texto à esquerda, links à direita).
2. Página da ferramenta: título e subtítulo à esquerda, selo de contagem à direita.
3. Ordem dos cartões: **Entrada** (campos + barra de ações) → **Progresso** → **Resultados**.
4. Formulário: rótulo na coluna de 150 px, campo esticando, botões de seleção à direita.
5. Barra de ações alinhada à coluna dos campos: principal primeiro, secundários, Cancelar por último.
6. Diálogos: linha degradê de 3 px no topo, ícone em círculo de 40 px, botões à direita
   com o principal na ponta; links (Comprar licença · Minhas licenças) à esquerda do rodapé.
7. Números em colunas alinhados à direita, com algarismos tabulares.

## Regras de comportamento

- Entrada por digitação, botão ou arrastar; lembrar a última pasta usada.
- Botão principal só habilita com campos preenchidos; Cancelar só durante a execução.
- Linha de estado colorida: pronto (suave), em andamento (texto), concluído (verde),
  com avisos / cancelado (âmbar), erro (vermelho).
- Resultados com "Exportar relatório" e "Limpar" no cabeçalho do cartão; CSV com `;`.
- Ações que apagam ou alteram: listar → confirmar (botão vermelho sólido) → executar.
- Fim de execução sempre com mensagem de resumo; fechar durante operação pede confirmação.
- Botões com verbo ("Reparar", "Verificar bancos"), textos em português, frases curtas.
- Tema: Automático (segue o Windows), Claro ou Escuro.

## Elementos

Originais do Nexotool: janela/cabeçalho/rodapé, botões Primário, Secundário, Perigo,
Perigo sólido, Navy, Navy compacto, Link, botões da janela, campo de texto, senha, campo
mono, caixa de seleção, barra de progresso, barras de rolagem, log, tabela (DataGrid),
dica, selo (`Pill`), cartão, página da ferramenta, menu lateral, diálogo de mensagem,
tela de ativação, configurações, cartão de bloqueio, faixa de atualização, selos de status.

**Novos nesta biblioteca**: botão fantasma, botão pequeno, botão de ícone, botão com
carregamento (web), opção única (RadioButton), interruptor liga/desliga, controle
segmentado, lista suspensa (ComboBox), caixa de texto multilinha, campo de busca (web),
abas com sublinhado em degradê, selos Sucesso/Aviso/Erro/Info, contador, alertas nas
4 cores e faixa (banner), indicadores (KPI), estado vazio, etapas, notificação (toast,
web), menu de contexto, cor "informação" completa e borda de aviso.

## Como usar

### WPF (.NET 8)

1. Copie `wpf/Nexotool.Ui` para a solução e adicione a referência ao projeto.
2. No `App.xaml`:
   ```xml
   <Application.Resources>
     <ResourceDictionary>
       <ResourceDictionary.MergedDictionaries>
         <ResourceDictionary Source="pack://application:,,,/Nexotool.Ui;component/Themes/Nexotool.Theme.xaml" />
       </ResourceDictionary.MergedDictionaries>
     </ResourceDictionary>
   </Application.Resources>
   ```
3. No início do app (antes de abrir janelas):
   ```csharp
   ToolSettings.AppFolder = "MinhaEmpresa\\MeuApp";       // onde salvar preferências
   ThemeManager.Apply(Current.Resources.MergedDictionaries[0]); // tema escuro, se escolhido
   ```
4. Use os estilos por chave: `Style="{StaticResource PrimaryButton}"`, `Card`, `Alert`,
   `BadgeSuccess` + `BadgeText`, `ToggleSwitch`, `SegmentedPanel` + `SegmentedItem` etc.
   Componentes prontos: `ToolPage`, `PathField`, `FormRow`, `ActionBar`, `ProgressCard`,
   `ResultsCard`, `LogConsole`, `CaptionButtons`, `MessageDialog`.
   Para janela sem a barra do Windows: `NativeWindow.UseBorderless(this, 36)`.

O namespace foi trocado de `WinPortal.Ui` para `Nexotool.Ui`. A janela principal com
licença (ShellWindow) ficou em `referencia-original/`, porque depende da biblioteca de
licenças; use-a como modelo do cabeçalho e rodapé.

### Web

```html
<link rel="stylesheet" href="nexotool.css">
<body class="nx-app">            <!-- tema automático; force com <html data-theme="dark"> -->
  <div class="nx-card">
    <div class="nx-form-row">
      <label class="nx-field-label" for="p">Pasta</label>
      <div class="nx-path"><input class="nx-input" id="p"><div class="nx-path__buttons"><button class="nx-btn">Selecionar pasta…</button></div></div>
    </div>
    <div class="nx-actionbar"><button class="nx-btn nx-btn--primary">Analisar</button><button class="nx-btn nx-btn--danger">Cancelar</button></div>
  </div>
</body>
```
Os exemplos completos de cada elemento estão no código de `guia-visual.html`.
Fora do Windows, a fonte cai para a fonte do sistema (system-ui).

### Python (CustomTkinter)

```python
from nexotool_theme import apply_theme, header, footer, page_title, card, form_row, entry, action_bar
apply_theme(app, dark=False)
header(app, "DWG Cleaner", "Limpeza de arquivos DWG")
page_title(app, "Limpeza de DWG", "Analisa e remove arquivos corrompidos.")
box = card(app); entry(form_row(box, "Pasta")).pack(fill="x"); action_bar(box, "Analisar", iniciar, cancelar)
```

## Observações

- O tema WPF foi validado como XML, mas não compilado aqui (o ambiente não tem Windows);
  compile uma vez no Visual Studio antes de usar em produção.
- Os apps antigos em Python usavam outra paleta (cinza escuro com azul `#1F4E79`); a
  biblioteca segue a identidade nova, a mesma do site e da versão C#.
