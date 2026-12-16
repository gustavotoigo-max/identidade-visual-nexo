# MarcaUi.WinForms · padrão de janela em C# (Nexotool e Datarestore)

Implementa o [`PADRAO-DE-JANELA.md`](../PADRAO-DE-JANELA.md) para programas WinForms (.NET 8). Um código, duas
marcas: a marca é escolhida na compilação e só os arquivos dela (logotipo, ícone, fontes) entram no executável.

| Pasta | O que é |
|---|---|
| `MarcaUi.props` | Importe no `.csproj` do programa: define a marca (`-p:Marca=nexotool` ou `datarestore`) e grava no executável |
| `MarcaUi.WinForms/Nucleo` | Padrão (lê `padrao-janela.json`) e atualização automática, sem tela |
| `MarcaUi.WinForms/Tela` | `JanelaPadrao`, `Cabecalho`, `FaixaAtualizacao`, `MenuLateral`, `Cartao`, `Formulario`, `BarraProgresso`, `Rodape`, `Dialogo`, `Tema` |
| `MarcaUi.Exemplo` | Janela de exemplo (`--captura arquivo.png [claro|escuro]` salva a imagem) |
| `MarcaUi.Testes` | Testes do padrão e da atualização (rodam em qualquer sistema) |

## Usar

```xml
<Import Project="..\identidade\padrao\csharp\MarcaUi.props" />
<ItemGroup><ProjectReference Include="..\identidade\padrao\csharp\MarcaUi.WinForms\MarcaUi.WinForms.csproj" /></ItemGroup>
```

```csharp
ApplicationConfiguration.Initialize();
Tema.Iniciar("GeradorListagem");                       // tema automático (segue o Windows), claro ou escuro
var j = new JanelaPadrao("Gerador de Listagem",
    CanalAtualizacao.DaCompilacao("GeradorListagem", "gustavotoigo-max/GeradorListagem-download"));
var pagina = j.AdicionarSecao("Listagem");             // o menu lateral aparece a partir da segunda seção
JanelaPadrao.TituloPagina(pagina, "Gerar listagem", "Escolha a pasta e o destino.");
var entrada = new Cartao("Entrada");
var form = new Formulario(); form.Linha("Pasta", new TextBox());
entrada.Controls.Add(form);
pagina.Controls.Add(entrada);
Application.Run(j);
```

Papéis pelo `Tag`: botões `primario`, `perigo`, `link`; rótulos `tituloPagina`, `subtitulo`, `rotuloSecao`,
`secundario`, `dica`, `mono`; caixa de texto `log`. Nunca escreva cor, fonte ou medida direto: use `Tema.C("acao")`,
`Tema.Corpo`, `Padrao.Int("controles", "altura")`.

## Compilar as duas versões

```
dotnet publish -c Release -p:Marca=nexotool    -o publicar\nexotool
dotnet publish -c Release -p:Marca=datarestore -o publicar\datarestore
```

## Atualização automática

A `FaixaAtualizacao` já vem na janela e só consulta no Release: 3 s depois de abrir e a cada 6 h.
Nexotool: manifesto assinado (Ed25519) do site. Datarestore: releases públicos `vX.Y.Z` do repositório de
downloads, com `<Executavel>-Setup.exe`. O SHA-256 é sempre conferido antes de executar.

## Conferir

O workflow `.github/workflows/padrao.yml` roda os testes, compila as duas marcas com avisos como erro e publica as
capturas da janela de exemplo (claro e escuro) como artefato.
