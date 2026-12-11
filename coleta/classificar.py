"""Regra única de classificação das propostas do Radar Petrópolis.

A MESMA regra vale para todos os vereadores. Ela é explicada ao público na página "Como classificamos"
do site (site/app.js, função paginaRegra). Se mudar aqui, mude lá também.

1. Primeiro olha o TIPO oficial da proposta (definido pela Câmara).
2. Só para projetos de lei, de resolução e de decreto legislativo olha também o RESUMO (ementa):
   se o projeto apenas dá nome a um lugar, cria data comemorativa, concede título/honraria
   ou declara patrimônio cultural, ele vai para "homenagens".
"""
import re
import unicodedata

CATEGORIAS = [
    # chave, nome para o público, explicação curta
    ("pedidos", "Pedidos de melhoria ao Prefeito",
     "Indicações: pedidos para a Prefeitura consertar, construir ou cuidar de algo num bairro ou serviço. A Prefeitura não é obrigada a atender."),
    ("cobrancas", "Perguntas e cobranças",
     "Requerimentos de informação: perguntas oficiais ao Prefeito, que tem prazo para responder."),
    ("leis", "Propostas de lei e regras",
     "Projetos de lei, mudanças na Lei Orgânica, resoluções e sugestões de lei ao Prefeito (indicações legislativas)."),
    ("orcamento", "Mudanças em projetos e no orçamento",
     "Emendas: propostas para mudar projetos que já estão em discussão ou o orçamento da cidade."),
    ("homenagens", "Homenagens, nomes e datas",
     "Títulos, medalhas, prêmios, nomes de rua e praça, datas comemorativas e declarações de patrimônio cultural."),
    ("mocoes", "Moções",
     "Manifestações da Câmara: parabéns, pesar, apoio ou repúdio. A Câmara não publica o texto delas na busca pública."),
    ("pauta", "Pedidos sobre a pauta das sessões",
     "Pedidos para incluir um assunto na pauta ou votar com urgência."),
    ("outros", "Outros", "Documentos que não se encaixam nos grupos acima."),
]
NOMES = {c[0]: c[1] for c in CATEGORIAS}


def _s(txt):
    txt = unicodedata.normalize("NFKD", txt or "").encode("ascii", "ignore").decode().upper()
    return " ".join(txt.replace("﻿", " ").split())


# --- regras por tipo (texto do tipo já sem acento e em maiúsculas) ---
_TIPO = [
    (r"^REQUERIMENTO DE INFORMACAO", "cobrancas"),
    (r"^INDICACAO LEGISLATIVA", "leis"),
    (r"^INDICACAO", "pedidos"),
    (r"MOCAO", "mocoes"),
    (r"(ENCAMINHAMENTO|PREMIO|MEDALHA|TITULO|DIPLOMA|DESTAQUE|SELO|CERTIFICADO)", "homenagens"),
    (r"^(EMENDA A LEI ORGANICA|EMENDA COLETIVA A LEI ORGANICA)", "leis"),
    (r"^(EMENDA|SUBEMENDA)", "orcamento"),
    (r"^REQUERIMENTO DE (INCLUSAO|URGENCIA)", "pauta"),
    (r"^PROJETO DE (LEI|RESOLUCAO|DECRETO)", "leis"),
]

# --- projetos que são homenagem, pelo resumo ---
_ENTRE = r"(?:,?\s*NO\s+(?:AMBITO\s+DO\s+)?MUNICIPIO\s+DE\s+PETROPOLIS(?:/RJ)?,?\s*)?"
_HOMENAGEM = [
    r"\bDENOMINA\b|\bDENOMINACAO\b|\bDA (?:O )?NOME\b|\bDENOMINA-SE\b",                   # nome de rua, praça...
    r"\bCONCEDE\b.{0,40}\b(TITULO|DIPLOMA|MEDALHA|PREMIO|COMENDA|HONRA|CIDADANIA)",        # títulos
    r"CIDADANIA PETROPOLITANA|CIDADAO BENEMERITO|UTILIDADE PUBLICA|HONRA AO MERITO",
    r"\bCALENDARIO\b",                                                                     # datas
    rf"^(INSTITUI|FICA INSTITUID[OA]|CRIA){_ENTRE}\s*(O|A)\s+(DIA|SEMANA|MES|JORNADA|FESTA|FESTIVAL)\b",
    r"^DISPOE SOBRE A CRIACAO D[OA] (DIA|SEMANA|MES)\b",
    r"^INSTITUI\b.{0,40}\b(JANEIRO|FEVEREIRO|MARCO|ABRIL|MAIO|JUNHO|JULHO|AGOSTO|SETEMBRO|OUTUBRO|NOVEMBRO|DEZEMBRO) "
    r"(BRANCO|ROXO|AZUL|AMARELO|VERDE|LARANJA|VERMELHO|ROSA|DOURADO|LILAS|PRATA|CINZA)\b",  # "Novembro Roxo" etc.
    r"^(DECLARA|RECONHECE|INSTITUI|DISPOE SOBRE)\b.{0,120}\bPATRIMONIO\b",                 # patrimônio cultural
    r"\bPATRIMONIO CULTURAL\b.{0,20}\b(IMATERIAL|MATERIAL|GASTRONOMICO)\b",
]
# Mesmo citando data ou patrimônio, continua como LEI quando o projeto tem efeito prático:
# tombamento (proteção legal), feriado, ou alteração/revogação de lei existente.
_EXCECAO_LEI = r"\bTOMBAMENTO\b|\bFERIADO\b|^(ALTERA|REVOGA|MODIFICA|ACRESCENTA)\b"


def classificar(tipo, ementa=""):
    t = _s(tipo)
    cat = "outros"
    for rx, c in _TIPO:
        if re.search(rx, t):
            cat = c
            break
    if cat == "leis" and t.startswith("PROJETO"):
        e = _s(ementa).lstrip("\"' ")
        if any(re.search(rx, e) for rx in _HOMENAGEM) and not re.search(_EXCECAO_LEI, e):
            cat = "homenagens"
    return cat


def aplicar(vereadores, pacotes):
    """Marca cada proposta com 'cat' e resume por vereador.

    'lista'     = propostas que aparecem na busca pública (podem ser abertas uma a uma);
    'sem_lista' = documentos que o perfil oficial conta mas a busca pública não mostra
                  (classificados só pelo tipo, porque não há resumo disponível).
    """
    for v in vereadores:
        props = pacotes.get(v["slug"], [])
        cats = {c[0]: {"lista": 0, "sem_lista": 0, "sem_lista_tipos": {}} for c in CATEGORIAS}
        por_tipo_lista = {}
        for p in props:
            p["cat"] = classificar(p["tipo"], p.get("ementa", ""))
            cats[p["cat"]]["lista"] += 1
            por_tipo_lista[_s(p["tipo"])] = por_tipo_lista.get(_s(p["tipo"]), 0) + 1
        oficial = (v.get("perfil_oficial_mandato") or {}).get("por_tipo", {})
        for tipo, n in oficial.items():
            falta = n - por_tipo_lista.get(_s(tipo), 0)
            if falta > 0:
                c = cats[classificar(tipo)]
                c["sem_lista"] += falta
                c["sem_lista_tipos"][tipo] = falta
        v["categorias"] = cats
