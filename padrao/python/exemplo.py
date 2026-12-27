"""Janela de exemplo do padrão. `MARCA=datarestore python exemplo.py escuro [licenca]`"""
import sys

from PyQt5 import QtWidgets

from marca_ui import Cartao, Formulario, JanelaPadrao, aplicar_tema


def montar(escuro=None, marca=None, com_licenca=False):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    m = aplicar_tema(app, escuro=escuro, marca=marca)
    j = JanelaPadrao(m, programa="Programa de Exemplo", versao="1.3.2")
    lay = j.adicionar_secao("Recuperação")
    j.adicionar_secao("Configurações")
    j.titulo_pagina("Recuperar arquivos", "Escolha a pasta de origem e o destino. Nada é alterado na origem.", lay)

    entrada = Cartao(m, "Entrada")
    form = Formulario(m)
    linha = QtWidgets.QHBoxLayout()
    linha.setSpacing(m.comum["controles"]["entre-botoes"])
    linha.addWidget(QtWidgets.QLineEdit(r"E:\Clientes\2026\Disco 01"))
    linha.addWidget(QtWidgets.QPushButton("Escolher…"))
    form.linha("Pasta de origem", linha)
    combo = QtWidgets.QComboBox()
    combo.addItems(["Rápida", "Completa"])
    form.linha("Modo", combo)
    form.linha("", QtWidgets.QCheckBox("Abrir a pasta ao terminar"))
    entrada.layout_.addLayout(form)
    botoes = QtWidgets.QHBoxLayout()
    botoes.addStretch(1)
    botoes.addWidget(QtWidgets.QPushButton("Cancelar"))
    botoes.addWidget(QtWidgets.QPushButton("Iniciar", objectName="primario"))
    entrada.layout_.addLayout(botoes)
    lay.addWidget(entrada)

    prog = Cartao(m, "Progresso")
    barra = QtWidgets.QProgressBar()
    barra.setValue(62)
    prog.layout_.addWidget(barra)
    prog.layout_.addWidget(QtWidgets.QLabel("1.248 de 2.010 arquivos verificados · 12 reparados", objectName="secundario"))
    lay.addWidget(prog)

    res = Cartao(m, "Resultados")
    log = QtWidgets.QPlainTextEdit("17:02:11  Lendo índice…\n17:02:14  12 arquivos reparados\n17:02:15  Relatório salvo em E:\\saida\\relatorio.html", objectName="log")
    log.setFixedHeight(96)
    res.layout_.addWidget(log)
    lay.addWidget(res)
    lay.addStretch(1)

    j.faixa_atualizacao.mensagem.setText("Nova versão 1.4.0 do Programa de Exemplo disponível (você usa a 1.3.2).")
    j.faixa_atualizacao.show()
    j.rodape.bt_verificar.show()  # no programa publicado aparece sozinho; aqui só para a captura
    j.rodape.status.setText("Verificando arquivos…")
    j.rodape.conta.setText("Licença ativa")
    if com_licenca:
        j.exigir_licenca("exemplo")  # só aparece na marca Nexotool
    return app, j


if __name__ == "__main__":
    escuro = True if "escuro" in sys.argv else (False if "claro" in sys.argv else None)
    app, janela = montar(escuro, com_licenca="licenca" in sys.argv)
    janela.show()
    sys.exit(app.exec_())
