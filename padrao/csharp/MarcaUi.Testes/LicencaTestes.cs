using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using MarcaUi.Licenca;
using Org.BouncyCastle.Crypto.Generators;
using Org.BouncyCastle.Crypto.Parameters;
using Org.BouncyCastle.Crypto.Signers;
using Org.BouncyCastle.X509;
using Xunit;

namespace MarcaUi.Testes;

/// <summary>Licença por e-mail e chave (mesmos casos de padrao/python/testes/test_licenca.py).</summary>
public class LicencaTestes
{
    private const string Produto = "supercopy";
    private const string Maquina = "maquina-1";
    private const string Email = "cliente@exemplo.com";
    private static readonly DateTimeOffset Inicio = new(2026, 12, 17, 12, 0, 0, TimeSpan.Zero);

    private sealed class SiteFalso(Ed25519PrivateKeyParameters chave) : IClienteSite
    {
        public Exception? Erro;
        public JsonObject? CorpoAtivar, CorpoRevalidar;
        public Func<DateTimeOffset> Agora = () => Inicio;
        public Action<JsonObject>? Mexer;
        public string ProdutoResposta = Produto, MaquinaResposta = Maquina;
        public int Revalidacoes;

        public Task<JsonObject> AtivarAsync(object corpo, CancellationToken ct = default)
        {
            CorpoAtivar = JsonSerializer.SerializeToNode(corpo)!.AsObject();
            if (Erro is not null) throw Erro;
            return Task.FromResult(Resposta(CorpoAtivar["email"]!.GetValue<string>()));
        }

        public Task<JsonObject> RevalidarAsync(object corpo, CancellationToken ct = default)
        {
            Revalidacoes++;
            CorpoRevalidar = JsonSerializer.SerializeToNode(corpo)!.AsObject();
            if (Erro is not null) throw Erro;
            return Task.FromResult(Resposta(CorpoRevalidar["email"]!.GetValue<string>()));
        }

        public JsonObject Resposta(string email)
        {
            var agora = Agora().UtcDateTime.ToString("yyyy-MM-ddTHH:mm:ss.fffZ");
            var lic = new JsonObject
            {
                ["app_id"] = Licenciamento.AppId, ["product_id"] = ProdutoResposta, ["license_id"] = "lic-1",
                ["activation_id"] = "act-1", ["email"] = email, ["machine_id"] = MaquinaResposta, ["status"] = "ACTIVE",
                ["revoked"] = false, ["issued_at_utc"] = agora, ["last_validation_utc"] = agora, ["expires_at_utc"] = null,
                ["offline_allowed"] = true, ["offline_max_days"] = 30, ["software_name"] = "Super Cópia",
            };
            Mexer?.Invoke(lic);
            var msg = Encoding.UTF8.GetBytes(Atualizacao.JsonCanonico(lic));
            var s = new Ed25519Signer();
            s.Init(true, chave);
            s.BlockUpdate(msg, 0, msg.Length);
            return new JsonObject
            {
                ["ok"] = true, ["status"] = "ACTIVE", ["license"] = lic,
                ["signature"] = Convert.ToBase64String(s.GenerateSignature()),
            };
        }
    }

    private sealed class Ambiente
    {
        public DateTimeOffset Agora = Inicio;
        public readonly ArquivoNaMemoria Arquivo = new();
        public readonly SiteFalso Site;
        public readonly string ChavePublica;

        public Ambiente()
        {
            var gen = new Ed25519KeyPairGenerator();
            gen.Init(new Ed25519KeyGenerationParameters(new Org.BouncyCastle.Security.SecureRandom()));
            var par = gen.GenerateKeyPair();
            ChavePublica = Convert.ToBase64String(SubjectPublicKeyInfoFactory.CreateSubjectPublicKeyInfo(par.Public).GetDerEncoded());
            Site = new SiteFalso((Ed25519PrivateKeyParameters)par.Private);
            Site.Agora = () => Agora;
        }

        public LicencaSite Nova(string maquina = Maquina) =>
            new(Produto, "Super Cópia", "1.0.1", Site, Arquivo, maquina, () => Agora, ChavePublica);
    }

    [Fact]
    public async Task Ativa_com_o_contrato_do_site_e_guarda()
    {
        var a = new Ambiente();
        var l = a.Nova();
        var st = await l.AtivarAsync("  Cliente@Exemplo.com ", " win-abcd-efgh ");
        Assert.Equal(EstadoLicenca.Autorizado, st.Estado);
        var c = a.Site.CorpoAtivar!;
        Assert.Equal(Licenciamento.AppId, c["app_id"]!.GetValue<string>());
        Assert.Equal(Produto, c["software"]!.GetValue<string>());
        Assert.Equal(Email, c["email"]!.GetValue<string>());
        Assert.Equal("WIN-ABCD-EFGH", c["license_key"]!.GetValue<string>());
        Assert.Equal(Maquina, c["machine_id"]!.GetValue<string>());
        Assert.Equal("1.0.1", c["software_version"]!.GetValue<string>());
        Assert.NotNull(a.Arquivo.Carregar());
        Assert.Equal(Email, l.Email);

        var outra = a.Nova();
        Assert.Equal(EstadoLicenca.Autorizado, (await outra.RetomarAsync(revalidarEmFundo: false)).Estado);
        Assert.Equal("lic-1", a.Site.CorpoRevalidar!["license_id"]!.GetValue<string>());
    }

    [Theory]
    [InlineData("", "WIN-1", "EMAIL")]
    [InlineData("sem-arroba", "WIN-1", "EMAIL")]
    [InlineData(Email, " ", "CHAVE")]
    public async Task Confere_os_campos_antes_de_chamar_o_site(string email, string chave, string codigo)
    {
        var a = new Ambiente();
        var st = await a.Nova().AtivarAsync(email, chave);
        Assert.Equal(codigo, st.Codigo);
        Assert.Null(a.Site.CorpoAtivar);
    }

    [Fact]
    public async Task Recusa_e_falta_de_rede_na_ativacao()
    {
        var a = new Ambiente();
        a.Site.Erro = new Recusa("INVALID_LICENSE_KEY", ClienteSite.Mensagens["INVALID_LICENSE_KEY"]);
        var st = await a.Nova().AtivarAsync(Email, "WIN-1");
        Assert.Equal(EstadoLicenca.Ativar, st.Estado);
        Assert.Contains("Minha conta", st.Mensagem);
        a.Site.Erro = new SemComunicacao("x");
        st = await a.Nova().AtivarAsync(Email, "WIN-1");
        Assert.Equal("NETWORK", st.Codigo);
        Assert.Null(a.Arquivo.Carregar());
    }

    [Fact]
    public async Task Recusa_resposta_com_assinatura_de_outra_chave()
    {
        var a = new Ambiente();
        var l = new LicencaSite(Produto, "X", "1.0.0", a.Site, a.Arquivo, Maquina, () => a.Agora, Licenciamento.ChavePublicaSite);
        var st = await l.AtivarAsync(Email, "WIN-1");
        Assert.Equal(EstadoLicenca.Ativar, st.Estado);
        Assert.Equal("LOCAL", st.Codigo);
        Assert.Null(a.Arquivo.Carregar());
    }

    [Fact]
    public async Task Recusa_licenca_de_outro_produto_ou_computador()
    {
        var a = new Ambiente();
        a.Site.ProdutoResposta = "hexcompare";
        Assert.Contains("outro programa", (await a.Nova().AtivarAsync(Email, "WIN-1")).Mensagem);
        a.Site.ProdutoResposta = Produto;
        a.Site.MaquinaResposta = "outra";
        Assert.Contains("outro computador", (await a.Nova().AtivarAsync(Email, "WIN-1")).Mensagem);
    }

    [Fact]
    public async Task Sem_internet_continua_liberada_ate_30_dias()
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new SemComunicacao("x");
        a.Agora = Inicio.AddDays(29);
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        a.Agora = Inicio.AddDays(31);
        Assert.Equal(EstadoLicenca.SemComunicacao, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        Assert.NotNull(a.Arquivo.Carregar());   // não perde a licença: volta quando houver internet
        a.Site.Erro = null;
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
    }

    [Fact]
    public async Task Revalidacao_renova_o_prazo()
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Agora = Inicio.AddDays(20);
        await a.Nova().RetomarAsync(revalidarEmFundo: false);
        a.Site.Erro = new SemComunicacao("x");
        a.Agora = Inicio.AddDays(45);
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
    }

    [Theory]
    [InlineData("LICENSE_REVOKED")]
    [InlineData("INVALID_ACTIVATION")]
    public async Task Recusa_definitiva_apaga_e_pede_a_chave(string codigo)
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new Recusa(codigo, "recusada");
        var st = await a.Nova().RetomarAsync(revalidarEmFundo: false);
        Assert.Equal(EstadoLicenca.Ativar, st.Estado);
        Assert.Null(a.Arquivo.Carregar());
    }

    [Fact]
    public async Task Recusa_passageira_nao_apaga()
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new Recusa("RATE_LIMITED", "devagar");
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        Assert.NotNull(a.Arquivo.Carregar());
    }

    [Fact]
    public async Task Licenca_salva_de_outro_computador_ou_vencida_pede_a_chave()
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        // outro computador: sem internet não libera nem apaga; o site recusa: apaga e pede a chave
        a.Site.Erro = new SemComunicacao("x");
        Assert.Equal(EstadoLicenca.SemComunicacao, (await a.Nova("maquina-2").RetomarAsync(revalidarEmFundo: false)).Estado);
        Assert.NotNull(a.Arquivo.Carregar());
        a.Site.Erro = new Recusa("MACHINE_MISMATCH", "outro");
        var st = await a.Nova("maquina-2").RetomarAsync(revalidarEmFundo: false);
        Assert.Equal(EstadoLicenca.Ativar, st.Estado);
        Assert.Null(a.Arquivo.Carregar());
        a.Site.Erro = null;

        a.Site.Mexer = lic => lic["expires_at_utc"] = Inicio.AddDays(1).UtcDateTime.ToString("o");
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().AtivarAsync(Email, "WIN-1")).Estado);
        a.Site.Erro = new SemComunicacao("x");
        a.Agora = Inicio.AddDays(2);
        Assert.Contains("venceu", (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Mensagem);
    }

    private static readonly Identidade Ident = new(Maquina, "legado-1",
        new Dictionary<string, string> { ["guid"] = new string('g', 64), ["board"] = new string('b', 64) });

    private static LicencaSite ComIdentidade(Ambiente a) =>
        new(Produto, "Super Cópia", "1.0.1", a.Site, a.Arquivo, null, () => a.Agora, a.ChavePublica, Ident);

    [Fact]
    public async Task Licenca_antiga_migra_para_o_id_novo()
    {
        var a = new Ambiente();
        a.Site.MaquinaResposta = "legado-1";
        await a.Nova("legado-1").AtivarAsync(Email, "WIN-1");   // licença salva por uma versão antiga
        a.Site.MaquinaResposta = Maquina;
        Assert.Equal(EstadoLicenca.Autorizado, (await ComIdentidade(a).RetomarAsync(revalidarEmFundo: false)).Estado);
        var c = a.Site.CorpoRevalidar!;
        Assert.Equal(Maquina, c["machine_id"]!.GetValue<string>());
        Assert.Equal("legado-1", c["legacy_machine_id"]!.GetValue<string>());
        Assert.Equal(new string('b', 64), c["machine_components"]!["board"]!.GetValue<string>());
        Assert.Contains(Maquina, a.Arquivo.Carregar());
    }

    [Fact]
    public async Task Licenca_antiga_vale_sem_internet_dentro_do_prazo()
    {
        var a = new Ambiente();
        a.Site.MaquinaResposta = "legado-1";
        await a.Nova("legado-1").AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new SemComunicacao("x");
        var l = ComIdentidade(a);
        Assert.Equal(EstadoLicenca.Autorizado, (await l.RetomarAsync()).Estado);
        Assert.True(l.Confirmar());
    }

    [Fact]
    public async Task Validade_do_site_vale_mais_que_a_conta_local()
    {
        var a = new Ambiente();
        a.Site.Mexer = lic =>
        {
            lic["server_time_utc"] = a.Agora.UtcDateTime.ToString("o");
            lic["valid_until_utc"] = a.Agora.AddDays(3).UtcDateTime.ToString("o");
        };
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new SemComunicacao("x");
        a.Agora = Inicio.AddDays(2);
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        a.Agora = Inicio.AddDays(4);
        Assert.Equal(EstadoLicenca.SemComunicacao, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
    }

    [Fact]
    public async Task Relogio_voltado_pede_internet()
    {
        var a = new Ambiente();
        await a.Nova().AtivarAsync(Email, "WIN-1");
        a.Site.Erro = new SemComunicacao("x");
        a.Agora = Inicio.AddDays(10);
        Assert.Equal(EstadoLicenca.Autorizado, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        a.Agora = Inicio.AddDays(9);   // ainda depois da última conferência, mas antes do maior horário visto
        Assert.Equal(EstadoLicenca.SemComunicacao, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
        a.Agora = Inicio.AddDays(-3);  // antes da hora do site
        Assert.Equal(EstadoLicenca.SemComunicacao, (await a.Nova().RetomarAsync(revalidarEmFundo: false)).Estado);
    }

    [Fact]
    public async Task Confirmar_sem_rede()
    {
        var a = new Ambiente();
        var l = a.Nova();
        Assert.False(l.Confirmar());
        await l.AtivarAsync(Email, "WIN-1");
        var n = a.Site.Revalidacoes;
        Assert.True(l.Confirmar());
        Assert.Equal(n, a.Site.Revalidacoes);
        a.Agora = Inicio.AddDays(40);
        Assert.False(l.Confirmar());
        Assert.False(l.Autorizada);
    }

    [Fact]
    public void Uuid_da_tabela_smbios()
    {
        var u = Enumerable.Range(0, 16).Select(i => (byte)i).ToArray();
        var tipo0 = new byte[] { 0, 0x18, 0, 0 }.Concat(new byte[0x14]).Concat("BIOS\0\0"u8.ToArray()).ToArray();
        var tipo1 = new byte[] { 1, 0x1B, 1, 0 }.Concat(new byte[4]).Concat(u).Concat(new byte[3]).Concat(new byte[] { 0, 0 }).ToArray();
        Assert.Equal(Convert.ToHexString(u), Computador.UuidSmbios(tipo0.Concat(tipo1).ToArray()));
        var vazio = new byte[] { 1, 0x1B, 1, 0 }.Concat(new byte[4]).Concat(Enumerable.Repeat((byte)0xFF, 16)).Concat(new byte[5]).ToArray();
        Assert.Null(Computador.UuidSmbios(tipo0.Concat(vazio).ToArray()));
        Assert.Null(Computador.UuidSmbios(ReadOnlySpan<byte>.Empty));
        var ident = Computador.Identidade();
        Assert.Equal(64, ident.Id.Length);
        Assert.NotEqual(ident.Id, ident.Legado);
        Assert.Contains("guid", ident.Pecas!.Keys);
        if (OperatingSystem.IsWindows())
        {
            // no Windows as três peças precisam ser lidas (placa-mãe pela tabela SMBIOS, série do volume)
            Assert.Contains("board", ident.Pecas.Keys);
            Assert.Contains("disk", ident.Pecas.Keys);
        }
        // o CI compara com o Python (marca_ui/licenca.py precisa chegar ao mesmo id)
        if (Environment.GetEnvironmentVariable("IDENTIDADE_SAIDA") is { Length: > 0 } saida)
            File.WriteAllText(saida, JsonSerializer.Serialize(new { id = ident.Id, legado = ident.Legado, pecas = ident.Pecas }));
    }

    [Fact]
    public async Task Arquivo_corrompido_pede_a_chave()
    {
        var a = new Ambiente();
        a.Arquivo.Salvar("{nao é json");
        Assert.Equal(EstadoLicenca.Ativar, (await a.Nova().RetomarAsync()).Estado);
    }

    [Fact]
    public async Task Remover_esquece_a_licenca()
    {
        var a = new Ambiente();
        var l = a.Nova();
        await l.AtivarAsync(Email, "WIN-1");
        l.Remover();
        Assert.False(l.Autorizada);
        Assert.Null(a.Arquivo.Carregar());
    }

    [Fact]
    public void Enderecos_do_site()
    {
        Assert.Equal("https://www.nexotool.com.br/pt/solucoes/supercopy", Licenciamento.PaginaDoProduto("supercopy"));
        Assert.Equal("https://www.nexotool.com.br/pt/dashboard", Licenciamento.PaginaDaConta);
        Assert.Equal(64, Computador.Id().Length);
    }

    [Fact]
    public void Arquivo_no_disco_ida_e_volta()
    {
        var pasta = Path.Combine(Path.GetTempPath(), "marcaui-lic-" + Guid.NewGuid().ToString("N"));
        try
        {
            var arq = new ArquivoLicenca(Path.Combine(pasta, "x.dat"), "x");
            Assert.Null(arq.Carregar());
            arq.Salvar("{\"a\":1}");
            Assert.Equal("{\"a\":1}", arq.Carregar());
            arq.Apagar();
            Assert.Null(arq.Carregar());
        }
        finally { try { Directory.Delete(pasta, true); } catch { } }
    }
}
