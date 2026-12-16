"""Regras da licença (marca_ui.licenca) sem rede: um servidor de mentira responde no lugar do NPAPcore."""
import threading

import pytest

from marca_ui import licenca as L


class Relogio:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class ArmazemMemoria(L.ArmazemToken):
    def __init__(self, valor=None):
        self.valor = valor

    def carregar(self):
        return self.valor

    def salvar(self, refresh):
        self.valor = refresh

    def limpar(self):
        self.valor = None


class Servidor:
    """Responde como o NPAPcore; `falhas[nome]` = ErroNpap a lançar naquela chamada."""

    def __init__(self):
        self.falhas = {}
        self.ultimo_conflito = None
        self.chamadas = []

    def _talvez(self, nome):
        self.chamadas.append(nome)
        if nome in self.falhas:
            raise self.falhas[nome]

    def renovar(self, refresh, aparelho):
        self._talvez("renovar")
        return L.Tokens("acesso", 600, "refresh-novo", 300)

    def abrir_sessao(self, acesso):
        self._talvez("abrir_sessao")
        return L.Sessao("s1", 1, 60)

    def pedir_codigo(self, aparelho, rotulo):
        self._talvez("pedir_codigo")
        return L.PedidoLogin("dc", "ABCD-EFGH", "https://site/ativar", "https://site/ativar?c=ABCD-EFGH", 600, 1)

    def consultar_token(self, dc, aparelho):
        self._talvez("consultar_token")
        return L.Tokens("acesso", 600, "refresh-login", 300)

    def sinal_de_vida(self, acesso, s):
        self._talvez("sinal_de_vida")

    def fechar_sessao(self, acesso, s, tempo=3):
        self._talvez("fechar_sessao")

    def sair(self, acesso, tempo=5):
        self._talvez("sair")


def _guarda(refresh=None):
    srv, arm, rel = Servidor(), ArmazemMemoria(refresh), Relogio()
    g = L.GuardaLicenca(srv, arm, ("id", "PC-01"), "NexoVideo", relogio=rel)
    return g, srv, arm, rel


def test_interpretar_endereco():
    assert L.interpretar("192.168.0.50:5080") == "http://192.168.0.50:5080/"
    assert L.interpretar(" https://x.ts.net ") == "https://x.ts.net/"
    assert L.interpretar("ftp://x") is None
    assert L.interpretar("") is None


def test_licenca_so_na_nexotool(monkeypatch):
    monkeypatch.setenv("MARCA", "nexotool")
    assert L.exigida()
    monkeypatch.setenv("MARCA", "datarestore")
    assert not L.exigida()


def test_sem_acesso_salvo_pede_login():
    g, srv, _, _ = _guarda()
    assert g.retomar().estado == L.ENTRAR
    assert not g.autorizada
    assert srv.chamadas == []


def test_retoma_e_abre_sessao():
    g, _, arm, _ = _guarda("refresh-antigo")
    vistos = []
    g.ao_mudar = vistos.append
    try:
        assert g.retomar().estado == L.AUTORIZADO
        assert g.autorizada
        assert arm.valor == "refresh-novo"
        assert vistos[-1].estado == L.AUTORIZADO
    finally:
        g.fechar()


def test_acesso_vence_sem_renovar():
    g, _, _, rel = _guarda("r")
    try:
        g.retomar()
        rel.t += 600  # passou da validade (10 min menos a margem)
        assert not g.autorizada
    finally:
        g.fechar()


def test_sem_rede_na_abertura_nao_libera():
    g, srv, arm, _ = _guarda("r")
    srv.falhas["renovar"] = L.ErroNpap(0, "NETWORK", "sem rede")
    assert g.retomar().estado == L.SEM_COMUNICACAO
    assert not g.autorizada
    assert arm.valor == "r"  # mantém o acesso salvo para tentar de novo


def test_conta_em_uso():
    g, srv, _, _ = _guarda("r")
    srv.falhas["abrir_sessao"] = L.ErroNpap(409, "SESSION_ALREADY_ACTIVE", "em uso")
    srv.ultimo_conflito = L.Conflito("PC-LOJA", None)
    st = g.retomar()
    assert st.estado == L.CONFLITO and "PC-LOJA" in st.mensagem


@pytest.mark.parametrize("codigo,estado", [
    ("NO_LICENSE", L.NEGADO), ("DEVICE_LIMIT_REACHED", L.NEGADO), ("DEVICE_REVOKED", L.NEGADO),
    ("REFRESH_TOKEN_REUSED", L.ENTRAR), ("TOKEN_REVOKED", L.ENTRAR),
])
def test_recusas_apagam_o_acesso(codigo, estado):
    g, srv, arm, _ = _guarda("r")
    srv.falhas["renovar"] = L.ErroNpap(403, codigo, "recusado")
    assert g.retomar().estado == estado
    assert arm.valor is None


def test_sem_licenca_cita_o_programa():
    g, srv, _, _ = _guarda("r")
    srv.falhas["abrir_sessao"] = L.ErroNpap(403, "NO_LICENSE", "x")
    assert "NexoVideo" in g.retomar().mensagem


def test_login_pelo_navegador():
    g, _, arm, _ = _guarda()
    pedido = g.iniciar_login()
    assert pedido.user_code == "ABCD-EFGH"
    try:
        assert g.concluir_login(pedido).estado == L.AUTORIZADO
        assert arm.valor == "refresh-login"
    finally:
        g.fechar()


def test_login_cancelado():
    g, srv, _, _ = _guarda()
    srv.falhas["consultar_token"] = L.ErroNpap(400, "AUTHORIZATION_PENDING", "aguardando")
    cancelar = threading.Event()
    cancelar.set()
    assert g.concluir_login(g.iniciar_login(), cancelar) is None


def test_sair_da_conta():
    g, srv, arm, _ = _guarda("r")
    g.retomar()
    g.sair()
    assert arm.valor is None and g.situacao.estado == L.ENTRAR and "sair" in srv.chamadas
