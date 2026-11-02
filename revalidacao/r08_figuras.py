"""X1: renderiza as páginas com Fig. 2 (artigo) e Fig. S1 (suplemento) para inspeção visual."""
import sys
from pathlib import Path

sys.path.insert(0, "D:/poc-dados-data/revalidacao/pylib")
import fitz

B = Path("C:/Users/raque/OneDrive/Documentos/tcc/pesquisa/objetivos")
OUT = Path("D:/poc-dados-data/revalidacao/figuras")
OUT.mkdir(exist_ok=True)
for arq, pg, nome in [("leveraging.pdf", 8, "fig2"), ("suplementar-original.pdf", 1, "figS1")]:
    d = fitz.open(B / arq)
    d[pg - 1].get_pixmap(dpi=110).save(OUT / f"{nome}.png")
    print(nome, d[pg - 1].rect)
