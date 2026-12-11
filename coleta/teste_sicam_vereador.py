import json, time, urllib.request, collections, sys
UA = "RadarPetropolis-pesquisa/0.1 (coleta de dados publicos, baixo volume)"
def pesquisar(body):
    req = urllib.request.Request("https://api.sicam.app/pesquisar", data=json.dumps(body).encode(), method="POST",
        headers={"User-Agent": UA, "Content-Type": "application/json", "database": "petropolis"})
    with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
VID = int(sys.argv[1]); tot = 0; tipos_all = collections.Counter(); seen = set()
for y in range(2021, 2027):
    d = pesquisar({"vereadores": [VID], "externos": [], "AnoPropositura": str(y)})
    ids = {x["id_protocolo"] for x in d}; dup = len(d) - len(ids); seen |= ids
    t = collections.Counter(x["tipo"] for x in d); tipos_all += t; tot += len(d)
    print(y, len(d), f"(duplicados:{dup})", dict(t.most_common(5)))
    time.sleep(1)
print("TOTAL", tot, "unicos", len(seen)); print("tipos:", dict(tipos_all.most_common()))
