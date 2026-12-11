import json, time, urllib.request, collections, sys
UA = "RadarPetropolis-pesquisa/0.1 (coleta de dados publicos, baixo volume)"
B = "https://sapl.petropolis.rj.leg.br/api"
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
def all_pages(path):
    out, page = [], 1
    while True:
        d = get(f"{B}/{path}{'&' if '?' in path else '?'}o=id&page_size=100&page={page}")
        out += d["results"]
        if not d["pagination"]["next_page"]: return out
        page += 1; time.sleep(0.4)
PID, AUTOR = 1, 23
sess = {s["id"]: s for s in all_pages("sessao/sessaoplenaria/?legislatura=1")}
pres = all_pages("sessao/sessaoplenariapresenca/?")
with_pres = {p["sessao_plenaria"] for p in pres if p["sessao_plenaria"] in sess}
mine = {p["sessao_plenaria"] for p in pres if p["parlamentar"] == PID and p["sessao_plenaria"] in sess}
print("Sessoes leg1 (2021-2024):", len(sess))
print("Sessoes leg1 COM registro de presenca:", len(with_pres))
print(f"Presente (P{PID}) em:", len(mine), f"= {100*len(mine)/len(with_pres):.1f}% das sessoes com registro")
by_year = collections.defaultdict(lambda: [0, 0])
for s in with_pres:
    y = sess[s]["data_inicio"][:4]; by_year[y][1] += 1; by_year[y][0] += s in mine
print(" por ano (presente/sessoes com registro):", dict(sorted(by_year.items())))
votos = all_pages(f"sessao/votoparlamentar/?parlamentar={PID}")
print("Votos nominais:", len(votos), dict(collections.Counter(v["voto"] for v in votos)))
print(" periodo:", min(v["data_hora"] for v in votos)[:10], "a", max(v["data_hora"] for v in votos)[:10])
aut = all_pages(f"materia/autoria/?autor={AUTOR}")
print("Autorias no SAPL:", len(aut), "(primeiro autor:", sum(a["primeiro_autor"] for a in aut), ")")
