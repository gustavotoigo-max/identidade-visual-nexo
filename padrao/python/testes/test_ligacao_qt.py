"""A biblioteca roda em PyQt5 e em PySide6 (MARCA_UI_QT escolhe; o CI testa as duas)."""
import os

from marca_ui import _qt


def test_ligacao_escolhida():
    pedido = os.environ.get("MARCA_UI_QT")
    assert _qt.LIGACAO == (pedido or _qt.LIGACAO)
    assert _qt.LIGACAO in ("pyqt5", "pyside6")
    modulo = "PySide6" if _qt.LIGACAO == "pyside6" else "PyQt5"
    assert _qt.QtWidgets.__name__.startswith(modulo)


def test_janela_abre_na_ligacao(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", "offscreen"))
    from marca_ui import Cartao, JanelaPadrao, aplicar_tema

    app = _qt.QtWidgets.QApplication.instance() or _qt.QtWidgets.QApplication([])
    for escuro in (False, True):
        m = aplicar_tema(app, escuro=escuro)
        janela = JanelaPadrao(m, "Teste", "1.0.0")
        janela.conteudo.addWidget(Cartao(m, "Entrada"))
        janela.adicionar_secao("Um")
        janela.adicionar_secao("Dois")
        assert janela.menu.isVisibleTo(janela)
        assert janela.rodape is not None
        janela.close()


def test_verificar_atualizacoes_pelo_rodape(monkeypatch):
    """O botão do rodapé consulta na hora: avisa quando não há versão nova, volta a mostrar a dispensada
    com "Depois" e avisa quando não há conexão. Sem canal (ou fora do executável publicado), não aparece."""
    import sys
    import time

    monkeypatch.setenv("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", "offscreen"))
    from marca_ui import JanelaPadrao, aplicar_tema, atualizacao
    from marca_ui.janela import Rodape

    app = _qt.QtWidgets.QApplication.instance() or _qt.QtWidgets.QApplication([])
    m = aplicar_tema(app, escuro=False)
    canal = atualizacao.Canal("nexotool", "Teste")
    respostas = []

    def consulta_simulada(_canal, _atual):
        r = respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    monkeypatch.setattr(atualizacao, "verificar", consulta_simulada)
    monkeypatch.setattr(atualizacao, "limpar_versao_anterior", lambda: None)

    sem_canal = JanelaPadrao(m, "Teste", "1.0.0")
    assert not sem_canal.rodape.bt_verificar.isVisibleTo(sem_canal)
    sem_canal.close()
    fora_do_exe = JanelaPadrao(m, "Teste", "1.0.0", canal)
    assert not fora_do_exe.rodape.bt_verificar.isVisibleTo(fora_do_exe)
    fora_do_exe.close()

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    janela = JanelaPadrao(m, "Teste", "1.0.0", canal)
    botao, faixa = janela.rodape.bt_verificar, janela.faixa_atualizacao
    assert botao.isVisibleTo(janela) and botao.text() == Rodape.TEXTO_VERIFICAR

    def clicar_e_esperar():
        botao.click()
        fim = time.time() + 5
        while (respostas or faixa._consultando or botao.text() == "Verificando…") and time.time() < fim:
            app.processEvents()
            time.sleep(0.01)
        app.processEvents()

    respostas.append(None)
    clicar_e_esperar()
    assert botao.text() == Rodape.RESPOSTAS["atual"] and not botao.isEnabled()
    assert not faixa.isVisibleTo(janela)
    janela.rodape._restaurar()
    assert botao.text() == Rodape.TEXTO_VERIFICAR and botao.isEnabled()

    nova = atualizacao.Versao("2.0.0", "", atualizacao.Arquivo("Teste-Setup.exe", "https://exemplo.invalid/x", 1, "0" * 64))
    faixa._dispensada = "2.0.0"  # o usuário tinha clicado em "Depois"
    respostas.append(nova)
    clicar_e_esperar()
    assert faixa.isVisibleTo(janela) and "2.0.0" in faixa.mensagem.text()
    assert botao.text() == Rodape.TEXTO_VERIFICAR and botao.isEnabled()

    respostas.append(OSError("sem internet"))
    clicar_e_esperar()
    assert botao.text() == Rodape.RESPOSTAS["falhou"]
    janela.close()
