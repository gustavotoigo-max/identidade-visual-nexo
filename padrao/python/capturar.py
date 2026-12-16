"""Gera as capturas do exemplo nas duas marcas e nos dois temas (QT_QPA_PLATFORM=offscreen)."""
import sys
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
print("ok", sorted(p.name for p in saida.glob("*.png")))
