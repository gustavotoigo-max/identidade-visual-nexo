using MarcaUi;

namespace MarcaUi.Exemplo;

/// <summary>
/// Janela de exemplo do padrão em WinForms. "--captura arquivo.png [claro|escuro] [licenca]" salva a imagem e fecha (usado no CI).
/// Compilar cada marca: dotnet run -p:Marca=datarestore
/// </summary>
internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        ApplicationConfiguration.Initialize();
        Tema.Iniciar("MarcaUiExemplo");
        if (args.Contains("claro")) Tema.Definir(Tema.Modo.Claro);
        if (args.Contains("escuro")) Tema.Definir(Tema.Modo.Escuro);
        var janela = Montar();
        // "licenca": mostra o painel de licença do site (só aparece na compilação Nexotool)
        if (args.Contains("licenca")) janela.ExigirLicenca("exemplo");
        var i = Array.IndexOf(args, "--captura");
        if (i >= 0 && i + 1 < args.Length)
        {
            janela.StartPosition = FormStartPosition.Manual;
            janela.Location = new Point(0, 0);
            janela.Shown += (_, _) =>
            {
                // espera o layout e a pintura; copia da tela só a área do programa (sem moldura do sistema)
                var t = new System.Windows.Forms.Timer { Interval = 1500 };
                t.Tick += (_, _) =>
                {
                    t.Dispose();
                    using var bmp = new Bitmap(janela.ClientSize.Width, janela.ClientSize.Height);
                    using (var g = Graphics.FromImage(bmp)) g.CopyFromScreen(janela.PointToScreen(Point.Empty), Point.Empty, janela.ClientSize);
                    bmp.Save(args[i + 1]);
                    janela.Close();
                };
                t.Start();
            };
        }
        Application.Run(janela);
    }

    private static JanelaPadrao Montar()
    {
        var j = new JanelaPadrao("Programa de Exemplo", CanalAtualizacao.DaCompilacao("ProgramaExemplo", "gustavotoigo-max/ProgramaExemplo-download"));
        var p = j.AdicionarSecao("Recuperação");
        j.AdicionarSecao("Configurações");
        JanelaPadrao.TituloPagina(p, "Recuperar arquivos", "Escolha a pasta de origem e o destino. Nada é alterado na origem.");

        var entrada = new Cartao("Entrada");
        var form = new Formulario();
        form.Linha("Pasta de origem", new TextBox { Text = @"E:\Clientes\2026\Disco 01" }, new Button { Text = "Escolher…", AutoSize = true });
        var modo = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList };
        modo.Items.AddRange(new object[] { "Rápida", "Completa" });
        modo.SelectedIndex = 0;
        form.Linha("Modo", modo);
        form.Linha("", new CheckBox { Text = "Abrir a pasta ao terminar", AutoSize = true });
        entrada.Controls.Add(form);
        var botoes = new FlowLayoutPanel { FlowDirection = FlowDirection.RightToLeft, AutoSize = true, Margin = Padding.Empty };
        botoes.Controls.Add(new Button { Text = "Iniciar", Tag = "primario", AutoSize = true, Margin = new Padding(10, 0, 0, 0) });
        botoes.Controls.Add(new Button { Text = "Cancelar", AutoSize = true, Margin = Padding.Empty });
        entrada.Controls.Add(botoes);
        p.Controls.Add(entrada);

        var progresso = new Cartao("Progresso");
        progresso.Controls.Add(new BarraProgresso { Valor = 0.62 });
        progresso.Controls.Add(new Label { Text = "1.248 de 2.010 arquivos verificados · 12 reparados", Tag = "secundario", AutoSize = true });
        p.Controls.Add(progresso);

        var resultados = new Cartao("Resultados");
        resultados.Controls.Add(new TextBox { Multiline = true, Tag = "log", Height = 96, ReadOnly = true,
            Text = "17:02:11  Lendo índice…\r\n17:02:14  12 arquivos reparados\r\n17:02:15  Relatório salvo em E:\\saida\\relatorio.html" });
        p.Controls.Add(resultados);

        j.FaixaAtualizacao.Mostrar(new VersaoNova(new Version(1, 4, 0), "https://exemplo", new ArquivoAtualizacao("x", "x", 0, ""), null));
        j.Rodape.Verificar.Visible = true; // no programa publicado aparece sozinho; aqui só para a captura
        j.Rodape.Status.Text = "Verificando arquivos…";
        j.Rodape.Conta.Text = "Licença ativa";
        return j;
    }
}
