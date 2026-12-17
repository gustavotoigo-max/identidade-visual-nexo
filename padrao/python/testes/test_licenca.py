"""Regras da licença (marca_ui.licenca) sem rede: um site de mentira assina as respostas como o win-portal."""
import base64
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from marca_ui import licenca as L

AGORA = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
CHAVE_PRIVADA = Ed25519PrivateKey.generate()
CHAVE_PUBLICA = base64.b64encode(CHAVE_PRIVADA.public_key().public_bytes(
    serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).decode()
COMPUTADOR = "c" * 64


def utc(d):
    return d.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def resposta(produto="supercopy", maquina=COMPUTADOR, quando=AGORA, assinar=CHAVE_PRIVADA, **extra):
    lic = {"license_id": "L1", "activation_id": "A1", "app_id": L.APP_ID, "product_id": produto,
           "software": "SuperCopy", "email": "cliente@exemplo.com", "license_key_sha256": "x", "machine_id": maquina,
           "software_version": "1.0.0", "issued_at_utc": utc(quando), "expires_at_utc": None,
           "last_validation_utc": utc(quando), "last_server_validation_utc": utc(quando), "status": "ACTIVE",
           "revoked": False, "revoked_at_utc": None, "offline_allowed": True, "offline_max_days": 30,
           "features": ["core"], "nome": "Ação"}
    lic.update(extra)
    assinatura = base64.b64encode(assinar.sign(L.json_canonico(lic))).decode()
    return {"ok": True, "status": "ACTIVE", "message": "Licenca valida.", "license": lic, "signature": assinatura}


class Site:
    def __init__(self):
        self.respostas = {"ativar": resposta(), "revalidar": resposta()}
        self.chamadas = []

    def _r(self, nome, corpo):
        self.chamadas.append((nome, corpo))
        r = self.respostas[nome]
        if isinstance(r, Exception):
            raise r
        return r

    def ativar(self, corpo):
        return self._r("ativar", corpo)

    def revalidar(self, corpo):
        return self._r("revalidar", corpo)


class Arquivo(L.ArquivoLicenca):
    def __init__(self, valor=None):
        self.valor = valor

    def carregar(self):
        return self.valor

    def salvar(self, r):
        self.valor = r

    def apagar(self):
        self.valor = None


def nova(site=None, arquivo=None, agora=AGORA):
    return L.Licenca("supercopy", "SuperCopy", "1.0.0", cliente=site or Site(), arquivo=arquivo or Arquivo(),
                     computador=COMPUTADOR, agora=lambda: agora, chave_publica=CHAVE_PUBLICA)


def test_licenca_so_na_nexotool(monkeypatch):
    monkeypatch.setattr(L, "marca_atual", lambda: "datarestore")
    assert not L.exigida()
    monkeypatch.setattr(L, "marca_atual", lambda: "nexotool")
    assert L.exigida()


def test_json_canonico_igual_ao_do_site():
    assert L.json_canonico({"b": 1, "a": {"d": None, "c": "Ação"}}) == '{"a":{"c":"Ação","d":null},"b":1}'.encode()


def test_sem_licenca_pede_a_chave():
    st = nova().retomar()
    assert st.estado == L.ATIVAR and not st.codigo


def test_ativar_envia_o_contrato_e_salva():
    site, arq = Site(), Arquivo()
    lic = nova(site, arq)
    st = lic.ativar(" Cliente@Exemplo.com ", "win-aaaa-bbbb-cccc-dddd")
    assert st.estado == L.AUTORIZADO and lic.autorizada and lic.email == "cliente@exemplo.com"
    nome, corpo = site.chamadas[0]
    assert nome == "ativar"
    assert corpo["software"] == "supercopy" and corpo["app_id"] == L.APP_ID
    assert corpo["license_key"] == "WIN-AAAA-BBBB-CCCC-DDDD" and corpo["email"] == "cliente@exemplo.com"
    assert corpo["machine_id"] == COMPUTADOR
    assert arq.valor["license"]["license_id"] == "L1"


@pytest.mark.parametrize("email,chave,codigo", [("sem-arroba", "WIN-1", "EMAIL"), ("a@b.com", " ", "CHAVE")])
def test_ativar_confere_os_campos(email, chave, codigo):
    site = Site()
    st = nova(site).ativar(email, chave)
    assert st.estado == L.ATIVAR and st.codigo == codigo and not site.chamadas


def test_ativar_recusada_mostra_a_mensagem():
    site = Site()
    site.respostas["ativar"] = L.Recusa("ACTIVATION_LIMIT_REACHED", L.MENSAGENS["ACTIVATION_LIMIT_REACHED"])
    st = nova(site).ativar("a@b.com", "WIN-1")
    assert st.estado == L.ATIVAR and "Minha conta" in st.mensagem


def test_ativar_sem_internet():
    site = Site()
    site.respostas["ativar"] = L.SemComunicacao("offline")
    st = nova(site).ativar("a@b.com", "WIN-1")
    assert st.estado == L.ATIVAR and st.codigo == "NETWORK"


@pytest.mark.parametrize("ruim", [
    resposta(assinar=Ed25519PrivateKey.generate()),
    resposta(produto="hexcompare"),
    resposta(maquina="outro"),
])
def test_ativar_rejeita_resposta_que_nao_vale(ruim):
    site, arq = Site(), Arquivo()
    site.respostas["ativar"] = ruim
    st = nova(site, arq).ativar("cliente@exemplo.com", "WIN-1")
    assert st.estado == L.ATIVAR and arq.valor is None


def test_abre_com_a_licenca_salva_e_revalida():
    site, arq = Site(), Arquivo(resposta(quando=AGORA - timedelta(days=3)))
    st = nova(site, arq).retomar(revalidar_em_fundo=False)
    assert st.estado == L.AUTORIZADO
    nome, corpo = site.chamadas[0]
    assert nome == "revalidar" and corpo["license_id"] == "L1" and corpo["activation_id"] == "A1"
    assert arq.valor["license"]["last_validation_utc"] == utc(AGORA)


def test_sem_internet_dentro_do_prazo_continua_liberado():
    site, arq = Site(), Arquivo(resposta(quando=AGORA - timedelta(days=29)))
    site.respostas["revalidar"] = L.SemComunicacao("offline")
    assert nova(site, arq).retomar(revalidar_em_fundo=False).estado == L.AUTORIZADO


def test_sem_internet_fora_do_prazo_bloqueia_sem_apagar():
    site, arq = Site(), Arquivo(resposta(quando=AGORA - timedelta(days=31)))
    site.respostas["revalidar"] = L.SemComunicacao("offline")
    st = nova(site, arq).retomar()
    assert st.estado == L.SEM_COMUNICACAO and arq.valor is not None


@pytest.mark.parametrize("codigo", ["LICENSE_REVOKED", "INVALID_ACTIVATION", "LICENSE_EXPIRED"])
def test_recusa_definitiva_apaga_e_pede_a_chave(codigo):
    site, arq = Site(), Arquivo(resposta())
    site.respostas["revalidar"] = L.Recusa(codigo, "x")
    st = nova(site, arq).retomar(revalidar_em_fundo=False)
    assert st.estado == L.ATIVAR and arq.valor is None


def test_licenca_salva_de_outro_computador_e_apagada():
    site, arq = Site(), Arquivo(resposta(maquina="outro"))
    st = nova(site, arq).retomar()
    assert st.estado == L.ATIVAR and arq.valor is None and not site.chamadas


def test_licenca_vencida_e_apagada():
    arq = Arquivo(resposta(expires_at_utc=utc(AGORA - timedelta(days=1))))
    assert nova(arquivo=arq).retomar().estado == L.ATIVAR and arq.valor is None


def test_remover():
    arq = Arquivo(resposta())
    lic = nova(arquivo=arq)
    lic.retomar(revalidar_em_fundo=False)
    lic.remover()
    assert not lic.autorizada and arq.valor is None


def test_paginas_do_site(monkeypatch):
    monkeypatch.delenv("NEXOTOOL_SITE", raising=False)
    assert L.pagina_do_produto("supercopy") == "https://www.nexotool.com.br/pt/solucoes/supercopy"
    assert L.pagina_da_conta() == "https://www.nexotool.com.br/pt/dashboard"
    assert L.site() == "https://win-portal.vercel.app"
    monkeypatch.setenv("NEXOTOOL_SITE", "https://teste.local/")
    assert L.pagina_da_conta() == "https://teste.local/pt/dashboard"
