"""Passo 4: acha rua, bairro e tema dos pedidos (Indicações) e cruza os que se repetem.

Tudo é lido do resumo oficial (ementa). Mesma regra para todos os vereadores.
Quando a ementa não diz o bairro ou a rua, o campo fica vazio. Nada é adivinhado.
"""
import re
import unicodedata


def _s(x):
    return unicodedata.normalize("NFKD", x or "").encode("ascii", "ignore").decode().upper()


# Bairros e localidades de Petrópolis que aparecem nas ementas, com a grafia que o site mostra.
# Lista montada a partir dos próprios documentos (nomes citados 3 vezes ou mais) e dos 5 distritos.
BAIRROS = [
    "Nogueira", "Corrêas", "Itaipava", "Araras", "Quitandinha", "Duarte da Silveira", "Carangola", "Centro",
    "Bingen", "Mosela", "Cascatinha", "Pedro do Rio", "Santa Mônica", "Alto da Serra", "Glória", "Itamarati",
    "Castrioto", "Valparaíso", "Capela", "Independência", "Retiro", "Vila Rica", "Estrada da Saudade", "Roseiral",
    "Castelânea", "Madame Machado", "Nossa Senhora de Fátima", "Floresta", "Samambaia", "Quissamã",
    "Quarteirão Brasileiro", "Morin", "Jardim Salvador", "Cuiabá", "Vale do Cuiabá", "Vila Militar",
    "Fazenda Inglesa", "Chácara Flora", "Siméria", "Esperança", "Duques", "Posse", "Quarteirão Ingelheim",
    "Santo Antônio", "Rocio", "São Sebastião", "Castelo São Manoel", "Bonfim", "Bela Vista", "Bonsucesso",
    "Manoel Torres", "Boa Vista", "Duchas", "Coronel Veiga", "Vila Felipe", "Caxambu", "Provisória",
    "Manga Larga", "Vale das Videiras", "Bananeira", "Centenário", "Meio da Serra", "Taquara",
    "Nova Cascatinha", "Lajinha", "Humberto Rovigatti", "Benfica", "Contorno", "Vargem dos Marmelos",
    "Amazonas", "Saldanha Marinho", "Sargento Boening", "Moinho Preto", "Águas Lindas", "Ingá",
    "Atílio Marotti", "Mauá", "Pedras Brancas", "Alto Independência", "Secretário", "Brejal",
    "Espírito Santo", "Calembe", "Caititu", "Alcobacinha", "Praça Catulo", "Boa Esperança", "Lopes Trovão",
    "Dr. Thouzet", "Rio da Cidade", "Vista Alegre", "Alto do Pegado", "Vila São José", "Cremerie",
    "Bataillard", "Rio Bonito", "Jardim Americano", "Parque São Vicente", "Quarteirão Italiano", "Vale do Carangola",
]
# Grafias diferentes do mesmo lugar -> nome do site.
APELIDOS = {
    "DUARTE SILVEIRA": "Duarte da Silveira", "QUARTEIRAO INGELHEIN": "Quarteirão Ingelheim",
    "ITAMARATY": "Itamarati", "CASTELO SAO MANUEL": "Castelo São Manoel", "ALTO DA INDEPENDENCIA": "Alto Independência",
    "THOUZET": "Dr. Thouzet", "DR THOUZET": "Dr. Thouzet", "MORIM": "Morin", "BOMFIM": "Bonfim",
    "MANUEL TORRES": "Manoel Torres", "HUMBERTO ROVIGATI": "Humberto Rovigatti", "NOGUEIRAS": "Nogueira",
    "ALTO SERRA": "Alto da Serra", "PEDRO RIO": "Pedro do Rio", "CORREA": "Corrêas",
}
_NOMES = {_s(b): b for b in BAIRROS}
_NOMES.update(APELIDOS)
_CHAVES = sorted(_NOMES, key=len, reverse=True)  # o nome mais longo vence ("Nova Cascatinha" antes de "Cascatinha")
_RX_NOME = re.compile(r"\b(" + "|".join(re.escape(k) for k in _CHAVES) + r")\b")

_VIA = r"RUA|ESTRADA|AVENIDA|AV|TRAVESSA|SERVIDAO|PRACA|LADEIRA|ALAMEDA|CAMINHO|RODOVIA|BECO|VILA"
_RX_VIA = re.compile(
    rf"\b({_VIA})\s+(?!DE ACESSO|PRINCIPAL|PUBLICA|LOCAL)([A-Z0-9][A-Z0-9 \.'ºª°]{{1,60}}?)"
    r"(?=\s*(?:,|;|\.(?:\s|$)|\(|-|–|/|$|\bN[º°O]?\s*\d|\bNUMERO\b|\bPROXIM|\bALTURA\b|\bEM TODA\b|\bBAIRRO\b|"
    r"\bNO BAIRRO\b|\bNA ALTURA\b|\bLOCALIZAD|\bSITUAD|\bDESDE\b|\bATE\b|\bA PARTIR\b|\bENTRE\b|\bESQUINA\b|"
    r"\bEM FRENTE\b|\bPERTO\b|\bNESTA\b|\bNESTE\b|\bEM PETROPOLIS\b|\bPETROPOLIS\b|\bCEP\b|\bDISTRITO\b|"
    r"\bE NA\b|\bE NO\b|\bE RUA\b|\bNO TRECHO\b|\bNAS PROXIMIDADES\b|\bJUNTO\b|\bONDE\b|\bPARA\b|\bQUE\b))"
)
_TIPO_VIA = {"AV": "Avenida", "SERVIDAO": "Servidão", "PRACA": "Praça"}

# Temas: primeira regra que casar vence. A ordem vai do mais específico ao mais geral.
TEMAS = [
    ("drenagem", "Bueiros, drenagem e esgoto", r"BUEIRO|GALERIA|CANALETA|DRENAGEM|ESGOTO|PLUVIA|BOCA DE LOBO|MANILHA|CAIXA DE PASSAGEM|DESOBSTRU|SANEAMENTO|\bVALA\b|\bRALO|ALAGAMENTO"),
    ("iluminacao", "Iluminação e rede elétrica", r"ILUMINA|REDE (DE ENERGIA|ELETRICA)|ENERGIA ELETRICA|FIACAO|TRANSFORMADOR|LAMPADA|(?<!LIXEIRA DE )\bPOSTES?\b|\bLUMINARIA|BRACO(S)? DE LUZ|\bLED\b|REFLETOR"),
    ("poda", "Poda e árvores", r"\bPODA|ARVORE|ARBORE|GALHO|SUPRESSAO DE VEGETA"),
    ("limpeza", "Capina, limpeza e lixo", r"CAPINA|ROCADA|ROCAGEM|LIMPEZA|\bLIXO|LIXEIRA|ENTULHO|COLETA|CONTEINER|CACAMBA|RESIDUO|VARRI"),
    ("encosta", "Encostas, rios e contenção", r"ENCOSTA|CONTENCAO|DESLIZAMENTO|\bMURO|TALUDE|BARREIRA|DESASSOREAMENTO|DRAGAGEM|DEFESA CIVIL|\bRISCO\b"),
    ("buraco", "Buracos e pavimentação", r"BURACO|ASFALT|PAVIMENT|RECAPE|CALCAMENTO|MANUTENCAO VIARIA|MANUTENCAO DA VIA|CALCADA|PARALELEPIPEDO|CONSERVACAO DA (RUA|ESTRADA|VIA)|TERRAPLANAGEM|PATROL|MACADAM|CASCALH|AFUNDAMENTO|CONCRETAGEM|MEIO-?FIO|RECUPERACAO (DA )?VIA|RECUPERACAO VIARIA|VIA QUE CEDEU|TRECHO DA VIA"),
    ("transporte", "Ônibus e transporte", r"ONIBUS|\bLINHA\b|ABRIGO|GUARITA|PONTO DE PARADA|PONTO FINAL|TRANSPORTE|HORARIO|ITINERARIO|\bVANS?\b|TURP|CIDADE REAL|TERMINA(L|IS) RODOVIARI"),
    ("transito", "Trânsito e sinalização", r"SINALIZA|\bPLACA|QUEBRA-?MOLAS?|REDUTOR|LOMBADA|FAIXA|SEMAFORO|ESTACIONAMENTO|ESTACIONAR|TRANSITO|GUARDA-?CORPO|DEFENSA|RADAR|MAO UNICA|CARGA E DESCARGA|ESPELHO|\bSENTIDO\b"),
    ("agua", "Água", r"\bAGUA\b|ABASTECIMENTO|VAZAMENTO|HIDRANTE|CAIXA D.AGUA|AGUAS DO IMPERADOR"),
    ("saude", "Saúde", r"SAUDE|\bUBS\b|\bUSF\b|\bPSF\b|HOSPITAL|PRONTO.SOCORRO|AMBULANCIA|MEDIC|VACINA|ZOONOSE|DENGUE|MOSQUITO|ANIMAIS|CASTRACAO|VETERINARI"),
    ("educacao", "Escolas e creches", r"ESCOLA|CRECHE|EDUCACAO|\bCEI\b|\bCMEI\b|\bCIEP\b|ALUNO|ENSINO"),
    ("lazer", "Praças, esporte e lazer", r"PRACA|PARQUINHO|PLAYGROUND|QUADRA|\bCAMPO\b|CAMPINHO|ACADEMIA|ESPORT|LAZER|PISTA|SOCIETY"),
    ("obras", "Pontes, escadas e outras obras", r"\bPONTE|PASSARELA|ESCADA|CORRIMAO|PASSEIO"),
]
TEMA_NOME = {k: n for k, n, _ in TEMAS}
TEMA_NOME["outros"] = "Outros assuntos"


def bairro(ementa):
    e = _s(ementa)
    m = re.search(r"\bBAIRROS?\s+(?:D[AOE]S?\s+)?(" + "|".join(re.escape(k) for k in _CHAVES) + r")\b", e)
    if m:
        return _NOMES[m.group(1)]
    # Sem a palavra "bairro": vale o último nome conhecido que NÃO seja parte de nome de rua.
    achado = None
    for m in _RX_NOME.finditer(e):
        antes = e[max(0, m.start() - 70):m.start()]
        trecho = re.split(r"[,;()\-–/]|\bN[º°O]\s*\d", antes)[-1]
        if re.search(rf"\b({_VIA}|DOS?|DAS?|DE)\s*$", trecho.strip() + " ") and re.search(rf"\b({_VIA})\b", trecho):
            continue  # ex.: "Rua Itaipava", "Estrada do Bingen"
        achado = _NOMES[m.group(1)]
    return achado


def rua(ementa):
    ementa = ementa or ""
    # Normaliza letra por letra para manter as posições e poder recortar o nome com acento do texto original.
    e = "".join((_s(c)[:1] or ("-" if c in "–—" else " ")) for c in ementa)
    e = re.sub(r"\b(DR|DRA|PROF|PROFA|PE|CEL|ENG|STA|STO|SR|SRA|GAL|MAL|AV|CAP|TEN|SGT|MONS|VER)\.", r"\1 ", e)
    m = _RX_VIA.search(e)
    if not m:
        return None
    nome_n = re.sub(r"\s+", " ", m.group(2)).strip(" .'")
    if len(nome_n) < 3 or nome_n in ("PUBLICA", "PRINCIPAL"):
        return None
    tipo = _TIPO_VIA.get(m.group(1), m.group(1).capitalize())
    nome = re.sub(r"\s+", " ", ementa[m.start(2):m.end(2)]).strip(" .'")
    if nome.isupper() or nome.islower():
        nome = nome.title()
    nome = re.sub(r"\b(De|Da|Do|Das|Dos|E)\b", lambda x: x.group(1).lower(), nome)
    return f"{tipo} {nome[0].upper()}{nome[1:]}"


def tema(ementa):
    e = _s(ementa)
    # Poste citado só como ponto de referência ("próximo ao poste nº...") não define o assunto.
    e = re.sub(r"\b(REFERENCIA|PROXIM[OA]|PERTO|AO LADO|EM FRENTE|ALTURA)\b[^,.;]{0,30}\bPOSTES?\b[^,.;]*", " ", e)
    for k, _, rx in TEMAS:
        if re.search(rx, e):
            return k
    return "outros"


def chave_rua(r):
    """Forma de comparar ruas sem ligar para acento, ponto ou abreviação de título."""
    x = _s(r)
    x = re.sub(r"\b(DR|DRA|PROF|PROFA|SR|SRA|ENG|PE|CEL|GAL|MAL|STO|STA|SAO|SANTO|SANTA)\b\.?", "", x)
    x = re.sub(r"\b(D[AOE]S?|E)\b", "", x)
    return re.sub(r"[^A-Z0-9]", "", x)
