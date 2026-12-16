using MarcaUi;

namespace MarcaUi.Exemplo;

/// <summary>
/// Janela de exemplo do padrão em WinForms. "--captura arquivo.png [claro|escuro]" salva a imagem e fecha (usado no CI).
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
        var i = Array.IndexOf(args, "--captura");
        if (i >= 0 && i + 1 < args.Length)
        {
            janela.StartPosition = FormStartPosition.Manual;
            janela.Location = new Point(0, 0);
            janela.Size = new Size(1200, 800);
            janela.Shown += (_, _) =>
            {
                Application.DoEvents();
                using var bmp = new Bitmap(janela.Width, janela.Height);
                janela.DrawToBitmap(bmp, new Rectangle(Point.Empty, janela.Size));
                bmp.Save(args[i + 1]);
                janela.Close();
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
        var linha = new TableLayoutPanel { ColumnCount = 2, AutoSize = true, Margin = Padding.Empty };
        linha.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        linha.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        linha.Controls.Add(new TextBox { Text = @"E:\Clientes\2026\Disco 01", Dock = DockStyle.Fill, Margin = new Padding(0, 0, 10, 0) }, 0, 0);
        linha.Controls.Add(new Button { Text = "Escolher…", AutoSize = true, Margin = Padding.Empty }, 1, 0);
        form.Linha("Pasta de origem", linha);
        var modo = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList };
        modo.Items.AddRange(new object[] { "Rápida", "Completa" });
        modo.SelectedIndex = 0;
        form.Linha("Modo", modo);
        form.Linha("", new CheckBox { Text = "Abrir a pasta ao terminar", AutoSize = true });
        var botoes = new FlowLayoutPanel { Dock = DockStyle.Top, FlowDirection = FlowDirection.RightToLeft, AutoSize = true };
        botoes.Controls.Add(new Button { Text = "Iniciar", Tag = "primario", AutoSize = true, Margin = new Padding(10, 0, 0, 0) });
        botoes.Controls.Add(new Button { Text = "Cancelar", AutoSize = true, Margin = Padding.Empty });
        entrada.Controls.Add(botoes);
        entrada.Controls.Add(form);
        if (entrada.Titulo != null) entrada.Controls.SetChildIndex(entrada.Titulo, entrada.Controls.Count - 1);
        p.Controls.Add(entrada);

        var progresso = new Cartao("Progresso");
        progresso.Controls.Add(new Label { Text = "1.248 de 2.010 arquivos verificados · 12 reparados", Tag = "secundario", AutoSize = true, Dock = DockStyle.Top, Padding = new Padding(0, 8, 0, 0) });
        progresso.Controls.Add(new BarraProgresso { Valor = 0.62, Dock = DockStyle.Top });
        if (progresso.Titulo != null) progresso.Controls.SetChildIndex(progresso.Titulo, progresso.Controls.Count - 1);
        p.Controls.Add(progresso);

        var resultados = new Cartao("Resultados");
        resultados.Controls.Add(new TextBox { Multiline = true, Tag = "log", Height = 96, Dock = DockStyle.Top, ReadOnly = true,
            Text = "17:02:11  Lendo índice…\r\n17:02:14  12 arquivos reparados\r\n17:02:15  Relatório salvo em E:\\saida\\relatorio.html" });
        if (resultados.Titulo != null) resultados.Controls.SetChildIndex(resultados.Titulo, resultados.Controls.Count - 1);
        p.Controls.Add(resultados);

        j.FaixaAtualizacao.Mostrar(new VersaoNova(new Version(1, 4, 0), "https://exemplo", new ArquivoAtualizacao("x", "x", 0, ""), null));
        j.Rodape.Status.Text = "Verificando arquivos…";
        j.Rodape.Conta.Text = "Licença ativa";
        return j;
    }
}
