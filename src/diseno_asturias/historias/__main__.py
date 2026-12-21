"""``python -m diseno_asturias.historias [carpeta_storybook]``."""

import sys
from pathlib import Path

from . import SALIDA_POR_DEFECTO, cargar_componentes, generar_historias


def main() -> None:
    salida = Path(sys.argv[1]) if len(sys.argv) > 1 else SALIDA_POR_DEFECTO
    generar_historias(salida)
    total = sum(len(c.variantes) for c in cargar_componentes())
    print(f"{total} historias generadas en {salida}")


if __name__ == "__main__":
    main()
