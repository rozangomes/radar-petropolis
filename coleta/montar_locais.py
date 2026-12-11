"""Passo 4: marca rua, bairro e tema em cada pedido e monta os arquivos de busca e de pedidos repetidos.

Lê e reescreve site/dados. Não acessa a Câmara. Rode depois de coletar.py ou reclassificar.py.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locais import bairro, rua, tema, chave_rua, TEMA_NOME, TEMAS  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "site" / "dados"


def montar():
    meta = json.loads((DADOS / "vereadores.json").read_text(encoding="utf-8"))
    nomes = {v["slug"]: v["nome"] for v in meta["vereadores"]}
    todos = []
    for slug in nomes:
        f = DADOS / "v" / f"{slug}.json"
        props = json.loads(f.read_text(encoding="utf-8"))
        for p in props:
            for k in ("rua", "bairro", "tema"):
                p.pop(k, None)
            if p.get("cat") != "pedidos":
                continue
            p["rua"], p["bairro"], p["tema"] = rua(p["ementa"]), bairro(p["ementa"]), tema(p["ementa"])
            todos.append((slug, p))
        f.write_text(json.dumps(props, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Arquivo único para a busca por bairro e rua (só pedidos de melhoria).
    pedidos = [{"v": s, "d": p["data"], "n": p["numero"], "u": p["url"], "e": p["ementa"],
                "r": p["rua"], "b": p["bairro"], "t": p["tema"]} for s, p in todos]
    pedidos.sort(key=lambda x: x["d"], reverse=True)

    # Repetidos: mesma rua + mesmo bairro + mesmo tema, em datas diferentes.
    grupos = defaultdict(list)
    for i, x in enumerate(pedidos):
        if x["r"] and x["b"]:
            grupos[(chave_rua(x["r"]), x["b"], x["t"])].append(i)
    repetidos = []
    for (_, b, t), idx in grupos.items():
        datas = {pedidos[i]["d"][:10] for i in idx}
        if len(datas) < 2:
            continue
        itens = sorted(idx, key=lambda i: pedidos[i]["d"])
        repetidos.append({
            "rua": pedidos[itens[0]]["r"], "bairro": b, "tema": t, "itens": itens,
            "vereadores": sorted({pedidos[i]["v"] for i in itens}),
            "primeiro": pedidos[itens[0]]["d"][:10], "ultimo": pedidos[itens[-1]]["d"][:10],
        })
    repetidos.sort(key=lambda g: (-len(g["itens"]), g["rua"]))

    por_bairro = defaultdict(lambda: {"total": 0, "temas": defaultdict(int), "vereadores": defaultdict(int)})
    for x in pedidos:
        if x["b"]:
            g = por_bairro[x["b"]]
            g["total"] += 1
            g["temas"][x["t"]] += 1
            g["vereadores"][x["v"]] += 1

    saida = {
        "temas": [{"chave": k, "nome": n} for k, n, _ in TEMAS] + [{"chave": "outros", "nome": TEMA_NOME["outros"]}],
        "nomes": nomes,
        "pedidos": pedidos,
        "repetidos": repetidos,
        "bairros": {b: {"total": g["total"], "temas": dict(g["temas"]), "vereadores": dict(g["vereadores"])}
                    for b, g in sorted(por_bairro.items())},
        "cobertura": {"pedidos": len(pedidos), "com_bairro": sum(1 for x in pedidos if x["b"]),
                      "com_rua": sum(1 for x in pedidos if x["r"])},
    }
    (DADOS / "locais.json").write_text(json.dumps(saida, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Resumo pequeno para a página inicial (o arquivo completo tem ~4,5 MB).
    temas_total = defaultdict(int)
    for x in pedidos:
        temas_total[x["t"]] += 1
    resumo = {
        "temas": saida["temas"],
        "temas_total": dict(temas_total),
        "top_bairros": sorted(((b, g["total"]) for b, g in por_bairro.items()), key=lambda t: -t[1])[:10],
        "recentes": [{k: x[k] for k in ("v", "d", "n", "u", "e", "b", "t")} for x in pedidos[:6]],
        "cobertura": saida["cobertura"],
    }
    (DADOS / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return saida


if __name__ == "__main__":
    s = montar()
    c = s["cobertura"]
    print(f"ok: {c['pedidos']} pedidos, {c['com_bairro']} com bairro, {c['com_rua']} com rua, "
          f"{len(s['repetidos'])} grupos repetidos, {len(s['bairros'])} bairros")
