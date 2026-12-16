"""Gera as capturas do exemplo nas duas marcas e nos dois temas (QT_QPA_PLATFORM=offscreen)."""
import sys
import time
from pathlib import Path

from PyQt5 import QtWidgets

import exemplo

saida = Path(sys.argv[1] if len(sys.argv) > 1 else "capturas")
saida.mkdir(exist_ok=True)
app = QtWidgets.QApplication(sys.argv)
for marca in ("nexotool", "datarestore"):
    for escuro in (False, True):
        _, j = exemplo.montar(escuro, marca)
        j.resize(1200, 800)
        j.show()
        app.processEvents()
        j.grab().save(str(saida / f"exemplo-{marca}-{'escuro' if escuro else 'claro'}.png"))
        j.close()
# painel de licença (só na Nexotool): sem acesso salvo, pede o login pelo navegador
_, j = exemplo.montar(False, "nexotool", com_licenca=True)
j.resize(1200, 800)
j.show()
for _ in range(20):
    app.processEvents()
    time.sleep(0.05)
j.grab().save(str(saida / "exemplo-nexotool-licenca.png"))
j.close()
print("ok", sorted(p.name for p in saida.glob("*.png")))
