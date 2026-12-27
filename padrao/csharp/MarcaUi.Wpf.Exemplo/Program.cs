using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Documents;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;

namespace MarcaUi.Exemplo;

/// <summary>
/// Janela de exemplo do padrão em WPF. "--captura arquivo.png [claro|escuro] [licenca]" salva a imagem e fecha (usado no CI).
/// Compilar cada marca: dotnet run -p:Marca=datarestore
/// </summary>
internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        var i = Array.IndexOf(args, "--captura");
        try { Rodar(args, i); }
        catch (Exception ex) when (i >= 0 && i + 1 < args.Length)
        {
            // no CI não há quem veja a janela de erro: o motivo vai para um arquivo ao lado da captura
            File.WriteAllText(args[i + 1] + ".erro.txt", ex.ToString());
            Environment.Exit(1);
        }
    }

    private static void Rodar(string[] args, int i)
    {
        var app = new Application { ShutdownMode = ShutdownMode.OnMainWindowClose };
        Tema.Iniciar("MarcaUiExemploWpf");
        if (args.Contains("claro")) Tema.Definir(Tema.Modo.Claro);
        if (args.Contains("escuro")) Tema.Definir(Tema.Modo.Escuro);
        var janela = Montar();
        // "licenca": mostra o painel de licença do site (só aparece na compilação Nexotool)
        if (args.Contains("licenca")) janela.ExigirLicenca("exemplo");
        if (i >= 0 && i + 1 < args.Length)
        {
            var arquivo = args[i + 1];
            janela.ContentRendered += (_, _) =>
            {
                // a janela abre de verdade (confere moldura e estilos); a imagem sai do conteúdo em 1200 × 800,
                // sem depender da tela do computador que roda o teste
                var t = new DispatcherTimer { Interval = TimeSpan.FromSeconds(1.5) };
                t.Tick += (_, _) =>
                {
                    t.Stop();
                    var conteudo = (FrameworkElement)janela.Content;
                    janela.Content = null;
                    var fundo = new Border { Child = conteudo };
                    fundo.SetResourceReference(Border.BackgroundProperty, "Marca.fundo");
                    TextElementDaJanela(fundo);
                    var tam = new Size(Padrao.Item(0, "janela", "inicial"), Padrao.Item(1, "janela", "inicial"));
                    fundo.Measure(tam);
                    fundo.Arrange(new Rect(tam));
                    fundo.UpdateLayout();
                    var bmp = new RenderTargetBitmap((int)tam.Width, (int)tam.Height, 96, 96, PixelFormats.Pbgra32);
                    bmp.Render(fundo);
                    var png = new PngBitmapEncoder();
                    png.Frames.Add(BitmapFrame.Create(bmp));
                    using (var f = File.Create(arquivo)) png.Save(f);
                    janela.Close();
                };
                t.Start();
            };
        }
        app.Run(janela);
    }

    private static void TextElementDaJanela(FrameworkElement e)
    {
        e.SetResourceReference(TextElement.FontFamilyProperty, "Marca.FonteInterface");
        e.SetResourceReference(TextElement.FontSizeProperty, "Marca.Tam.corpo");
        e.SetResourceReference(TextElement.ForegroundProperty, "Marca.texto");
    }

    private static JanelaPadrao Montar()
    {
        var j = new JanelaPadrao("Programa de Exemplo", CanalAtualizacao.DaCompilacao("ProgramaExemploWpf", "gustavotoigo-max/ProgramaExemplo-download"));
        var p = j.AdicionarSecao("Recuperação");
        j.AdicionarSecao("Configurações");
        p.Titulo("Recuperar arquivos", "Escolha a pasta de origem e o destino. Nada é alterado na origem.");

        var modo = new ComboBox { ItemsSource = new[] { "Rápida", "Completa" }, SelectedIndex = 0 };
        var form = new Formulario()
            .Linha("Pasta de origem", new TextBox { Text = @"E:\Clientes\2026\Disco 01" }, Ext.Botao("Escolher…"))
            .Linha("Modo", modo)
            .Linha("", new CheckBox { Content = "Abrir a pasta ao terminar", IsChecked = true });
        p.Children.Add(new Cartao("Entrada").Adicionar(form, new Botoes(Ext.Botao("Cancelar"), Ext.Botao("Iniciar", "primario"))));

        p.Children.Add(new Cartao("Progresso").Adicionar(
            new ProgressBar { Value = 0.62 },
            new TextBlock { Text = "1.248 de 2.010 arquivos verificados · 12 reparados" }.Estilo("Marca.Secundario")));

        p.Children.Add(new Cartao("Resultados").Adicionar(new TextBox
        {
            Height = 96,
            Text = "17:02:11  Lendo índice…\n17:02:14  12 arquivos reparados\n17:02:15  Relatório salvo em E:\\saida\\relatorio.html",
        }.Estilo("Marca.Log")));

        j.FaixaAtualizacao.Mostrar(new VersaoNova(new Version(1, 4, 0), "https://exemplo", new ArquivoAtualizacao("x", "x", 0, ""), null));
        j.Rodape.Verificar.Visibility = System.Windows.Visibility.Visible; // no programa publicado aparece sozinho; aqui só para a captura
        j.Rodape.Status.Text = "Verificando arquivos…";
        j.Rodape.Conta.Text = "Licença ativa";
        return j;
    }
}
