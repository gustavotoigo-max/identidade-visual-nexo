using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Shapes;
using System.Windows.Shell;
using Path = System.Windows.Shapes.Path;

namespace MarcaUi;

/// <summary>
/// Janela principal do padrão (PADRAO-DE-JANELA.md), sem a barra do Windows:
/// cabeçalho 48 (logotipo + nome) → linha degradê 2 → faixa de atualização 40 → [menu 232] + conteúdo → rodapé 32.
/// Mantém arrastar (com Aero Snap), dois cliques para maximizar, redimensionar pelas bordas (6 px),
/// cantos arredondados e sombra do Windows 11.
///
/// <code>
/// var j = new JanelaPadrao("NexoVideo", CanalAtualizacao.DaCompilacao("NexoVideo", "gustavotoigo-max/NexoVideo-download"));
/// var pagina = j.AdicionarSecao("Recuperação");
/// pagina.Titulo("Recuperar vídeos", "Escolha o disco de origem.");
/// pagina.Children.Add(new Cartao("Entrada") { … });
/// j.Show();
/// </code>
/// </summary>
public class JanelaPadrao : Window
{
    public Cabecalho Cabecalho { get; }
    public FaixaAtualizacao FaixaAtualizacao { get; }
    public MenuLateral Menu { get; }
    public Rodape Rodape { get; }
    private readonly Grid _paginas = new();
    private readonly List<Pagina> _secoes = new();
    private readonly Border _raiz;

    public JanelaPadrao(string programa, CanalAtualizacao? canal = null)
    {
        Title = programa;
        // sem Icon: o WPF usa o ícone do próprio .exe (ApplicationIcon, um por programa e marca)
        WindowStartupLocation = WindowStartupLocation.CenterScreen;
        UseLayoutRounding = true;
        SnapsToDevicePixels = true;
        TextOptions.SetTextFormattingMode(this, TextFormattingMode.Display);

        var area = SystemParameters.WorkArea;
        var limite = Padrao.Num("janela", "limite-tela");
        MinWidth = Padrao.Item(0, "janela", "minima");
        MinHeight = Padrao.Item(1, "janela", "minima");
        Width = Math.Min(Padrao.Item(0, "janela", "inicial"), Math.Floor(area.Width * limite));
        Height = Math.Min(Padrao.Item(1, "janela", "inicial"), Math.Floor(area.Height * limite));

        WindowChrome.SetWindowChrome(this, new WindowChrome
        {
            CaptionHeight = Padrao.Num("cabecalho", "altura"),
            ResizeBorderThickness = new Thickness(Padrao.Num("janela", "faixa-redimensionar")),
            GlassFrameThickness = new Thickness(0, 0, 0, 1), // 1 px de vidro mantém a sombra do Windows
            CornerRadius = new CornerRadius(0),
            UseAeroCaptionButtons = false,
        });

        SetResourceReference(BackgroundProperty, "Marca.fundo");
        SetResourceReference(ForegroundProperty, "Marca.texto");
        SetResourceReference(FontFamilyProperty, "Marca.FonteInterface");
        SetResourceReference(FontSizeProperty, "Marca.Tam.corpo");

        Cabecalho = new Cabecalho(this, programa);
        FaixaAtualizacao = new FaixaAtualizacao(programa, canal);
        Menu = new MenuLateral { Visibility = Visibility.Collapsed };
        Rodape = new Rodape();
        Menu.Escolhido += MostrarSecao;

        var corpo = new DockPanel { LastChildFill = true };
        DockPanel.SetDock(Cabecalho, Dock.Top);
        var linha = new LinhaDegrade(Padrao.Num("linha-de-destaque", "altura"));
        DockPanel.SetDock(linha, Dock.Top);
        DockPanel.SetDock(FaixaAtualizacao, Dock.Top);
        DockPanel.SetDock(Rodape, Dock.Bottom);
        DockPanel.SetDock(Menu, Dock.Left);
        corpo.Children.Add(Cabecalho);
        corpo.Children.Add(linha);
        corpo.Children.Add(FaixaAtualizacao);
        corpo.Children.Add(Rodape);
        corpo.Children.Add(Menu);
        corpo.Children.Add(_paginas);
        _raiz = new Border { Child = corpo };
        Content = _raiz;

        Conteudo = NovaPagina();
        StateChanged += (_, _) => AjustarMaximizada();
        Tema.Mudou += AplicarModoEscuro;
    }

    /// <summary>Página única (ou a primeira seção). Margem 24, cartões empilhados com 16 entre eles.</summary>
    public Pagina Conteudo { get; }

    private Pagina NovaPagina()
    {
        var pagina = new Pagina();
        var rolagem = new ScrollViewer
        {
            Content = pagina,
            VerticalScrollBarVisibility = ScrollBarVisibility.Auto,
            HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled,
            Focusable = false,
            Visibility = _secoes.Count == 0 ? Visibility.Visible : Visibility.Collapsed,
        };
        _paginas.Children.Add(rolagem);
        _secoes.Add(pagina);
        return pagina;
    }

    /// <summary>Mais uma seção no menu lateral; o menu aparece a partir da segunda.</summary>
    public Pagina AdicionarSecao(string texto, Geometry? icone = null)
    {
        var pagina = Menu.Quantidade == 0 ? Conteudo : NovaPagina();
        Menu.Adicionar(texto, icone);
        Menu.Visibility = Menu.Quantidade >= 2 ? Visibility.Visible : Visibility.Collapsed;
        return pagina;
    }

    private void MostrarSecao(int i)
    {
        for (int k = 0; k < _paginas.Children.Count; k++)
            _paginas.Children[k].Visibility = k == i ? Visibility.Visible : Visibility.Collapsed;
    }

    // ------------------------------------------------------------------ moldura
    [DllImport("dwmapi.dll")] private static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);
    [DllImport("user32.dll")] private static extern int GetSystemMetricsForDpi(int index, uint dpi);

    protected override void OnSourceInitialized(EventArgs e)
    {
        base.OnSourceInitialized(e);
        try
        {
            var h = new WindowInteropHelper(this).Handle;
            int redondo = 2; // DWMWCP_ROUND (Windows 11)
            DwmSetWindowAttribute(h, 33, ref redondo, sizeof(int));
        }
        catch { }
        AplicarModoEscuro();
    }

    private void AplicarModoEscuro()
    {
        try
        {
            var h = new WindowInteropHelper(this).Handle;
            if (h == IntPtr.Zero) return;
            int escuro = Tema.Marca.Escuro ? 1 : 0;
            DwmSetWindowAttribute(h, 20, ref escuro, sizeof(int));
        }
        catch { }
    }

    /// <summary>Maximizada sem moldura, o Windows põe parte da janela fora da tela: compensa com margem.</summary>
    private void AjustarMaximizada()
    {
        if (WindowState != WindowState.Maximized) { _raiz.Margin = new Thickness(0); return; }
        try
        {
            var dpi = (uint)Math.Round(VisualTreeHelper.GetDpi(this).PixelsPerInchX);
            double esc = dpi / 96.0;
            int pad = GetSystemMetricsForDpi(92, dpi);
            double fx = (GetSystemMetricsForDpi(32, dpi) + pad) / esc, fy = (GetSystemMetricsForDpi(33, dpi) + pad) / esc;
            _raiz.Margin = new Thickness(fx, fy, fx, fy);
        }
        catch { _raiz.Margin = new Thickness(7); }
    }
}

/// <summary>
/// Página: título, subtítulo e cartões empilhados. Espaços do padrão: título → subtítulo 4, título/subtítulo → primeiro cartão 16,
/// entre cartões 16. Margem 24 em volta.
/// </summary>
public sealed class Pagina : Pilha
{
    public Pagina()
    {
        Margin = new Thickness(Padrao.Item(0, "conteudo", "margem"), Padrao.Item(1, "conteudo", "margem"),
            Padrao.Item(2, "conteudo", "margem"), Padrao.Item(3, "conteudo", "margem"));
    }

    /// <summary>Título 22/600 e subtítulo da página.</summary>
    public Pagina Titulo(string titulo, string subtitulo = "")
    {
        Children.Add(new TextBlock { Text = titulo, Tag = "titulo" }.Estilo("Marca.TituloPagina"));
        if (subtitulo.Length > 0) Children.Add(new TextBlock { Text = subtitulo, Tag = "subtitulo" }.Estilo("Marca.Subtitulo"));
        return this;
    }

    protected override double Espaco(UIElement c, UIElement? proximo)
    {
        if (c is Cartao) return Padrao.Num("conteudo", "entre-cartoes");
        return proximo is TextBlock { Tag: "subtitulo" } ? 4 : Padrao.Num("conteudo", "titulo-ao-primeiro-cartao");
    }
}

/// <summary>
/// Pilha vertical do padrão (página e interior dos cartões): filhos de cima para baixo, largura toda, 12 entre eles.
/// Botões, caixas de marcar e opções mantêm a largura natural.
/// </summary>
public class Pilha : StackPanel
{
    protected virtual double Espaco(UIElement c, UIElement? proximo) => Padrao.Num("formulario", "entre-linhas");

    protected override void OnVisualChildrenChanged(DependencyObject? adicionado, DependencyObject? removido)
    {
        base.OnVisualChildrenChanged(adicionado, removido);
        for (int i = 0; i < Children.Count; i++)
        {
            if (Children[i] is not FrameworkElement f) continue;
            var proximo = i + 1 < Children.Count ? Children[i + 1] : null;
            f.Margin = new Thickness(0, 0, 0, proximo is null ? 0 : Espaco(f, proximo));
            if (f is Button or CheckBox or RadioButton) f.HorizontalAlignment = HorizontalAlignment.Left;
        }
    }
}

/// <summary>Cartão do padrão: superfície, borda de 1 px, raio da marca, padding 20; título opcional em rótulo de seção.</summary>
public sealed class Cartao : Border
{
    public Pilha Itens { get; } = new();
    public TextBlock? Titulo { get; }

    public Cartao(string titulo = "")
    {
        SetResourceReference(StyleProperty, "Marca.Cartao");
        Child = Itens;
        if (titulo.Length > 0)
        {
            Titulo = new TextBlock { Text = titulo.ToUpperInvariant() }.Estilo("Marca.RotuloSecao");
            Itens.Children.Add(Titulo);
        }
    }

    /// <summary>Acrescenta controles de cima para baixo.</summary>
    public Cartao Adicionar(params UIElement[] itens)
    {
        foreach (var i in itens) Itens.Children.Add(i);
        return this;
    }
}

/// <summary>Formulário do padrão: coluna de rótulos de 150 px, 12 px entre linhas, campo ocupa o resto.</summary>
public sealed class Formulario : Grid
{
    public Formulario()
    {
        ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(Padrao.Num("formulario", "coluna-de-rotulos")) });
        ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
    }

    public Formulario Linha(string rotulo, FrameworkElement campo, Button? botao = null)
    {
        int r = RowDefinitions.Count;
        RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
        double entre = Padrao.Num("formulario", "entre-linhas");
        var l = new TextBlock { Text = rotulo, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 12, entre) }.Estilo("Marca.Texto");
        SetRow(l, r);
        Children.Add(l);
        FrameworkElement celula = campo;
        if (botao != null)
        {
            var g = new Grid();
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            campo.Margin = new Thickness(0, 0, Padrao.Num("controles", "entre-botoes"), 0);
            SetColumn(botao, 1);
            g.Children.Add(campo);
            g.Children.Add(botao);
            celula = g;
        }
        if (campo is CheckBox or RadioButton) celula.HorizontalAlignment = HorizontalAlignment.Left;
        celula.Margin = new Thickness(0, 0, 0, entre);
        SetRow(celula, r);
        SetColumn(celula, 1);
        Children.Add(celula);
        return this;
    }
}

/// <summary>Fileira de botões alinhada à direita, 10 entre eles, principal por último.</summary>
public sealed class Botoes : StackPanel
{
    public Botoes(params Button[] botoes)
    {
        Orientation = Orientation.Horizontal;
        HorizontalAlignment = HorizontalAlignment.Right;
        double entre = Padrao.Num("controles", "entre-botoes");
        for (int i = 0; i < botoes.Length; i++)
        {
            botoes[i].Margin = new Thickness(i == 0 ? 0 : entre, 0, 0, 0);
            Children.Add(botoes[i]);
        }
    }
}

/// <summary>Atalhos para montar telas em código.</summary>
public static class Ext
{
    public static T Estilo<T>(this T e, string chave) where T : FrameworkElement
    {
        e.SetResourceReference(FrameworkElement.StyleProperty, chave);
        return e;
    }

    /// <summary>Botão do padrão: papel "primario", "perigo", "link" ou vazio (secundário).</summary>
    public static Button Botao(string texto, string papel = "")
    {
        var b = new Button { Content = texto };
        if (papel.Length > 0) b.Estilo(papel switch { "primario" => "Marca.Botao.Primario", "perigo" => "Marca.Botao.Perigo", "link" => "Marca.Botao.Link", _ => throw new ArgumentException(papel) });
        return b;
    }
}

/// <summary>Linha degradê da marca (2 px sob o cabeçalho; 3 px no topo dos diálogos).</summary>
public sealed class LinhaDegrade : Border
{
    public LinhaDegrade(double altura)
    {
        Height = altura;
        SetResourceReference(BackgroundProperty, "Marca.degrade");
    }
}

/// <summary>Cabeçalho escuro de borda a borda: logotipo, traço, nome do programa, ações extras e botões da janela.</summary>
public sealed class Cabecalho : Border
{
    private readonly StackPanel _extras = new() { Orientation = Orientation.Horizontal, Margin = new Thickness(0, 0, 8, 0), VerticalAlignment = VerticalAlignment.Center };
    private readonly Button _max;

    public Cabecalho(Window janela, string programa)
    {
        Height = Padrao.Num("cabecalho", "altura");
        SetResourceReference(BackgroundProperty, "Marca.cabecalho");

        var grade = new DockPanel();
        var direita = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Top };
        DockPanel.SetDock(direita, Dock.Right);
        direita.Children.Add(_extras);
        direita.Children.Add(BotaoJanela("Minimizar", Icones.Minimizar, () => janela.WindowState = WindowState.Minimized, false));
        _max = BotaoJanela("Maximizar", Icones.Maximizar, () => janela.WindowState = janela.WindowState == WindowState.Maximized ? WindowState.Normal : WindowState.Maximized, false);
        direita.Children.Add(_max);
        direita.Children.Add(BotaoJanela("Fechar", Icones.Fechar, janela.Close, true));
        janela.StateChanged += (_, _) =>
        {
            bool m = janela.WindowState == WindowState.Maximized;
            ((Path)_max.Content).Data = m ? Icones.Restaurar : Icones.Maximizar;
            _max.ToolTip = m ? "Restaurar" : "Maximizar";
        };

        var esquerda = new StackPanel { Orientation = Orientation.Horizontal, Margin = new Thickness(Padrao.Num("cabecalho", "margem-esquerda"), 0, 0, 0) };
        if (Tema.Logo is { } logo)
            esquerda.Children.Add(new Image { Source = logo, Height = Padrao.Num("cabecalho", "logotipo-altura"), VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 12, 0) });
        var traco = new Rectangle { Width = 1, Height = 16, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 12, 0) };
        traco.SetResourceReference(Shape.FillProperty, "Marca.cabecalho-traco");
        esquerda.Children.Add(traco);
        var nome = new TextBlock { Text = programa, VerticalAlignment = VerticalAlignment.Center, TextTrimming = TextTrimming.CharacterEllipsis, TextWrapping = TextWrapping.NoWrap }.Estilo("Marca.Rotulo");
        nome.SetResourceReference(TextBlock.ForegroundProperty, "Marca.texto-cabecalho");
        esquerda.Children.Add(nome);

        grade.Children.Add(direita);
        grade.Children.Add(esquerda);
        Child = grade;
    }

    /// <summary>Ação extra no cabeçalho, antes dos botões da janela (ex.: Configurações).</summary>
    public void AdicionarAcao(FrameworkElement c)
    {
        WindowChrome.SetIsHitTestVisibleInChrome(c, true);
        c.Margin = new Thickness(4, 0, 4, 0);
        _extras.Children.Add(c);
    }

    private static Button BotaoJanela(string dica, Geometry icone, Action clique, bool fechar)
    {
        var p = new Path
        {
            Data = icone, StrokeThickness = Padrao.Num("cabecalho", "botoes-janela", "traco"),
            StrokeStartLineCap = PenLineCap.Round, StrokeEndLineCap = PenLineCap.Round, StrokeLineJoin = PenLineJoin.Round,
            Width = Padrao.Num("cabecalho", "botoes-janela", "icone"), Height = Padrao.Num("cabecalho", "botoes-janela", "icone"),
            Stretch = Stretch.None, SnapsToDevicePixels = false,
        };
        p.SetResourceReference(Shape.StrokeProperty, "Marca.branco");
        var b = new Button { Content = p, ToolTip = dica }.Estilo(fechar ? "Marca.BotaoJanela.Fechar" : "Marca.BotaoJanela");
        b.Width = Padrao.Num("cabecalho", "botoes-janela", "largura");
        b.Height = Padrao.Num("cabecalho", "botoes-janela", "altura");
        WindowChrome.SetIsHitTestVisibleInChrome(b, true);
        b.Click += (_, _) => clique();
        return b;
    }
}

/// <summary>Desenhos dos botões da janela, numa caixa de 10 × 10.</summary>
internal static class Icones
{
    public static readonly Geometry Minimizar = Geometry.Parse("M0,5 L10,5");
    public static readonly Geometry Maximizar = Geometry.Parse("M0,0 L10,0 L10,10 L0,10 Z");
    public static readonly Geometry Restaurar = Geometry.Parse("M0,2 L8,2 L8,10 L0,10 Z M2,0 L10,0 L10,8");
    public static readonly Geometry Fechar = Geometry.Parse("M0,0 L10,10 M10,0 L0,10");
}

/// <summary>Rodapé escuro: status à esquerda, conta/licença e versão à direita.</summary>
public sealed class Rodape : Border
{
    public TextBlock Status { get; }
    public TextBlock Conta { get; }
    public TextBlock Versao { get; }

    public Rodape()
    {
        Height = Padrao.Num("rodape", "altura");
        SetResourceReference(BackgroundProperty, "Marca.cabecalho");
        double m = Padrao.Item(1, "conteudo", "margem");
        Padding = new Thickness(m, 0, m, 0);
        TextBlock T(string texto) => Pintar(new TextBlock { Text = texto, VerticalAlignment = VerticalAlignment.Center, TextWrapping = TextWrapping.NoWrap, TextTrimming = TextTrimming.CharacterEllipsis }.Estilo("Marca.Secundario"));
        Status = T("Pronto");
        Conta = T("");
        Conta.Margin = new Thickness(0, 0, 16, 0);
        Versao = T("v" + Atualizacao.VersaoAtual.ToString(3));
        var d = new DockPanel();
        DockPanel.SetDock(Versao, Dock.Right);
        DockPanel.SetDock(Conta, Dock.Right);
        d.Children.Add(Versao);
        d.Children.Add(Conta);
        d.Children.Add(Status);
        Child = d;
    }

    private static TextBlock Pintar(TextBlock t)
    {
        t.SetResourceReference(TextBlock.ForegroundProperty, "Marca.texto-cabecalho-suave");
        return t;
    }
}

/// <summary>Menu lateral de seções: 232 px, itens de 40, ícones de 20; item ativo com fundo suave e texto na cor de ação.</summary>
public sealed class MenuLateral : Border
{
    private readonly StackPanel _itens = new() { Margin = new Thickness(0, 16, 0, 0) };
    private readonly string _grupo = "menu" + Guid.NewGuid().ToString("N");
    public event Action<int>? Escolhido;
    public int Quantidade => _itens.Children.Count;

    public MenuLateral()
    {
        Width = Padrao.Num("menu-lateral", "largura");
        BorderThickness = new Thickness(0, 0, 1, 0);
        SetResourceReference(BackgroundProperty, "Marca.superficie");
        SetResourceReference(BorderBrushProperty, "Marca.borda");
        Child = _itens;
    }

    public void Adicionar(string texto, Geometry? icone)
    {
        int indice = _itens.Children.Count;
        object conteudo = texto;
        if (icone != null)
        {
            double tam = Padrao.Num("menu-lateral", "icone");
            var p = new Path { Data = icone, Width = tam, Height = tam, Stretch = Stretch.Uniform, StrokeThickness = 1.6, Margin = new Thickness(0, 0, 12, 0) };
            p.SetBinding(Shape.StrokeProperty, new System.Windows.Data.Binding("Foreground") { RelativeSource = new System.Windows.Data.RelativeSource(System.Windows.Data.RelativeSourceMode.FindAncestor, typeof(RadioButton), 1) });
            var sp = new StackPanel { Orientation = Orientation.Horizontal };
            sp.Children.Add(p);
            sp.Children.Add(new TextBlock { Text = texto, VerticalAlignment = VerticalAlignment.Center });
            conteudo = sp;
        }
        var item = new RadioButton { Content = conteudo, GroupName = _grupo, Height = Padrao.Num("menu-lateral", "item-altura"), IsChecked = indice == 0 }.Estilo("Marca.ItemMenu");
        item.Checked += (_, _) => Escolhido?.Invoke(indice);
        _itens.Children.Add(item);
    }
}
