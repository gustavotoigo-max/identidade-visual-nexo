import base64
import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from marca_ui import atualizacao, marca

SHA = "a" * 64


def test_as_duas_marcas_tem_os_mesmos_campos():
    p = marca.padrao()
    nx, dr = p["marcas"]["nexotool"], p["marcas"]["datarestore"]
    assert nx.keys() == dr.keys()
    for tema in ("claro", "escuro"):
        assert nx[tema].keys() == dr[tema].keys()


def test_recursos_de_cada_marca_existem():
    for m in marca.MARCAS:
        c = marca.carregar(m)
        assert c.logo_cabecalho.is_file() and c.icone.is_file()


def test_marca_invalida(monkeypatch):
    monkeypatch.setenv("MARCA", "outra")
    with pytest.raises(ValueError):
        marca.marca_atual()


def test_json_canonico_igual_ao_portal():
    assert atualizacao.json_canonico({"b": 1, "a": {"d": "ã", "c": None}}) == '{"a":{"c":null,"d":"ã"},"b":1}'.encode()


def _assinado(manifesto):
    chave = Ed25519PrivateKey.generate()
    pub = base64.b64encode(chave.public_key().public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)).decode()
    assinatura = base64.b64encode(chave.sign(atualizacao.json_canonico(manifesto))).decode()
    return {"manifest": manifesto, "signature": assinatura}, pub


def _manifesto(versao="1.4.0"):
    arq = {"name": "X-Setup.exe", "url": "https://exemplo/x", "size": 10, "sha256": SHA}
    return {"kind": "winportal-update-v1", "executable": "X", "checked_at_utc": "2026-12-16T00:00:00.000Z",
            "latest": {"version": versao, "published_at_utc": None, "notes_url": "https://n", "installer": arq,
                       "portable": {**arq, "name": "X.exe"}}}


def test_manifesto_assinado_aceito(monkeypatch):
    resposta, pub = _assinado(_manifesto())
    monkeypatch.setattr(atualizacao, "CHAVE_PUBLICA_PORTAL", pub)
    monkeypatch.setattr(atualizacao.assinatura_valida, "__defaults__", (pub,))
    v = atualizacao.versao_do_manifesto(resposta, "X", "1.3.2")
    assert v.numero == "1.4.0" and v.instalador.sha256 == SHA
    assert atualizacao.versao_do_manifesto(resposta, "X", "1.4.0") is None


def test_manifesto_adulterado_recusado(monkeypatch):
    resposta, pub = _assinado(_manifesto())
    monkeypatch.setattr(atualizacao.assinatura_valida, "__defaults__", (pub,))
    resposta["manifest"]["latest"]["version"] = "9.9.9"
    with pytest.raises(atualizacao.ErroAtualizacao):
        atualizacao.versao_do_manifesto(resposta, "X", "1.0.0")


def test_releases_datarestore_escolhe_a_maior_estavel():
    def rel(tag, **kw):
        return {"tag_name": tag, "html_url": "u", "draft": False, "prerelease": False,
                "assets": [{"name": "X-Setup.exe", "browser_download_url": "d", "size": 1, "digest": "sha256:" + SHA}], **kw}
    rels = [rel("v1.3.0"), rel("v2.0.0", prerelease=True), rel("v1.5.1"), rel("v1.6.0", draft=True), rel("lixo")]
    v = atualizacao.versao_dos_releases(rels, "X", "1.3.2")
    assert v.numero == "1.5.1" and v.portatil is None
    assert atualizacao.versao_dos_releases(rels, "X", "1.5.1") is None


def test_release_sem_digest_ignorado():
    rels = [{"tag_name": "v2.0.0", "assets": [{"name": "X-Setup.exe", "browser_download_url": "d"}]}]
    assert atualizacao.versao_dos_releases(rels, "X", "1.0.0") is None


def test_canal_datarestore_exige_repositorio():
    with pytest.raises(ValueError):
        atualizacao.Canal.da_marca("datarestore", "X")
