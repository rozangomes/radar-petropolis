"""Reaplica a regra de classificação aos dados já coletados (sem acessar a Câmara)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classificar import aplicar, CATEGORIAS  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "site" / "dados"
meta = json.loads((DADOS / "vereadores.json").read_text(encoding="utf-8"))
pacotes = {v["slug"]: json.loads((DADOS / "v" / f"{v['slug']}.json").read_text(encoding="utf-8")) for v in meta["vereadores"]}
aplicar(meta["vereadores"], pacotes)
meta["categorias"] = [{"chave": c, "nome": n, "explica": e} for c, n, e in CATEGORIAS]
for slug, props in pacotes.items():
    (DADOS / "v" / f"{slug}.json").write_text(json.dumps(props, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(DADOS / "vereadores.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok:", sum(len(p) for p in pacotes.values()), "propostas classificadas")

from montar_locais import montar  # noqa: E402
montar()
print("ok: locais atualizados")
