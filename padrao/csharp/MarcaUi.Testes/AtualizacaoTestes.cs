using System.Text;
using System.Text.Json.Nodes;
using Org.BouncyCastle.Crypto.Generators;
using Org.BouncyCastle.Crypto.Parameters;
using Org.BouncyCastle.Crypto.Signers;
using Org.BouncyCastle.Security;
using Org.BouncyCastle.X509;
using Xunit;

namespace MarcaUi.Testes;

public class PadraoTestes
{
    [Theory]
    [InlineData("nexotool", false)]
    [InlineData("nexotool", true)]
    [InlineData("datarestore", false)]
    [InlineData("datarestore", true)]
    public void Marca_tem_todas_as_cores(string id, bool escuro)
    {
        var m = Padrao.Carregar(escuro, id);
        foreach (var nome in new[] { "cabecalho", "fundo", "superficie", "borda", "borda-campo", "texto", "texto-suave", "acao", "acao-hover", "destaque", "erro", "sucesso", "aviso" })
            Assert.True(m.Cores.ContainsKey(nome), nome);
        Assert.NotEqual(m.DegradeInicio, m.DegradeFim);
    }

    [Fact]
    public void Medidas_comuns() 
    {
        Assert.Equal(48, Padrao.Int("cabecalho", "altura"));
        Assert.Equal(1200, Padrao.Item(0, "janela", "inicial"));
        Assert.Equal(36, Padrao.Int("controles", "altura"));
    }

    [Fact]
    public void Marca_desconhecida() => Assert.Throws<ArgumentException>(() => Padrao.Carregar(false, "outra"));

    [Fact]
    public void Marca_padrao_da_compilacao_e_nexotool() => Assert.Equal("nexotool", Padrao.MarcaDaCompilacao);
}

public class AtualizacaoTestes
{
    private const string Sha = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";

    [Fact]
    public void Json_canonico_igual_ao_portal() =>
        Assert.Equal("{\"a\":{\"c\":null,\"d\":\"ã\"},\"b\":1}", Atualizacao.JsonCanonico(JsonNode.Parse("{\"b\":1,\"a\":{\"d\":\"ã\",\"c\":null}}")));

    private static (JsonObject resposta, string chave) Assinado(string versao)
    {
        var gen = new Ed25519KeyPairGenerator();
        gen.Init(new Ed25519KeyGenerationParameters(new Org.BouncyCastle.Security.SecureRandom()));
        var par = gen.GenerateKeyPair();
        var pub = Convert.ToBase64String(SubjectPublicKeyInfoFactory.CreateSubjectPublicKeyInfo(par.Public).GetDerEncoded());
        var arq = $"{{\"name\":\"X-Setup.exe\",\"url\":\"https://e/x\",\"size\":10,\"sha256\":\"{Sha}\"}}";
        var manifesto = JsonNode.Parse($"{{\"kind\":\"winportal-update-v1\",\"executable\":\"X\",\"checked_at_utc\":\"2026-12-16T00:00:00.000Z\",\"latest\":{{\"version\":\"{versao}\",\"published_at_utc\":null,\"notes_url\":\"https://n\",\"installer\":{arq},\"portable\":{arq.Replace("X-Setup.exe", "X.exe")}}}}}")!.AsObject();
        var msg = Encoding.UTF8.GetBytes(Atualizacao.JsonCanonico(manifesto));
        var s = new Ed25519Signer();
        s.Init(true, par.Private);
        s.BlockUpdate(msg, 0, msg.Length);
        var resposta = new JsonObject { ["manifest"] = manifesto, ["signature"] = Convert.ToBase64String(s.GenerateSignature()) };
        return (JsonNode.Parse(resposta.ToJsonString())!.AsObject(), pub);
    }

    [Fact]
    public void Manifesto_assinado_aceito()
    {
        var (r, chave) = Assinado("1.4.0");
        var v = Atualizacao.DoManifesto(r, "X", new Version(1, 3, 2), chave);
        Assert.NotNull(v);
        Assert.Equal(new Version(1, 4, 0), v!.Numero);
        Assert.Equal(Sha, v.Instalador.Sha256);
        Assert.Null(Atualizacao.DoManifesto(r, "X", new Version(1, 4, 0), chave));
    }

    [Fact]
    public void Manifesto_adulterado_recusado()
    {
        var (r, chave) = Assinado("1.4.0");
        r["manifest"]!["latest"]!["version"] = "9.9.9";
        Assert.Throws<ErroAtualizacao>(() => Atualizacao.DoManifesto(r, "X", new Version(1, 0, 0), chave));
    }

    [Fact]
    public void Manifesto_de_outro_programa_recusado()
    {
        var (r, chave) = Assinado("1.4.0");
        Assert.Throws<ErroAtualizacao>(() => Atualizacao.DoManifesto(r, "Y", new Version(1, 0, 0), chave));
    }

    private static string Rel(string tag, bool pre = false, bool draft = false) =>
        $"{{\"tag_name\":\"{tag}\",\"html_url\":\"u\",\"draft\":{(draft ? "true" : "false")},\"prerelease\":{(pre ? "true" : "false")},\"assets\":[{{\"name\":\"X-Setup.exe\",\"browser_download_url\":\"d\",\"size\":1,\"digest\":\"sha256:{Sha}\"}}]}}";

    [Fact]
    public void Releases_datarestore_escolhe_a_maior_estavel()
    {
        var lista = JsonNode.Parse($"[{Rel("v1.3.0")},{Rel("v2.0.0", pre: true)},{Rel("v1.5.1")},{Rel("v1.6.0", draft: true)},{Rel("lixo")}]")!.AsArray();
        var v = Atualizacao.DosReleases(lista, "X", new Version(1, 3, 2));
        Assert.Equal(new Version(1, 5, 1), v!.Numero);
        Assert.Null(v.Portatil);
        Assert.Null(Atualizacao.DosReleases(lista, "X", new Version(1, 5, 1)));
    }

    [Fact]
    public void Release_sem_digest_ignorado()
    {
        var lista = JsonNode.Parse("[{\"tag_name\":\"v2.0.0\",\"assets\":[{\"name\":\"X-Setup.exe\",\"browser_download_url\":\"d\"}]}]")!.AsArray();
        Assert.Null(Atualizacao.DosReleases(lista, "X", new Version(1, 0, 0)));
    }

    [Fact]
    public void Chave_publica_do_portal_e_valida() =>
        Assert.IsType<Ed25519PublicKeyParameters>(PublicKeyFactory.CreateKey(Convert.FromBase64String(Atualizacao.ChavePublicaPortal)));
}
