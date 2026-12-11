/* Radar Petrópolis — primeira versão.
   Só mostra dado oficial. Não dá nota, não ordena por "desempenho". */

// Canal para o público avisar de erros. Preencha antes de divulgar o site.
const CONTATO_CORRECAO = ""; // ex.: "mailto:radarpetropolis@exemplo.org"
const TELEFONE_CAMARA = "(24) 2291-9200";

const $app = document.getElementById("app");
let META = null;
const cache = {};

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmtN = (n) => Number(n).toLocaleString("pt-BR");
const fmtR = (n) => Number(n).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
const valorR = (n) => `<span class="rs">R$</span>${Number(n).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const fmtMes = (ym) => { const [a, m] = ym.split("-"); return `${MESES[+m - 1]}/${a}`; };
const fmtData = (iso) => { const [a, m, d] = iso.split("-"); return `${d}/${m}/${a}`; };
const semAcento = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const totalOficial = (v) => v.perfil_oficial_mandato?.total ?? v.propostas_total;
const foto = (v, cls = "") =>
  v.foto ? `<img class="foto ${cls}" src="${esc(v.foto)}" alt="" loading="lazy" referrerpolicy="no-referrer">`
         : `<span class="foto ${cls}" aria-hidden="true"></span>`;

async function carregaMeta() {
  if (META) return META;
  const r = await fetch("dados/vereadores.json", { cache: "no-cache" });
  META = await r.json();
  const corr = document.getElementById("correcao");
  corr.innerHTML = CONTATO_CORRECAO
    ? `<strong>Achou um erro?</strong> <a href="${esc(CONTATO_CORRECAO)}">Avise aqui</a>. Corrigimos rápido.`
    : `<strong>Achou um erro?</strong> O canal de correção será publicado em breve.`;
  const dt = new Date(META.atualizado_em);
  document.getElementById("atualizado").textContent =
    `Dados atualizados em ${dt.toLocaleDateString("pt-BR")} às ${dt.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}.`;
  return META;
}

/* ---------------- página inicial ---------------- */
// Tira o começo burocrático repetido ("Indica ao Executivo Municipal a necessidade de…") só para a vitrine da capa.
const resumoCurto = (e) => {
  const x = String(e || "").replace(/^\s*indica\s+(ao|à)\s+(exmo\.?\s+sr\.?\s+)?(prefeito\s+municipal|poder\s+executivo(\s+municipal)?|executivo(\s+municipal)?)\s*(a\s+necessidade\s+(de|da|do|das|dos)\s+)?/i, "").trim();
  return x ? x[0].toUpperCase() + x.slice(1) : e;
};
const corTema = (t) => `--cor: var(--t-${t || "outros"})`;
const fmtQuando = (iso) => {
  const dt = new Date(iso);
  const hoje = new Date();
  const dia = dt.toDateString() === hoje.toDateString() ? "hoje" : dt.toLocaleDateString("pt-BR", { day: "numeric", month: "long" });
  return `${dia} às ${dt.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}`;
};

async function paginaInicial(meta) {
  document.title = "Radar Petrópolis — o que faz cada vereador";
  const [ini] = meta.periodo_propostas;
  let R = null;
  try { R = await (await fetch("dados/resumo.json", { cache: "no-cache" })).json(); } catch { R = null; }
  const soma = (k) => meta.vereadores.reduce((s, v) => s + (v.categorias?.[k] ? v.categorias[k].lista + v.categorias[k].sem_lista : 0), 0);
  const total = meta.vereadores.reduce((s, v) => s + totalOficial(v), 0);
  const S = meta.salarios;
  const tNome = R ? Object.fromEntries(R.temas.map((t) => [t.chave, t.nome])) : {};
  const nomes = Object.fromEntries(meta.vereadores.map((v) => [v.slug, v.nome]));
  const temas = R ? Object.entries(R.temas_total).sort((a, b) => b[1] - a[1]).slice(0, 8) : [];
  const maxTema = temas.length ? temas[0][1] : 1;
  $app.innerHTML = `
    <section class="capa">
      <div class="capa-texto">
      <span class="selo"><span class="ponto"></span>Dados oficiais · conferidos ${fmtQuando(meta.atualizado_em)}</span>
      <h1 class="logotipo"><span class="l1">Radar</span><span class="l2">Petrópolis</span></h1>
      <p class="lema"><strong>Raio-X da Câmara de Petrópolis-RJ.</strong> O que cada vereador apresentou desde a posse, com o link oficial de cada número.</p>
      </div>
      <div class="painel">
        ${S ? `<div class="rot">Pago pela Câmara aos vereadores desde a posse</div>
        <div class="gigante dinheiro">${valorR(S.total_bruto + (S.total_diarias || 0))}</div>
        <div class="pe">salário bruto ${fmtR(S.total_bruto)} + diárias de viagem ${fmtR(S.total_diarias || 0)} (${S.viagens || 0} viagens), de ${fmtMes(S.primeiro_mes)} a ${fmtMes(S.ultimo_mes)} · subsídio atual: ${fmtR(S.subsidio_atual)} por mês · <a href="${esc(S.fonte)}" target="_blank" rel="noopener">ver no Portal da Transparência ↗</a></div>
        <div class="painel-linha"><b>${fmtN(total)}</b> propostas apresentadas no mesmo período, segundo o perfil oficial de cada vereador</div>`
        : `<div class="rot">Propostas apresentadas pelos ${meta.vereadores.length} vereadores</div>
        <div class="gigante">${fmtN(total)}</div>
        <div class="pe">desde ${fmtData(ini)} · total publicado pela Câmara no perfil de cada vereador</div>`}
      </div>
      <div class="numeros">
        <a class="numero c1" href="#/bairros"><b>${fmtN(soma("pedidos"))}</b><span>pedidos de melhoria nos bairros</span></a>
        <a class="numero c2" href="#/regra"><b>${fmtN(soma("cobrancas"))}</b><span>perguntas e cobranças ao Prefeito</span></a>
        <a class="numero c3" href="#/regra"><b>${fmtN(soma("homenagens"))}</b><span>homenagens, nomes e datas</span></a>
        <a class="numero c4" href="#/regra"><b>${fmtN(soma("leis"))}</b><span>propostas de lei e regras</span></a>
      </div>
    </section>

    <p class="sobretitulo">Comece por aqui</p>
    <h2>O que pediram pelo seu bairro?</h2>
    <div class="caixa-bairro">
      <form id="fb" role="search">
        <label for="qb" class="mudo" hidden>Rua ou bairro</label>
        <input id="qb" class="busca" type="search" placeholder="Digite sua rua ou seu bairro" autocomplete="off">
        <button class="botao" type="submit">Buscar</button>
      </form>
      ${R ? `<div class="fichas">${R.top_bairros.map(([b, n]) => `<a href="#/bairro/${encodeURIComponent(b)}">${esc(b)}<small>${fmtN(n)}</small></a>`).join("")}</div>` : ""}
      ${temas.length ? `<ul class="barras">${temas.map(([t, n]) => `
        <li style="${corTema(t)}"><span>${esc(tNome[t])}</span><b>${fmtN(n)}</b><span class="trilho"><i style="width:${Math.max(3, (n / maxTema) * 100).toFixed(1)}%"></i></span></li>`).join("")}</ul>
      <p class="mudo" style="margin:10px 0 0">Assunto dos pedidos de melhoria ao Prefeito, lido do resumo oficial de cada um.</p>` : ""}
    </div>

    ${R?.recentes?.length ? `
    <p class="sobretitulo">Acabou de chegar</p>
    <h2>Os pedidos mais recentes</h2>
    <ul class="feed">${R.recentes.map((p) => `
      <li style="${corTema(p.t)}">${esc(resumoCurto(p.e))}
        <div class="linha-meta"><span class="etq" style="${corTema(p.t)}">${esc(tNome[p.t])}</span>
          <span>${fmtData(p.d.slice(0, 10))}</span><span>Indicação nº ${esc(p.n)}</span>
          <a href="#/v/${esc(p.v)}">${esc(nomes[p.v] || "")}</a>
          <a class="fonte" href="${esc(p.u)}" target="_blank" rel="noopener">Abrir na Câmara ↗</a></div></li>`).join("")}</ul>
    <p><a href="#/bairros">Ver todos os pedidos por rua e bairro →</a></p>` : ""}

    <p class="sobretitulo">Os ${meta.vereadores.length} vereadores</p>
    <h2>Quem é quem na Câmara</h2>
    <div class="aviso">
      <p><strong>Presença e votos:</strong> a Câmara não publica, em formato aberto, a presença nem o voto de cada vereador desde novembro de 2024. Por isso este site mostra esses números só da legislatura passada (2021–2024). Quando a Câmara publicar os dados atuais, eles aparecerão aqui.</p>
    </div>
    <label for="busca" class="mudo">Procurar por nome ou partido</label>
    <input id="busca" class="busca" type="search" placeholder="Ex.: Júlia, PSD…" autocomplete="off">
    <ul class="lista" id="lista"></ul>
    <p class="mudo">Lista em ordem alfabética. Inclui os suplentes que assumiram o mandato em algum momento de 2025–2028, conforme o sistema da Câmara.</p>`;
  const $l = document.getElementById("lista");
  const desenha = (q = "") => {
    const t = semAcento(q.trim());
    const vs = meta.vereadores.filter((v) => !t || semAcento(`${v.nome} ${v.nome_completo} ${v.partido}`).includes(t));
    $l.innerHTML = vs.map((v) => `
      <li><a class="cartao" href="#/v/${esc(v.slug)}">
        ${foto(v)}
        <span><span class="nome">${esc(v.nome)}</span><br><span class="partido">${esc(v.partido)}</span>
          ${v.categorias ? `<br><span class="mini">${["pedidos", "cobrancas", "homenagens"].map((k) => {
            const r = v.categorias[k]; const n = r.lista + r.sem_lista;
            return `${fmtN(n)} ${{ pedidos: "pedidos", cobrancas: "cobranças", homenagens: "homenagens" }[k]}`;
          }).join(" · ")}</span>` : ""}</span>
        <span class="num"><b>${fmtN(totalOficial(v))}</b>propostas</span>
      </a></li>`).join("") || `<li class="mudo">Ninguém encontrado.</li>`;
  };
  desenha();
  document.getElementById("busca").addEventListener("input", (e) => desenha(e.target.value));
  document.getElementById("fb").addEventListener("submit", (e) => {
    e.preventDefault();
    const q = document.getElementById("qb").value.trim();
    location.hash = q ? `#/bairros?q=${encodeURIComponent(q)}` : "#/bairros";
  });
}

/* ---------------- salário (folha oficial) ---------------- */
function blocoSalario(v) {
  const s = v.salario;
  if (!s) return "";
  const d = v.diarias || { total: 0, viagens: [], fonte: "" };
  const meses = Object.entries(s.meses);
  const saiu = s.periodos.every(([, fim]) => fim);
  const periodos = s.periodos.map(([i, f]) => `${fmtData(i)} a ${f ? fmtData(f) : "hoje"}`).join("; ");
  const nm = meses.length === 1 ? "1 mês pago" : `${meses.length} meses pagos`;
  const nv = d.viagens.length === 1 ? "1 viagem" : `${d.viagens.length} viagens`;
  return `
    <h2>Quanto recebeu</h2>
    <div class="resumo salario">
      <div class="caixa"><div class="rot">Total recebido da Câmara</div>
        <div class="grande-num dinheiro">${valorR(s.total_bruto + d.total)}</div>
        <div class="mudo">de ${fmtMes(meses[0][0])} a ${fmtMes(s.ultimo_mes)}: salário bruto + diárias de viagem</div></div>
      <div class="caixa"><div class="rot">${saiu ? "Último subsídio mensal" : "Subsídio mensal atual"}</div>
        <div class="grande-num dinheiro">${valorR(s.subsidio_atual)}</div>
        <div class="mudo">valor fixo do cargo, igual para todos os vereadores</div></div>
    </div>
    <table class="votos conta">
      <tr><td>Salário bruto (${nm})</td><td><a href="${esc(s.fonte)}" target="_blank" rel="noopener">${fmtR(s.total_bruto)}</a></td></tr>
      <tr><td>Diárias de viagem (${d.viagens.length ? nv : "nenhuma"})</td><td><a href="${esc(d.fonte || "")}" target="_blank" rel="noopener">${fmtR(d.total)}</a></td></tr>
      <tr><td><b>Total</b></td><td><b>${fmtR(s.total_bruto + d.total)}</b></td></tr>
    </table>
    <p class="mudo">Período no cargo, segundo a folha da Câmara: ${periodos}.${saiu ? " Não está mais no cargo." : ""}</p>
    <details class="tipo"><summary><span>Salário mês a mês</span><span class="qtd">${meses.length}</span></summary>
      <table class="votos" style="margin:0 16px 14px;width:calc(100% - 32px)">${meses.slice().reverse().map(([m, val]) => `<tr><td>${fmtMes(m)}</td><td>${fmtR(val)}</td></tr>`).join("")}</table>
    </details>
    ${d.viagens.length ? `<details class="tipo"><summary><span>Viagens pagas com diárias</span><span class="qtd">${d.viagens.length}</span></summary>
      <ul class="viagens">${d.viagens.map((x) => `<li><b>${esc(x.destino || "")}</b> · ${fmtData(x.saida)}${x.retorno && x.retorno !== x.saida ? " a " + fmtData(x.retorno) : ""} · ${x.dias} ${x.dias == 1 ? "diária" : "diárias"} · <b>${fmtR(x.valor)}</b><br><span class="mudo">${esc(x.motivo)} (empenho ${esc(x.empenho || "")})</span></li>`).join("")}</ul>
    </details>` : ""}
    <p class="mudo">Fonte: <a href="${esc(s.fonte)}" target="_blank" rel="noopener">folha de pagamento</a> e <a href="${esc(d.fonte || "")}" target="_blank" rel="noopener">diárias</a> no Portal da Transparência da Câmara. Valores brutos, antes dos descontos de imposto e previdência. Segundo a própria Câmara, os vereadores de Petrópolis não recebem verba de gabinete nem 13º salário. Mês com valor diferente do subsídio pode ter pagamento proporcional (entrada, saída ou licença) ou adicional por cargo na Mesa Diretora.</p>`;
}

/* ---------------- ficha do vereador ---------------- */
async function paginaFicha(meta, slug) {
  const v = meta.vereadores.find((x) => x.slug === slug);
  if (!v) { $app.innerHTML = `<p>Vereador não encontrado. <a href="#/">Voltar</a></p>`; return; }
  document.title = `${v.nome} — Radar Petrópolis`;
  $app.innerHTML = `<a class="voltar" href="#/">← Todos os vereadores</a><p class="carregando">Carregando propostas…</p>`;
  if (!cache[slug]) cache[slug] = await (await fetch(`dados/v/${encodeURIComponent(slug)}.json`)).json();
  const props = cache[slug];
  const [ini] = meta.periodo_propostas;

  const porCat = {};
  for (const p of props) (porCat[p.cat || "outros"] ||= []).push(p);
  const cats = (meta.categorias || []).filter((c) => {
    const r = v.categorias?.[c.chave];
    return r ? r.lista + r.sem_lista > 0 : (porCat[c.chave] || []).length > 0;
  });
  const anos = Object.entries(v.propostas_por_ano).sort();
  const coautor = v.propostas_total - v.como_primeiro_autor;
  const leis = v.perfil_oficial_mandato?.leis_aprovadas;
  const rm = v.registro_mandato_2025;
  const notaMandato = rm?.observacao
    ? `<div class="aviso"><p><strong>Registro da Câmara sobre o mandato:</strong> ${esc(rm.observacao)} (<a href="${esc(rm.fonte)}" target="_blank" rel="noopener">fonte</a>)</p></div>`
    : (!rm || !rm.titular)
      ? `<div class="aviso"><p>Não está entre os titulares do registro de mandatos 2025–2028 da Câmara. Os números abaixo valem só para o período em que exerceu o mandato. O sistema público não informa quando assumiu ou deixou a vaga.</p></div>`
      : "";

  const h = v.historico_2021_2024;
  const blocoHist = h ? `
    <h2>Legislatura passada (2021–2024)</h2>
    <div class="resumo">
      <div class="caixa"><div class="rot">Presença em sessões</div>
        <div class="grande-num"><a href="${esc(h.fonte)}" target="_blank" rel="noopener">${fmtN(h.presente)}</a></div>
        <div class="mudo">sessões em que constou na lista de presença, de ${fmtN(h.sessoes_com_registro)} com lista registrada</div></div>
      <div class="caixa"><div class="rot">Votos registrados</div>
        <div class="grande-num"><a href="${esc(h.fonte)}" target="_blank" rel="noopener">${fmtN(h.votos_total)}</a></div>
        <div class="mudo">votações nominais registradas no sistema</div></div>
    </div>
    <p class="mudo">Período do mandato no registro da Câmara: ${fmtData(h.mandato[0])} a ${fmtData(h.mandato[1])}${h.titular ? "" : " (como suplente)"}. O sistema registra votos nominais de jun/2021 a nov/2024.</p>
    ${h.titular ? "" : `<p class="mudo"><strong>Estimativa:</strong> para suplentes, o registro da Câmara não traz as datas exatas de entrada e saída do cargo. Por isso o número de sessões consideradas é uma estimativa feita por nós.</p>`}
    ${h.sessoes_fora_do_exercicio ? `<p class="mudo">${fmtN(h.sessoes_fora_do_exercicio)} sessões ficaram fora da conta: em meses inteiros sem nenhuma presença e nenhum voto registrado, o mais provável é que não estivesse no exercício do mandato (licença ou vaga devolvida ao titular). Isso não é contado como falta.</p>` : ""}
    <table class="votos">${Object.entries(h.votos).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<tr><td>${esc(k)}</td><td>${fmtN(n)}</td></tr>`).join("")}</table>
    <p class="mudo">"Não votou" inclui quando o(a) vereador(a) estava fora do plenário na hora daquela votação, mesmo tendo assinado a presença da sessão. Votações simbólicas (sem voto nominal) não entram nesta conta.</p>
    <p class="mudo">Fonte: SAPL da Câmara, conferido por amostragem com as atas oficiais. Só contam as sessões em que o sistema registrou a lista de presença. Sessão sem registro não é tratada como falta.</p>` : "";

  $app.innerHTML = `
    <a class="voltar" href="#/">← Todos os vereadores</a>
    <div class="ficha-topo">
      ${foto(v, "grande")}
      <div><h1>${esc(v.nome)}</h1>
        <div class="partido">${esc(v.partido)}${v.nome_completo && v.nome_completo !== v.nome ? ` · ${esc(v.nome_completo)}` : ""}</div></div>
    </div>
    <p class="contato">
      <a href="${esc(v.perfil_oficial)}" target="_blank" rel="noopener">Perfil oficial na Câmara ↗</a><br>
      ${v.email_gabinete ? `E-mail do gabinete: <a href="mailto:${esc(v.email_gabinete)}">${esc(v.email_gabinete)}</a><br>` : ""}
      Telefone da Câmara: <a href="tel:+552422919200">${TELEFONE_CAMARA}</a>
    </p>

    ${notaMandato}
    <h2>O que apresentou no mandato atual</h2>
    <div class="resumo">
      <div class="caixa"><div class="rot">Propostas (perfil oficial)</div>
        <div class="grande-num"><a href="${esc(v.perfil_oficial)}" target="_blank" rel="noopener">${fmtN(totalOficial(v))}</a></div>
        <div class="mudo">total que a Câmara publica no perfil</div></div>
      ${leis != null ? `<div class="caixa"><div class="rot">Leis aprovadas (perfil oficial)</div>
        <div class="grande-num"><a href="${esc(v.perfil_oficial)}" target="_blank" rel="noopener">${fmtN(leis)}</a></div>
        <div class="mudo">de autoria dele(a), segundo a Câmara</div></div>` : ""}
    </div>
    <p class="mudo">Com lista pública desde ${fmtData(ini)}: ${fmtN(v.propostas_total)} (${anos.map(([a, n]) => `${a}: ${fmtN(n)}`).join(" · ")})${coautor > 0 ? `, das quais ${fmtN(coautor)} assinadas junto com outros` : ""}.</p>
    ${blocoSalario(v)}
    ${v.propostas_total === 0 ? `<div class="aviso"><p>O sistema da Câmara não mostra propostas com o nome deste(a) vereador(a) no período. Isso pode acontecer por licença, posse como suplente ou registro no sistema, e <strong>não significa, sozinho, falta de trabalho</strong>.</p></div>` : ""}
    <h2>Separado por assunto</h2>
    <p class="mudo">Toque em cada grupo para ver a lista. Cada proposta tem link para a página oficial. <a href="#/regra">Como separamos?</a></p>
    ${props.length ? `<label for="filtro" class="mudo">Procurar nas propostas (rua, bairro, assunto)</label>
    <input id="filtro" class="busca" type="search" placeholder="Ex.: Itaipava, iluminação, escola…" autocomplete="off">` : ""}
    <div id="tipos"></div>
    ${blocoHist}
    <h2>Presença e votos de 2025 em diante</h2>
    <p>A Câmara não publica esses dados em formato aberto desde novembro de 2024. Quando forem publicados, eles aparecerão aqui.</p>`;

  const $t = document.getElementById("tipos");
  const POR_PAGINA = 30;
  const listaDe = (chave, t) => {
    const l = porCat[chave] || [];
    return t ? l.filter((p) => semAcento(p.ementa).includes(t)) : l;
  };
  const desenhaTipos = (q = "") => {
    const t = semAcento(q.trim());
    $t.innerHTML = cats.map((c, i) => {
      const lista = listaDe(c.chave, t);
      const r = v.categorias?.[c.chave] || { lista: lista.length, sem_lista: 0, sem_lista_tipos: {} };
      if (t && !lista.length) return "";
      const tiposLista = {};
      for (const p of lista) tiposLista[p.tipo] = (tiposLista[p.tipo] || 0) + 1;
      const ocult = Object.entries(r.sem_lista_tipos || {}).sort((a, b) => b[1] - a[1]);
      return `<details class="tipo" data-i="${i}" ${t ? "open" : ""}>
        <summary><span>${esc(c.nome)}</span><span class="qtd">${fmtN(t ? lista.length : r.lista + r.sem_lista)}</span></summary>
        <p class="explica">${esc(c.explica)}</p>
        ${Object.keys(tiposLista).length > 1 ? `<p class="explica">Tipos oficiais: ${Object.entries(tiposLista).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${esc(k)} (${fmtN(n)})`).join(", ")}.</p>` : ""}
        ${!t && ocult.length ? `<p class="explica"><strong>${fmtN(r.sem_lista)} sem lista pública:</strong> ${ocult.map(([k, n]) => `${esc(k)} (${fmtN(n)})`).join(", ")}. O perfil oficial conta estes documentos, mas a busca pública da Câmara não permite abri-los um a um.</p>` : ""}
        <ul class="props"></ul></details>`;
    }).join("") || `<p class="mudo">Nenhuma proposta com esse termo.</p>`;
    $t.querySelectorAll("details").forEach((d) => {
      const lista = listaDe(cats[+d.dataset.i].chave, t);
      let mostradas = 0;
      const ul = d.querySelector(".props");
      const mais = () => {
        const fatia = lista.slice(mostradas, mostradas + POR_PAGINA);
        ul.insertAdjacentHTML("beforeend", fatia.map((p) => `
          <li><span class="meta">${fmtData(p.data)} · ${esc(p.tipo)} nº ${esc(p.numero)} · processo ${esc(p.processo)}${p.autor && semAcento(p.autor) !== semAcento(v.nome) ? ` · autor principal: ${esc(p.autor)}` : ""}</span>
            ${esc(p.ementa || "(sem resumo no sistema)")}
            <a href="${esc(p.url)}" target="_blank" rel="noopener">ver na Câmara ↗</a></li>`).join(""));
        mostradas += fatia.length;
        d.querySelector(".mais")?.remove();
        if (mostradas < lista.length)
          d.insertAdjacentHTML("beforeend", `<button class="mais" type="button">Mostrar mais (${fmtN(lista.length - mostradas)})</button>`);
        d.querySelector(".mais")?.addEventListener("click", mais);
      };
      const abrir = () => { if (!mostradas) mais(); };
      if (d.open) abrir();
      d.addEventListener("toggle", () => d.open && abrir());
    });
  };
  desenhaTipos();
  let tm;
  document.getElementById("filtro")?.addEventListener("input", (e) => { clearTimeout(tm); tm = setTimeout(() => desenhaTipos(e.target.value), 250); });
}

/* ---------------- bairros e ruas (Passo 4) ---------------- */
let LOCAIS = null;
async function carregaLocais() {
  if (!LOCAIS) {
    $app.innerHTML = `<p class="carregando">Carregando pedidos…</p>`;
    LOCAIS = await (await fetch("dados/locais.json", { cache: "no-cache" })).json();
    LOCAIS.temaNome = Object.fromEntries(LOCAIS.temas.map((t) => [t.chave, t.nome]));
    for (const p of LOCAIS.pedidos) p._q = semAcento(`${p.e} ${p.b || ""}`);
  }
  return LOCAIS;
}
const itemPedido = (L, p) => `
  <li><span class="meta"><span class="etq" style="${corTema(p.t)}">${esc(L.temaNome[p.t])}</span> ${fmtData(p.d.slice(0, 10))} · <a href="#/v/${esc(p.v)}">${esc(L.nomes[p.v])}</a> · Indicação nº ${esc(p.n)}${p.b ? ` · ${esc(p.b)}` : ""}</span>
    ${esc(p.e)} <a href="${esc(p.u)}" target="_blank" rel="noopener">ver na Câmara ↗</a></li>`;

// Lista com "mostrar mais", reaproveitada nas páginas de bairro e de busca.
function listaPaginada($ul, itens, render, porPagina = 30) {
  let n = 0;
  const mais = () => {
    $ul.querySelector(".mais-li")?.remove();
    $ul.insertAdjacentHTML("beforeend", itens.slice(n, n + porPagina).map(render).join(""));
    n += porPagina;
    if (n < itens.length) {
      $ul.insertAdjacentHTML("beforeend", `<li class="mais-li"><button class="mais" type="button">Mostrar mais (${fmtN(itens.length - n)})</button></li>`);
      $ul.querySelector(".mais").addEventListener("click", mais);
    }
  };
  $ul.innerHTML = itens.length ? "" : `<li class="mudo">Nenhum pedido encontrado.</li>`;
  mais();
}

const opcoesTema = (L, sel = "") => `<option value="">Todos os assuntos</option>` +
  L.temas.map((t) => `<option value="${t.chave}" ${t.chave === sel ? "selected" : ""}>${esc(t.nome)}</option>`).join("");

async function paginaBairros() {
  document.title = "Pedidos por bairro e rua — Radar Petrópolis";
  const L = await carregaLocais();
  const c = L.cobertura;
  const bairros = Object.entries(L.bairros).sort((a, b) => b[1].total - a[1].total);
  $app.innerHTML = `
    <a class="voltar" href="#/">← Todos os vereadores</a>
    <h1>Pedidos para o seu bairro</h1>
    <p>Procure sua rua ou seu bairro e veja quais vereadores pediram melhorias ali, com link para cada pedido oficial (Indicação ao Prefeito).</p>
    <label for="q" class="mudo">Rua, bairro ou assunto</label>
    <input id="q" class="busca" type="search" placeholder="Ex.: Rua Bingen, Itaipava, bueiro…" autocomplete="off">
    <label for="tema" class="mudo">Assunto</label>
    <select id="tema" class="busca">${opcoesTema(L)}</select>
    <p class="mudo" id="qtd"></p>
    <ul class="props solta" id="res"></ul>
    <div id="bairros">
      <h2>Bairros</h2>
      <p class="mudo">Número de pedidos que citam cada bairro. <a href="#/repetidos">Ver ruas com vários pedidos sobre o mesmo assunto →</a></p>
      <ul class="bairros">${bairros.map(([b, g]) => `<li><a href="#/bairro/${encodeURIComponent(b)}">${esc(b)}</a><span class="mudo">${fmtN(g.total)}</span></li>`).join("")}</ul>
    </div>
    <p class="mudo">O bairro e a rua são lidos do resumo oficial de cada pedido. Foi possível identificar o bairro em ${fmtN(c.com_bairro)} de ${fmtN(c.pedidos)} pedidos e a rua em ${fmtN(c.com_rua)}. Quando o resumo não diz, o pedido aparece só na busca por palavra. <a href="#/regra">Como separamos</a>.</p>`;
  const $q = document.getElementById("q"), $t = document.getElementById("tema");
  const qInicial = new URLSearchParams(location.hash.split("?")[1] || "").get("q");
  if (qInicial) $q.value = qInicial;
  const busca = () => {
    const q = semAcento($q.value.trim()), t = $t.value;
    const ativo = q.length >= 3 || t;
    document.getElementById("bairros").hidden = !!ativo;
    if (!ativo) { document.getElementById("res").innerHTML = ""; document.getElementById("qtd").textContent = ""; return; }
    const termos = q.split(/\s+/).filter(Boolean);
    const achados = L.pedidos.filter((p) => (!t || p.t === t) && termos.every((x) => p._q.includes(x)));
    document.getElementById("qtd").textContent = `${fmtN(achados.length)} pedidos encontrados, do mais recente ao mais antigo.`;
    listaPaginada(document.getElementById("res"), achados, (p) => itemPedido(L, p));
  };
  let tm;
  $q.addEventListener("input", () => { clearTimeout(tm); tm = setTimeout(busca, 250); });
  $t.addEventListener("change", busca);
  if (qInicial) busca();
}

async function paginaBairro(nome) {
  const L = await carregaLocais();
  const g = L.bairros[nome];
  if (!g) { $app.innerHTML = `<p>Bairro não encontrado. <a href="#/bairros">Voltar</a></p>`; return; }
  document.title = `${nome} — Radar Petrópolis`;
  const pedidos = L.pedidos.filter((p) => p.b === nome);
  const temas = Object.entries(g.temas).sort((a, b) => b[1] - a[1]);
  const vers = Object.entries(g.vereadores).sort((a, b) => b[1] - a[1] || L.nomes[a[0]].localeCompare(L.nomes[b[0]]));
  const rep = L.repetidos.filter((r) => r.bairro === nome);
  $app.innerHTML = `
    <a class="voltar" href="#/bairros">← Todos os bairros</a>
    <h1>${esc(nome)}</h1>
    <p>${fmtN(g.total)} pedidos de melhoria ao Prefeito citam este bairro desde ${fmtData(META.periodo_propostas[0])}.</p>
    <h2>Por assunto</h2>
    <table class="votos">${temas.map(([t, n]) => `<tr><td><a href="#" data-tema="${t}">${esc(L.temaNome[t])}</a></td><td>${fmtN(n)}</td></tr>`).join("")}</table>
    <h2>Quem pediu</h2>
    <table class="votos">${vers.map(([v, n]) => `<tr><td><a href="#/v/${esc(v)}">${esc(L.nomes[v])}</a></td><td>${fmtN(n)}</td></tr>`).join("")}</table>
    <p class="mudo">Mostra quem apresentou pedidos citando este bairro. Não mede a qualidade do trabalho nem se o pedido foi atendido.</p>
    ${rep.length ? `<p><a href="#/repetidos/${encodeURIComponent(nome)}">${fmtN(rep.length)} ruas deste bairro têm vários pedidos sobre o mesmo assunto →</a></p>` : ""}
    <h2>Todos os pedidos</h2>
    <label for="tema" class="mudo">Assunto</label>
    <select id="tema" class="busca">${opcoesTema(L)}</select>
    <ul class="props solta" id="res"></ul>`;
  const $t = document.getElementById("tema");
  const desenha = () => listaPaginada(document.getElementById("res"), pedidos.filter((p) => !$t.value || p.t === $t.value), (p) => itemPedido(L, p));
  $t.addEventListener("change", desenha);
  $app.querySelectorAll("[data-tema]").forEach((a) => a.addEventListener("click", (e) => {
    e.preventDefault(); $t.value = a.dataset.tema; desenha(); $t.scrollIntoView({ behavior: "smooth" });
  }));
  desenha();
}

async function paginaRepetidos(bairroSel = "") {
  document.title = "Pedidos repetidos — Radar Petrópolis";
  const L = await carregaLocais();
  const bairros = [...new Set(L.repetidos.map((r) => r.bairro))].sort((a, b) => a.localeCompare(b));
  $app.innerHTML = `
    <a class="voltar" href="#/bairros">← Pedidos por bairro</a>
    <h1>Mesma rua, mesmo assunto, mais de uma vez</h1>
    <p>Ruas que receberam dois ou mais pedidos sobre o mesmo assunto, em datas diferentes. Isso pode indicar um problema que continua, ou que a rua tem muitos pontos com o mesmo tipo de problema.</p>
    <div class="aviso"><p><strong>Atenção:</strong> pedido repetido não prova que o primeiro não foi atendido. Numa rua longa, os pedidos podem ser para pontos diferentes. Leia cada pedido no link oficial.</p></div>
    <label for="b" class="mudo">Bairro</label>
    <select id="b" class="busca"><option value="">Todos os bairros</option>${bairros.map((b) => `<option ${b === bairroSel ? "selected" : ""}>${esc(b)}</option>`).join("")}</select>
    <label for="tema" class="mudo">Assunto</label>
    <select id="tema" class="busca">${opcoesTema(L)}</select>
    <p class="mudo" id="qtd"></p>
    <div id="res"></div>`;
  const $b = document.getElementById("b"), $t = document.getElementById("tema");
  const desenha = () => {
    const gs = L.repetidos.filter((r) => (!$b.value || r.bairro === $b.value) && (!$t.value || r.tema === $t.value));
    document.getElementById("qtd").textContent = `${fmtN(gs.length)} ruas. As com mais pedidos aparecem primeiro.`;
    const $r = document.getElementById("res");
    let n = 0;
    const mais = () => {
      $r.querySelector(".mais")?.remove();
      $r.insertAdjacentHTML("beforeend", gs.slice(n, n + 20).map((r) => `
        <details class="tipo"><summary><span>${esc(r.rua)}, ${esc(r.bairro)}<br><span class="mudo">${esc(L.temaNome[r.tema])} · de ${fmtData(r.primeiro)} a ${fmtData(r.ultimo)} · ${r.vereadores.length > 1 ? `${r.vereadores.length} vereadores` : esc(L.nomes[r.vereadores[0]])}</span></span><span class="qtd">${fmtN(r.itens.length)}</span></summary>
          <ul class="props">${r.itens.map((i) => itemPedido(L, L.pedidos[i])).join("")}</ul></details>`).join(""));
      n += 20;
      if (n < gs.length) {
        $r.insertAdjacentHTML("beforeend", `<button class="mais" type="button">Mostrar mais (${fmtN(gs.length - n)})</button>`);
        $r.querySelector(".mais").addEventListener("click", mais);
      }
    };
    $r.innerHTML = gs.length ? "" : `<p class="mudo">Nada encontrado.</p>`;
    mais();
  };
  $b.addEventListener("change", desenha);
  $t.addEventListener("change", desenha);
  desenha();
}

/* ---------------- como classificamos ---------------- */
function paginaRegra(meta) {
  document.title = "Como separamos as propostas — Radar Petrópolis";
  $app.innerHTML = `
    <a class="voltar" href="#/">← Todos os vereadores</a>
    <h1>Como separamos as propostas</h1>
    <p>A Câmara usa dezenas de tipos de documento. Para facilitar, juntamos os tipos em grupos. <strong>A mesma regra vale para todos os vereadores, de todos os partidos.</strong> Ela é aplicada por um programa, sem escolha manual caso a caso.</p>
    <h2>Os grupos</h2>
    ${(meta.categorias || []).map((c) => `<p><strong>${esc(c.nome)}.</strong> ${esc(c.explica)}</p>`).join("")}
    <h2>A regra</h2>
    <ol>
      <li><strong>Primeiro vale o tipo oficial</strong> que a própria Câmara dá ao documento. Indicação vai para "Pedidos de melhoria". Requerimento de Informação vai para "Perguntas e cobranças". Emendas vão para "Mudanças em projetos e no orçamento". Encaminhamentos de prêmio, medalha, título, diploma ou selo vão para "Homenagens". Moções ficam em grupo próprio.</li>
      <li><strong>Projetos de lei, de resolução e de decreto legislativo</strong> vão para "Propostas de lei", <em>exceto</em> quando o resumo oficial mostra que o projeto serve só para:
        <ul>
          <li>dar ou mudar o nome de rua, praça, ponte ou outro lugar ("denomina…");</li>
          <li>conceder título, diploma, medalha, prêmio ou utilidade pública ("concede…");</li>
          <li>criar data comemorativa ou de conscientização: dia, semana, mês (como "Novembro Roxo"), festa, festival ou inclusão no calendário oficial;</li>
          <li>declarar ou reconhecer patrimônio cultural.</li>
        </ul>
        Nesses casos, o projeto vai para "Homenagens, nomes e datas".</li>
      <li><strong>Continuam como lei</strong>, mesmo citando data ou patrimônio, os projetos que têm efeito prático: tombamento (proteção legal), feriado, e mudança ou revogação de lei que já existe.</li>
      <li><strong>Documentos sem lista pública:</strong> alguns tipos (Requerimento de Informação, Moção, Requerimento e alguns prêmios) não podem ser abertos um a um na busca da Câmara. Usamos a contagem que a Câmara publica no perfil oficial de cada vereador e classificamos só pelo tipo.</li>
    </ol>
    <h2>Bairro, rua e assunto dos pedidos</h2>
    <p>Nos pedidos de melhoria ao Prefeito (Indicações), um programa lê o resumo oficial e anota:</p>
    <ul>
      <li><strong>Bairro:</strong> o nome que vem depois da palavra "bairro". Se ela não aparece, vale um nome de bairro conhecido citado no texto, desde que não faça parte do nome de uma rua (por exemplo, "Rua Itaipava" não conta como bairro Itaipava). A lista de bairros foi montada com os nomes que aparecem nos próprios pedidos.</li>
      <li><strong>Rua:</strong> o primeiro nome de rua, estrada, avenida, travessa, servidão, praça, ladeira ou vila citado no texto.</li>
      <li><strong>Assunto:</strong> o primeiro assunto cujas palavras aparecem no texto, nesta ordem: bueiros e drenagem, iluminação, poda, limpeza, encostas, buracos, ônibus, trânsito, água, saúde, escolas, praças, outras obras. O que não se encaixa vai para "Outros assuntos".</li>
      <li><strong>Pedidos repetidos:</strong> mesma rua, mesmo bairro e mesmo assunto, em datas diferentes. Pedido repetido não prova que o anterior não foi atendido.</li>
    </ul>
    <p>Quando o resumo não informa o bairro ou a rua, o campo fica vazio. Nada é adivinhado.</p>
    <h2>Limites</h2>
    <p>A regra lê apenas o resumo oficial (ementa). Um projeto com resumo mal escrito pode cair no grupo errado. Se você encontrar um caso assim, avise. Corrigimos a regra para todos, nunca só para um vereador.</p>
    <p class="mudo">O código da regra é aberto e fica no arquivo coleta/classificar.py do projeto.</p>`;
}

/* ---------------- rotas ---------------- */
async function rota() {
  try {
    const meta = await carregaMeta();
    const m = location.hash.match(/^#\/v\/([a-z0-9\-]+)/);
    const h = location.hash;
    if (m) await paginaFicha(meta, m[1]);
    else if (h.startsWith("#/regra")) paginaRegra(meta);
    else if (h.startsWith("#/bairros")) await paginaBairros();
    else if (h.startsWith("#/bairro/")) await paginaBairro(decodeURIComponent(h.slice(9)));
    else if (h.startsWith("#/repetidos")) await paginaRepetidos(decodeURIComponent(h.slice(12)));
    else await paginaInicial(meta);
    window.scrollTo(0, 0);
    $app.focus({ preventScroll: true });
  } catch (e) {
    console.error(e);
    $app.innerHTML = `<p>Não foi possível carregar os dados agora. Tente de novo em alguns minutos.</p>`;
  }
}
window.addEventListener("hashchange", rota);
rota();
