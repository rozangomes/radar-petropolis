"""Salário (subsídio) dos vereadores, direto da folha de pagamento publicada no Portal da Transparência da Câmara.

Fonte: https://cmpetropolis.eloweb.net/portaltransparencia/1/servidores (natureza "Vereador").
Guarda só o valor BRUTO de cada mês (vencimentos) e o subsídio-base. Não guarda descontos, líquido,
CPF nem qualquer outro dado pessoal: descontos podem revelar empréstimos, pensão etc.
"""
import json
import re
import time
import unicodedata
import urllib.request

API = "https://cmpetropolis.eloweb.net/portaltransparencia-api/api"
PORTAL = "https://cmpetropolis.eloweb.net/portaltransparencia/1/servidores"
PORTAL_DIARIAS = "https://cmpetropolis.eloweb.net/portaltransparencia/1/diarias"
NATUREZA_VEREADOR = 15
UA = "RadarPetropolis/0.1 (projeto civico; coleta de dados publicos em baixo volume)"
PAUSA = 0.6


def _get(caminho, ano):
    req = urllib.request.Request(API + caminho, headers={"User-Agent": UA, "entidade": "1", "exercicio": str(ano)})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def _n(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z ]", "", re.sub(r"\s+", " ", s)).strip()


def coletar(anos):
    """Devolve {nome_normalizado: {...}} com os meses pagos de cada pessoa (somando matrículas diferentes)."""
    pessoas = {}
    for ano in anos:
        lista = _get(f"/servidores?natureza={NATUREZA_VEREADOR}&size=200", ano)["content"]
        time.sleep(PAUSA)
        for s in lista:
            p = pessoas.setdefault(_n(s["nome"]), {"nome": s["nome"], "apelidos": set(), "periodos": {}, "meses": {}, "matriculas": set()})
            p["apelidos"].add(_n(s.get("descricaoLotacao")))
            ini = s.get("dataAdmissao")
            p["periodos"][ini] = s.get("dataDemissao") or p["periodos"].get(ini)  # a saída aparece só no ano em que ocorreu
            if s["matricula"] in p["matriculas"] and ano in p.get("_anos_lidos", {}).get(s["matricula"], set()):
                continue
            p["matriculas"].add(s["matricula"])
            p.setdefault("_anos_lidos", {}).setdefault(s["matricula"], set()).add(ano)
            det = _get(f"/servidores/{s['matricula']}", ano)
            time.sleep(PAUSA)
            p["subsidio"] = det.get("salarioBase") or p.get("subsidio")
            for f in det.get("dadosFinanceiros") or []:
                if f.get("anoCompetencia") != ano:
                    continue
                k = f"{f['anoCompetencia']}-{f['mesCompetencia']:02d}"
                p["meses"][k] = round(p["meses"].get(k, 0) + float(f.get("vencimentos") or 0), 2)
    return pessoas


def coletar_diarias(anos):
    """Diárias de viagem pagas pela Câmara, agrupadas pelo nome do beneficiado (sem o apelido entre parênteses)."""
    por_nome = {}
    for ano in anos:
        lista = _get("/diarias?size=1000", ano)["content"]
        time.sleep(PAUSA)
        for d in lista:
            valor = round(float(d.get("gastosTotais") or d.get("valorEmpenho") or 0) - float(d.get("valorAnulado") or 0), 2)
            if valor <= 0:
                continue
            nome = _n(re.sub(r"\(.*?\)", "", d.get("nome") or ""))
            por_nome.setdefault(nome, []).append({
                "saida": d.get("dataSaida"), "retorno": d.get("dataRetorno"), "destino": d.get("destino"),
                "dias": d.get("quantidadeDiarias"), "valor": valor, "empenho": d.get("displayEmpenho"),
                "motivo": (d.get("motivo") or "").strip(),
            })
    return por_nome


def aplicar(vereadores, anos):
    pessoas = coletar(anos)
    diarias = coletar_diarias(anos)
    usados = set()
    for v in vereadores:
        alvo = None
        for chave in (_n(v.get("nome_completo")), _n(v.get("nome"))):
            if chave in pessoas:
                alvo = chave
                break
        if not alvo:  # pelo apelido (ex.: "DUDU" = "LUIZ DUDU")
            nv = _n(v.get("nome"))
            cands = [k for k, p in pessoas.items() if any(nv == a or (len(nv) > 3 and nv in a.split(" ") + [a]) or a.endswith(" " + nv) for a in p["apelidos"])]
            alvo = cands[0] if len(cands) == 1 else None
        if not alvo:
            v["salario"] = None
            v["diarias"] = None
            continue
        viagens = sorted(diarias.get(alvo, []), key=lambda x: x["saida"] or "", reverse=True)
        v["diarias"] = {"total": round(sum(x["valor"] for x in viagens), 2), "viagens": viagens, "fonte": PORTAL_DIARIAS}
        usados.add(alvo)
        p = pessoas[alvo]
        meses = dict(sorted(p["meses"].items()))
        v["salario"] = {
            "subsidio_atual": p.get("subsidio"),
            "meses": meses,
            "total_bruto": round(sum(meses.values()), 2),
            "ultimo_mes": max(meses) if meses else None,
            "periodos": sorted([[i, f] for i, f in p["periodos"].items()], key=lambda x: x[0] or ""),
            "fonte": PORTAL,
        }
    sobra = [pessoas[k]["nome"] for k in pessoas if k not in usados]
    return sobra
