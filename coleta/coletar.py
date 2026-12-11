"""Coletor do Radar Petrópolis.

Fontes oficiais:
  - SICAM (sistema atual da Câmara): vereadores do mandato 2025-2028 e propostas.
  - SAPL (sistema antigo): presença e votos nominais da legislatura 2021-2024.

Gera:
  site/dados/vereadores.json   resumo de todos
  site/dados/v/<slug>.json     propostas de cada vereador(a)

Regras:
  - coleta devagar e se identifica (User-Agent);
  - pagina o SAPL sempre com ordem fixa (o=id) — sem isso a API pula registros;
  - não guarda CPF nem nenhum dado pessoal além de nome, partido, foto e contato de gabinete;
  - se algo vier incompleto, aborta sem sobrescrever os dados bons.
"""
import html
import json
import re
import sys
import time
import unicodedata
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

UA = "RadarPetropolis/0.1 (projeto civico; coleta de dados publicos em baixo volume)"
SICAM = "https://petropolis.sicam.app"
SICAM_API = "https://api.sicam.app/pesquisar"
SAPL = "https://sapl.petropolis.rj.leg.br"
# Mandato 2025-2028: do primeiro ano até o ano corrente (no máximo 2028).
ANOS_ATUAIS = list(range(2025, min(datetime.now().year, 2028) + 1))
PAUSA = 0.6

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "site" / "dados"


def http(url, data=None, headers=None, tentativas=3):
    h = {"User-Agent": UA, **(headers or {})}
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, data=data, headers=h, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode("utf-8", errors="replace")
        except Exception as e:  # noqa: BLE001
            if i == tentativas - 1:
                raise
            print(f"  ! erro {e}; tentando de novo", file=sys.stderr)
            time.sleep(5 * (i + 1))


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z ]", " ", s).split())


def limpa(s):
    return re.sub(r"\s+", " ", html.unescape(s or "")).strip()


# ---------------------------------------------------------------- SICAM
def sicam_vereadores():
    """Lista 'Mandato atual' do formulário de busca + cards da página de parlamentares."""
    pag = http(f"{SICAM}/areapublica/?Processos")
    i = pag.find('id="SlAutores"')
    grupo = re.search(r'(?s)<optgroup label="Mandato atual[^"]*">(.*?)(?:</optgroup>|<optgroup)', pag[i:])
    ids = {norm(limpa(n)): int(v) for v, n in re.findall(r'value="(\d+)">([^<]+)<', grupo.group(1))}

    lista = http(f"{SICAM}/areapublica/parlamentares")
    blocos = lista.split("parlamentar-card")[1:]
    vereadores = []
    for b in blocos:
        def achar(rx):
            m = re.search(rx, b, re.S)
            return limpa(m.group(1)) if m else ""
        slug = achar(r'href="/areapublica/parlamentar/([a-z0-9\-]+)"')
        completo = achar(r'<h5 class="card-title[^"]*">\s*<a[^>]*>(.*?)</a>')
        apelido = achar(r'<p class="text-muted small mb-3">(.*?)</p>') or completo
        foto = achar(r'data-bg="([^"]+)"').split("?v=")[0]
        if foto.startswith("/"):
            foto = SICAM + foto
        if foto.endswith("sem.jpg"):
            foto = ""
        sid = ids.get(norm(apelido))
        if not slug or sid is None:
            print(f"  ! sem ID SICAM para {apelido or slug}", file=sys.stderr)
            continue
        email = achar(r'href="mailto:([^"]+)"')
        tel = achar(r'href="tel:([^"]+)"')
        vereadores.append({
            "slug": slug, "nome": apelido, "nome_completo": completo,
            "partido": achar(r'partido-badge[^>]*>(.*?)</span>'),
            "foto": foto, "sicam_id": sid, "perfil_oficial": f"{SICAM}/areapublica/parlamentar/{slug}",
            "email_gabinete": email, "telefone_gabinete": tel,
        })
    return vereadores


def sicam_propostas(sid, ano):
    corpo = json.dumps({"vereadores": [sid], "externos": [], "AnoPropositura": str(ano)}).encode()
    dados = json.loads(http(SICAM_API, corpo, {"Content-Type": "application/json", "database": "petropolis"}))
    saida = []
    for x in dados:
        proc = x["processo"]
        saida.append({
            "id": x["id_protocolo"],
            "processo": proc,
            "tipo": limpa(x["tipo"]),
            "numero": x["numero"],
            "data": f'{x["data_entrada"][:4]}-{x["data_entrada"][4:6]}-{x["data_entrada"][6:8]}',
            "autor": limpa(x["requerente"]),
            "ementa": limpa(x["ementa"]),
            "url": f"{SICAM}/areapublica/processo/{proc.replace('/', '-')}",
        })
    return saida


# ---------------------------------------------------------------- SAPL
def sapl_json(caminho):
    return json.loads(http(f"{SAPL}/api/{caminho}"))


def sapl_todas(caminho):
    sep = "&" if "?" in caminho else "?"
    out, pagina = [], 1
    while True:
        d = sapl_json(f"{caminho}{sep}o=id&page_size=100&page={pagina}")
        out += d["results"]
        if not d["pagination"]["next_page"]:
            return out
        pagina += 1
        time.sleep(0.3)


def sapl_historico(vereadores):
    """Presença e votos 2021-2024 (legislatura 1 do SAPL) de quem também está no mandato atual.

    O SAPL tem cadastros duplicados da mesma pessoa (ex.: "Júnior Coruja" e "Junior Coruja").
    Por isso a ligação é feita pelo nome parlamentar OU pelo nome completo, juntando todos os cadastros.
    """
    parl = sapl_todas("parlamentares/parlamentar/?")
    mandatos = sapl_todas("parlamentares/mandato/?")
    sessoes = {s["id"]: s for s in sapl_todas("sessao/sessaoplenaria/?legislatura=1")}
    print(f"  SAPL: {len(sessoes)} sessoes 2021-2024; baixando presencas...")
    presencas = sapl_todas("sessao/sessaoplenariapresenca/?")
    com_registro = {p["sessao_plenaria"] for p in presencas if p["sessao_plenaria"] in sessoes}

    for v in vereadores:
        chaves = {norm(v["nome"]), norm(v["nome_completo"])}
        ids = [p["id"] for p in parl if {norm(p["nome_parlamentar"]), norm(p["nome_completo"])} & chaves]
        if not ids:
            continue
        meus = [m for m in mandatos if m["parlamentar"] in ids]
        leg2 = [m for m in meus if m["legislatura"] == 2]
        if leg2:
            v["registro_mandato_2025"] = {
                "titular": any(m.get("titular") for m in leg2),
                "observacao": limpa(" ".join(m.get("observacao") or "" for m in leg2)),
                "fonte": f"{SAPL}/parlamentar/{leg2[0]['parlamentar']}",
            }
        leg1 = [m for m in meus if m["legislatura"] == 1]
        if not leg1:
            continue
        minhas = {x["sessao_plenaria"] for x in presencas if x["parlamentar"] in ids and x["sessao_plenaria"] in com_registro}
        # só conta sessões dentro do período de mandato dele(a)
        ini = min(m["data_inicio_mandato"] or "2021-01-01" for m in leg1)
        fim = max(m["data_fim_mandato"] or "2024-12-31" for m in leg1)
        no_periodo = {s for s in com_registro if ini <= sessoes[s]["data_inicio"] <= fim}
        lista_votos = []
        for pid in ids:
            lista_votos += sapl_todas(f"sessao/votoparlamentar/?parlamentar={pid}")
        votos = Counter(x["voto"] for x in lista_votos)
        # Suplentes e licenciados: o cadastro de mandato do SAPL nem sempre traz as datas reais.
        # Mês sem NENHUM registro de presença e sem NENHUM voto (nem "Não votou") é tratado como
        # fora do exercício do mandato e não entra na conta. Regra conservadora: na dúvida, não é falta.
        meses_ativos = {sessoes[s]["data_inicio"][:7] for s in minhas} | {x["data_hora"][:7] for x in lista_votos}
        fora = {s for s in no_periodo if sessoes[s]["data_inicio"][:7] not in meses_ativos}
        contadas = no_periodo - fora
        principal = leg1[0]["parlamentar"]
        v["historico_2021_2024"] = {
            "sapl_ids": ids,
            "fonte": f"{SAPL}/parlamentar/{principal}",
            "mandato": [ini, fim],
            "titular": any(m.get("titular") for m in leg1),
            "sessoes_com_registro": len(contadas),
            "sessoes_fora_do_exercicio": len(fora),
            "presente": len(minhas & contadas),
            "votos": dict(votos),
            "votos_total": sum(votos.values()),
        }
        time.sleep(PAUSA)


def sicam_perfil_oficial(v):
    """Totais por tipo que o próprio perfil oficial publica (inclui tipos sem lista pública)."""
    t = http(v["perfil_oficial"])
    m = re.search(r"const dadosMandato\s*=\s*(\{.*?\});", t, re.S)
    if not m:
        return
    d = json.loads(m.group(1))
    v["perfil_oficial_mandato"] = {
        "total": d.get("total"),
        "leis_aprovadas": d.get("leis_aprovadas"),
        "por_tipo": {limpa(i["tipo"]): i["total"] for i in d.get("itens", [])},
    }


# ---------------------------------------------------------------- conferência com a última versão boa
def anterior():
    f = SAIDA / "vereadores.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def conferir(vereadores, velho):
    """Aborta se a coleta nova parecer incompleta perto da última versão publicada."""
    if not velho:
        return
    vv = velho["vereadores"]
    if len(vereadores) < len(vv) - 2:
        sys.exit(f"ABORTADO: {len(vereadores)} vereadores agora, eram {len(vv)}")
    tot_novo = sum(v["propostas_total"] for v in vereadores)
    tot_velho = sum(v["propostas_total"] for v in vv)
    if tot_novo < 0.95 * tot_velho:
        sys.exit(f"ABORTADO: total de propostas caiu de {tot_velho} para {tot_novo}")
    of_velho = {v["slug"]: (v.get("perfil_oficial_mandato") or {}).get("total") for v in vv}
    for v in vereadores:
        a, b = of_velho.get(v["slug"]), (v.get("perfil_oficial_mandato") or {}).get("total")
        if a and b is not None and b < 0.9 * a:
            sys.exit(f"ABORTADO: total oficial de {v['nome']} caiu de {a} para {b}")
        if a and b is None:
            sys.exit(f"ABORTADO: perfil oficial de {v['nome']} não foi lido")


def reaproveitar_sapl(vereadores, velho):
    """O SAPL é histórico (2021-2024): fora do dia da semana marcado, reaproveita o que já foi coletado."""
    if not velho:
        return False
    por_slug = {v["slug"]: v for v in velho["vereadores"]}
    for v in vereadores:
        for k in ("historico_2021_2024", "registro_mandato_2025"):
            if k in por_slug.get(v["slug"], {}):
                v[k] = por_slug[v["slug"]][k]
    return True


def resumo_salarios(vereadores):
    com = [v["salario"] for v in vereadores if v.get("salario")]
    if not com:
        return None
    meses = sorted({m for s in com for m in s["meses"]})
    diarias = round(sum((v.get("diarias") or {}).get("total", 0) for v in vereadores), 2)
    return {
        "total_diarias": diarias,
        "viagens": sum(len((v.get("diarias") or {}).get("viagens", [])) for v in vereadores),
        "total_bruto": round(sum(s["total_bruto"] for s in com), 2),
        "primeiro_mes": meses[0], "ultimo_mes": meses[-1],
        "subsidio_atual": max((s["subsidio_atual"] or 0) for s in com),
        "fonte": com[0]["fonte"],
    }


# ---------------------------------------------------------------- main
def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sem_sapl = "--sem-sapl" in sys.argv
    velho = anterior()
    agora = datetime.now(timezone.utc).astimezone()
    print("1/3 vereadores no SICAM")
    vereadores = sicam_vereadores()
    if len(vereadores) < 15:
        sys.exit(f"ABORTADO: só {len(vereadores)} vereadores encontrados (esperado >= 15)")

    print("2/3 propostas no SICAM")
    (SAIDA / "v").mkdir(parents=True, exist_ok=True)
    pacotes = {}
    for v in vereadores:
        props = []
        for ano in ANOS_ATUAIS:
            props += sicam_propostas(v["sicam_id"], ano)
            time.sleep(PAUSA)
        props.sort(key=lambda x: (x["data"], x["id"]), reverse=True)
        v["propostas_total"] = len(props)
        v["propostas_por_ano"] = dict(Counter(p["data"][:4] for p in props))
        v["propostas_por_tipo"] = dict(Counter(p["tipo"] for p in props).most_common())
        v["como_primeiro_autor"] = sum(1 for p in props if norm(p["autor"]) == norm(v["nome"]))
        pacotes[v["slug"]] = props
        sicam_perfil_oficial(v)
        of = (v.get("perfil_oficial_mandato") or {}).get("total")
        print(f"   {v['nome']}: {len(props)} na busca publica / {of} no perfil oficial")
        time.sleep(PAUSA)
    if sum(v["propostas_total"] for v in vereadores) < 1000:
        sys.exit("ABORTADO: total de propostas suspeito (< 1000)")

    if sem_sapl and reaproveitar_sapl(vereadores, velho):
        print("3/3 historico SAPL 2021-2024: reaproveitado da ultima coleta")
    else:
        print("3/3 historico SAPL 2021-2024")
        sapl_historico(vereadores)
    print("4/4 salarios (Portal da Transparencia da Camara)")
    salarios_ok = False
    try:
        from salarios import aplicar as aplicar_salarios, PORTAL
        sobra = aplicar_salarios(vereadores, ANOS_ATUAIS)
        salarios_ok = sum(1 for v in vereadores if v.get("salario")) >= len(vereadores) - 2
        if sobra:
            print("   no portal, sem par no SICAM:", ", ".join(sobra))
    except Exception as e:  # o portal fora do ar não deve impedir a atualização das propostas
        print("   AVISO: salarios nao coletados:", e)
    if not salarios_ok and velho:
        antigos = {v["slug"]: v.get("salario") for v in velho["vereadores"]}
        for v in vereadores:
            v["salario"] = antigos.get(v["slug"])
            v["diarias"] = {x["slug"]: x.get("diarias") for x in velho["vereadores"]}.get(v["slug"])
        print("   salarios reaproveitados da ultima coleta")
    conferir(vereadores, velho)

    from classificar import aplicar, CATEGORIAS
    aplicar(vereadores, pacotes)

    for slug, props in pacotes.items():
        (SAIDA / "v" / f"{slug}.json").write_text(json.dumps(props, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    vereadores.sort(key=lambda v: norm(v["nome"]))
    meta = {
        "atualizado_em": agora.isoformat(timespec="minutes"),
        "periodo_propostas": [f"{ANOS_ATUAIS[0]}-01-01", agora.date().isoformat()],
        "fontes": {"sicam": f"{SICAM}/areapublica/", "sapl": SAPL},
        "categorias": [{"chave": c, "nome": n, "explica": e} for c, n, e in CATEGORIAS],
        "salarios": resumo_salarios(vereadores),
        "vereadores": vereadores,
    }
    (SAIDA / "vereadores.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK: {len(vereadores)} vereadores, {sum(len(p) for p in pacotes.values())} propostas")

    from montar_locais import montar
    c = montar()["cobertura"]
    print(f"Locais: {c['com_bairro']}/{c['pedidos']} pedidos com bairro")


if __name__ == "__main__":
    main()
