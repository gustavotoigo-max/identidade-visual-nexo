"""Imprime a identidade do computador (o CI compara com a da biblioteca C#)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marca_ui import licenca as L  # noqa: E402

i = L.identidade_do_computador()
print(json.dumps({"id": i.id, "legado": i.legado, "pecas": i.pecas}, sort_keys=True))
