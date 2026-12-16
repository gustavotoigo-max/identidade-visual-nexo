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
