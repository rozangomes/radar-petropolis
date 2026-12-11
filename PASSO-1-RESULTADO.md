# Passo 1 — Resultado: de onde vêm os dados da Câmara de Petrópolis

Teste feito em 11/12/2026, com coleta de verdade e não por suposição. Os scripts usados estão em [coleta/](coleta/).

## Resumo em uma frase

**As propostas existem de 2021 até hoje. Presença e voto de cada vereador só existem em formato de dado até nov/2024.** Para a legislatura atual (2025–2028), nenhum dos dois sistemas publica presença nem voto nominal de forma aproveitável.

---

## O que existe, o que não existe

| Dado | 2021–2024 (legislatura passada) | 2025–2026 (legislatura atual) |
|---|---|---|
| Lista de vereadores, partido e foto | SAPL e SICAM | SICAM (lista + pauta JSON traz nome, partido e foto do TSE) |
| Propostas com autor | SAPL e SICAM | **SICAM** (busca `api.sicam.app/pesquisar`) |
| Tramitação e resultado (aprovado/rejeitado) | SAPL | **SICAM**, como texto na página do processo (ex.: "Rejeitado na Sessão de 25/02/2026") |
| Sessões e pauta de cada sessão | SAPL | **SICAM** (`/Integracao/?Pauta/{id}/Json`, IDs ~1383 a ~1625) |
| Vídeo da sessão (YouTube) | — | SICAM (campo `URL` da sessão) |
| **Presença por vereador** | **SAPL** (até 07/11/2024) | **Não existe como dado.** A página de votação por sessão é um modelo vazio (mostra sempre "18 presentes, 6 processos" e lista nada) |
| **Voto nominal** | **SAPL** (03/06/2021 a 14/11/2024) | **Não existe como dado.** A API `api.sicam.app/votacao/v2` responde `[]` para todos os ~40 processos testados |
| Atas | SAPL (PDF) | **Não publicadas no SICAM**: a busca de atas retorna "0 atas" e o campo `CaminhoAta` vem vazio em todas as sessões |

## Cobertura ano a ano

| Ano | SAPL: propostas | SAPL: sessões | SICAM: processos |
|---|---|---|---|
| 2021 | 9.896 | 140 | 9.345 |
| 2022 | 6.583 | 133 | 5.929 |
| 2023 | 6.804 | 132 | 5.697 |
| 2024 | 3.877 | 121 | 3.713 |
| 2025 | 702 *(abandonado no início do ano)* | 57 *(sem presença)* | 9.866 |
| 2026 | 0 | 0 | 5.779 *(até 11/12)* |

**Conclusão:** para propostas, o **SICAM sozinho cobre tudo de 2021 a hoje**. O SAPL só serve para o histórico de presença e votos de 2021 a 2024.

---

## Números reais de um vereador: Domingos Protetor

Ele foi escolhido porque aparece nas duas legislaturas (SAPL id 1, autor 23; SICAM id 123).

**SAPL (2021–2024):**
- Sessões da legislatura: 526, das quais 521 têm algum registro de presença.
- **Presente em 518 de 521 = 99,4%** (2021: 135/138 · 2022: 133/133 · 2023: 131/131 · 2024: 119/119).
- **Votos nominais: 3.895** (Sim 3.533 · Não 267 · Não votou 91 · Abstenção 4), de 03/06/2021 a 14/11/2024.
- Propostas como autor ou coautor: 1.902 (2021: 200 · 2022: 562 · 2023: 789 · 2024: 351). Como primeiro autor: 1.736.

**SICAM (2021–2026):**
- Processos: 2021: 157 · 2022: 490 · 2023: 578 · 2024: 214 · **2025: 0** · 2026: 13. Total: 1.452.
- A maioria são indicações (1.134). Depois vêm Indicação Legislativa (79), Projeto de Lei (77) e Requerimento de Inclusão (74).

---

## Alertas que já apareceram (levar para o Passo 5)

1. **Erro de coleta que quase virou acusação.** Na primeira conta, a presença dele saiu **45%**, com 24 de 131 sessões em 2023. A causa era a API do SAPL **pular e repetir registros quando a paginação não é ordenada**. Com `o=id`, o resultado correto é 99,4%. **Regra para o robô: sempre paginar com ordem fixa.**
2. **SAPL e SICAM não batem nas propostas.** De 2021 a 2024, o SAPL conta 1.902 propostas dele (1.736 como primeiro autor) e o SICAM conta 1.439. É preciso descobrir a diferença, que pode vir de coautorias, de tipos que o SICAM não mostra ou de reclassificação, antes de exibir qualquer total.
3. **Zero propostas em 2025 no SICAM.** O vereador consta na lista atual, mas aparece com 0 processos em 2025 e só 13 em 2026. Pode ser licença, um cargo no Executivo ou um problema de cadastro. **Não publicar antes de checar na fonte oficial.**
4. **A "Pautas por ano" do SICAM vem incompleta.** Para 2026, a lista traz só 5 sessões, mas buscando pelo número da sessão (ID) aparecem outras, como a 1590 e a 1600. O robô precisa varrer pelos IDs.
5. **A pauta JSON traz CPF/CNPJ.** O campo `CPF` vem preenchido para vereadores e requerentes. **Não guardar e não exibir.** Só nome, partido e contato de gabinete.

---

## O que isso muda no projeto

- **Ficha do vereador (versão 1):** mostrar as propostas de 2021 a 2026 (SICAM) e, numa seção "legislatura passada", a presença e os votos de 2021 a 2024 (SAPL), com a data de corte bem visível.
- **Presença e votos de 2025 em diante:** o site deve dizer, sem acusar ninguém, algo como **"A Câmara não publica presença nem voto de cada vereador em formato aberto desde nov/2024."** Essa lacuna é, ela própria, um dado de transparência.
- **Caminhos para preencher a lacuna (decisão sua):**
  - (a) **Pedido via e-SIC** (cmpetropolis.eloweb.net/portaltransparencia/esic) pedindo as listas de presença e votação nominal de 2025 e 2026. É o caminho mais seguro e oficial.
  - (b) **Ler os vídeos das sessões** (YouTube) para extrair presença e votos. Dá muito trabalho, todo número vira estimativa e o risco de erro é alto.
  - (c) **Tipo "Requerimento justificativa ausência"** no SICAM: mostra quem justificou falta, mas **não é presença** e não pode ser usado como se fosse.
- **Bairros (Passo 4):** viável já. São cerca de 30 mil indicações com ementa em texto, como "...NA ESCOLA SÃO FRANCISCO DE ASSIS", que é a matéria-prima da busca por rua e bairro.
