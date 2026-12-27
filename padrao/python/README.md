# marca_ui · padrão de janela em PyQt5 ou PySide6 (Nexotool e Datarestore)

Implementa o [`PADRAO-DE-JANELA.md`](../PADRAO-DE-JANELA.md) para programas Python. Um código,
duas marcas: a marca é escolhida na compilação e muda só cores, fontes, raios, sombra,
logotipo e ícone.

| Nexotool | Datarestore |
|---|---|
| ![](capturas/exemplo-nexotool-claro.png) | ![](capturas/exemplo-datarestore-claro.png) |
| ![](capturas/exemplo-nexotool-escuro.png) | ![](capturas/exemplo-datarestore-escuro.png) |

## Usar

Copie a pasta `marca_ui/` para o projeto (ela leva o `padrao-janela.json`, os logotipos,
os ícones e as fontes) e instale `requirements.txt`.

A biblioteca usa a ligação Qt do programa: PyQt5 (Gerador de Listagem, SuperCopy) ou PySide6
(DriveFlow). Ela segue a que o programa já importou; a variável `MARCA_UI_QT=pyqt5|pyside6`
força uma. Não misture as duas no mesmo programa. Em PySide6, instale `PySide6` no lugar de `PyQt5`.

```python
from marca_ui import Canal, Cartao, Formulario, JanelaPadrao, aplicar_tema

app = QtWidgets.QApplication(sys.argv)
marca = aplicar_tema(app)                     # segue o tema do Windows (claro/escuro)
canal = Canal.da_marca(marca.id, "GeradorListagem", "gustavotoigo-max/GeradorListagem-download")
janela = JanelaPadrao(marca, programa="Gerador de Listagem", versao=VERSAO, canal=canal)
janela.titulo_pagina("Gerar listagem", "Escolha a pasta e o destino.")
entrada = Cartao(marca, "Entrada")
form = Formulario(marca); form.linha("Pasta", QtWidgets.QLineEdit())
entrada.layout_.addLayout(form)
janela.conteudo.addWidget(entrada)
janela.show()
```

- `janela.adicionar_secao("Nome")` cria seções; o menu lateral aparece a partir da segunda.
- Nomes de objeto do padrão: `tituloPagina`, `subtitulo`, `rotuloSecao`, `secundario`, `dica`,
  `mono`, `log`; botões `primario`, `perigo`, `link`.
- `janela.rodape.status`, `janela.rodape.conta`: textos do rodapé. O "Verificar atualizações" do rodapé aparece sozinho
  no executável compilado com canal de atualização.
- Nunca escreva cor, fonte ou raio direto no código do programa: use `marca.cores[...]` e `marca.comum[...]`.

## Compilar as duas versões

```
python -m marca_ui.definir_marca nexotool     # grava marca_ui/_marca_build.py
pyinstaller ... --add-data "marca_ui/recursos;marca_ui/recursos" --icon <ícone do software na marca>
python -m marca_ui.definir_marca datarestore
pyinstaller ...
```

No desenvolvimento, sem `_marca_build.py`, vale a variável `MARCA` (`set MARCA=datarestore`).

A versão Nexotool (vai para o site, com licença) é compilada com o **Nuitka** em vez do PyInstaller: o código vira C
compilado, bem mais difícil de ler e alterar. Use `--standalone` (ou `--onefile`), `--enable-plugin=pyqt5` (ou `pyside6`),
`--include-module=marca_ui._marca_build` e `--include-data-dir=marca_ui/recursos=marca_ui/recursos`. O `marca_ui` reconhece
o executável do Nuitka (marca `sys.frozen` e, no onefile, aponta `sys.executable` para o `.exe` original), então a
atualização automática funciona igual. Importe `marca_ui` antes dos módulos que leem `sys.frozen` ao carregar.
A Datarestore continua no PyInstaller.

## Atualização automática

A `FaixaAtualizacao` já vem na janela e só age no executável compilado: 3 s depois de abrir
e a cada 1 h consulta o canal da marca, e na hora quando o usuário clica em "Verificar atualizações" no rodapé. Nexotool: manifesto assinado (Ed25519) do site.
Datarestore: releases públicos `vX.Y.Z` do repositório de downloads, com
`<Executavel>-Setup.exe` (e opcionalmente `<Executavel>.exe`). O SHA-256 é sempre conferido
antes de executar.

## Licença (só na marca Nexotool)

`janela.exigir_licenca("<produto>")` antes de `show()`. Na Nexotool, um painel cobre o menu e as
páginas até a licença ser ativada com o e-mail da conta e a chave do site (`/api/ativar`, licença
assinada, revalidação em segundo plano, até 30 dias sem internet, computador identificado por três peças, relógio
voltado pede internet). Na Datarestore não faz nada. Antes de cada ação importante (salvar, exportar, recuperar),
`if not janela.confirmar_licenca(): return`. Regras e textos iguais aos das bibliotecas C# (`marca_ui/licenca.py`).

## Conferir

```
python exemplo.py                 # MARCA=datarestore para a outra marca; "escuro" ou "claro"; "licenca"
QT_QPA_PLATFORM=offscreen python capturar.py capturas
python -m pytest testes
```
