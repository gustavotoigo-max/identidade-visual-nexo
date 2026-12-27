# MarcaUi · padrão de janela em C# (Nexotool e Datarestore)

Implementa o [`PADRAO-DE-JANELA.md`](../PADRAO-DE-JANELA.md) para programas WinForms e WPF (.NET 8). Um código, duas
marcas: a marca é escolhida na compilação e só os arquivos dela (logotipo, ícone, fontes) entram no executável.

| Pasta | O que é |
|---|---|
| `MarcaUi.props` | Importe no `.csproj` do programa: define a marca (`-p:Marca=nexotool` ou `datarestore`) e grava no executável |
| `MarcaUi.WinForms/Nucleo` | Padrão (lê `padrao-janela.json`) e atualização automática, sem tela |
| `MarcaUi.WinForms/Tela` | `JanelaPadrao`, `Cabecalho`, `FaixaAtualizacao`, `MenuLateral`, `Cartao`, `Formulario`, `BarraProgresso`, `Rodape`, `Dialogo`, `Tema` |
| `MarcaUi.Exemplo` | Janela de exemplo WinForms (`--captura arquivo.png [claro|escuro]` salva a imagem) |
| `MarcaUi.Wpf` | A mesma janela em WPF: `Tema`, `JanelaPadrao`, `Pagina`, `Cartao`, `Formulario`, `Botoes`, `FaixaAtualizacao`, `Dialogo` e os estilos em `Tela/Estilos.xaml`. Usa o mesmo `Nucleo` |
| `MarcaUi.Wpf.Exemplo` | Janela de exemplo WPF (mesma linha de comando) |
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

## WPF

```xml
<Import Project="..\identidade\padrao\csharp\MarcaUi.props" />
<ItemGroup><ProjectReference Include="..\identidade\padrao\csharp\MarcaUi.Wpf\MarcaUi.Wpf.csproj" /></ItemGroup>
```

```csharp
protected override void OnStartup(StartupEventArgs e)          // App.xaml.cs
{
    base.OnStartup(e);
    Tema.Iniciar("NexoVideo");                                  // coloca os recursos Marca.* e os estilos na aplicação
    var j = new JanelaPadrao("NexoVideo", CanalAtualizacao.DaCompilacao("NexoVideo", "gustavotoigo-max/NexoVideo-download"));
    var p = j.AdicionarSecao("Recuperação");
    p.Titulo("Recuperar vídeos", "Escolha o disco de origem.");
    p.Children.Add(new Cartao("Entrada").Adicionar(
        new Formulario().Linha("Origem", new TextBox(), Ext.Botao("Escolher…")),
        new Botoes(Ext.Botao("Cancelar"), Ext.Botao("Iniciar", "primario"))));
    j.Show();
}
```

No XAML do programa use só os recursos do tema, sempre por `DynamicResource` (o tema claro/escuro troca ao vivo):
pincéis `Marca.acao`, `Marca.texto`, `Marca.superficie`, `Marca.degrade`…; fontes `Marca.FonteInterface`,
`Marca.FonteTitulos`, `Marca.FonteMono`; estilos `Marca.TituloPagina`, `Marca.Subtitulo`, `Marca.RotuloSecao`,
`Marca.Secundario`, `Marca.Botao.Primario`, `Marca.Botao.Perigo`, `Marca.Botao.Link`, `Marca.Log`, `Marca.Cartao`.
Botões, campos, listas, caixas de marcar, barras de progresso e de rolagem, tabelas e dicas já saem no padrão.

## Compilar as duas versões

```
dotnet publish -c Release -p:Marca=nexotool    -o publicar\nexotool
dotnet publish -c Release -p:Marca=datarestore -o publicar\datarestore
```

## Atualização automática

A `FaixaAtualizacao` já vem na janela e só consulta no Release: 3 s depois de abrir, a cada 1 h e quando o usuário
clica em "Verificar atualizações" no rodapé (o link aparece sozinho no Release com canal de atualização).
Nexotool: manifesto assinado (Ed25519) do site. Datarestore: releases públicos `vX.Y.Z` do repositório de
downloads, com `<Executavel>-Setup.exe`. O SHA-256 é sempre conferido antes de executar.

## Licença (só na marca Nexotool)

`janela.ExigirLicenca("<produto>")` antes de mostrar a janela (WinForms e WPF). Na Nexotool, um painel cobre o menu e
as páginas até a licença ser ativada com o e-mail da conta e a chave do site (`/api/ativar`, licença assinada,
revalidação em segundo plano, até 30 dias sem internet, computador identificado por três peças, relógio voltado pede
internet; `Nucleo/Licenca`, mesmas regras de `marca_ui/licenca.py`). Na Datarestore não faz nada. Antes de cada ação
importante (salvar, exportar, recuperar), `if (!janela.ConfirmarLicenca()) return;`. O exemplo mostra o painel com o argumento `licenca`.

## Conferir

O workflow `.github/workflows/padrao.yml` roda os testes, compila as duas marcas com avisos como erro e publica as
capturas das janelas de exemplo WinForms e WPF (claro, escuro e o painel de licença) como artefato.
Cada marca compila em pastas próprias (`bin\<marca>`, `obj\<marca>`), então dá para compilar uma depois da outra sem limpar.

## Ofuscação (só na versão Nexotool)

`ofuscar.ps1 -Pasta <pasta publicada> -Arquivos MarcaUi.WinForms.dll[, Programa.dll]` roda o Obfuscar (código aberto)
antes de gerar o instalador: renomeia tipos e membros privados/internos e esconde os textos fixos do código. A API pública
mantém os nomes. Não ofusque assemblies com classes privadas lidas por JSON ou métodos ligados pelo XAML (WPF): a
ofuscação quebra esses casos sem aviso. Os workflows de cada programa ofuscam a build Nexotool também no CI das telas,
para conferir que ela abre.
