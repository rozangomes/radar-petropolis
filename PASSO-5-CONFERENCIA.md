# Passo 5 — Conferência dos números (11/12/2026)

Os números do site foram comparados com outras fontes oficiais da Câmara: o perfil de cada vereador no SICAM, o cadastro de mandatos do SAPL e as **atas** em PDF. Abaixo está o que bateu, o que não bateu e o que foi corrigido.

## Resumo

| Verificação | Resultado |
|---|---|
| Total de propostas × perfil oficial (20 vereadores) | **Não batia**: o site mostrava menos. Causa encontrada e corrigida |
| Histórico 2021–2024 ligado à pessoa certa | **2 erros** (Júnior Coruja e Léo França sem histórico). Corrigido |
| Presença de suplentes | **Erro grave evitado**: Léo França aparecia com 44%. Corrigido para estimativa conservadora |
| Presença do SAPL × atas | **Bate** nas sessões conferidas |
| Votos nominais do SAPL × atas | **Bate** item por item nas votações conferidas |
| Presença no perfil oficial do SICAM | **Não confiável**: mostra 0% para todos os atuais e 50% para quem o SAPL registra 99,4%. Não usamos |

---

## 1. Propostas: site × perfil oficial

Todos os perfis oficiais mostravam **mais** propostas que o site. A diferença vai de 0 (Adenilson) a 241 (Júlia Casamasso: 369 × 610).

**Causa:** o perfil oficial publica a contagem por tipo, e a soma bate exatamente. A **busca pública da Câmara esconde alguns tipos**: Requerimento de Informação, Moção, Requerimento, Moção de Apoio, Projeto de Decreto Legislativo e vários prêmios. Mesmo pedindo esses tipos pelo código, a API devolve zero. No caso da Júlia: 172 Requerimentos de Informação + 33 Moções + 9 Requerimentos + 27 outros = 241.

**Correção:** o site agora mostra o **total do perfil oficial** (com link para ele) e o número de **leis aprovadas** informado pela Câmara. Os documentos sem lista pública aparecem num grupo próprio, só com os totais por tipo e uma explicação.

> Isso é relevante para o Passo 3: os **Requerimentos de Informação**, que são as "perguntas e cobranças" ao Executivo, são justamente o que a Câmara não deixa consultar um a um. Vale incluir no pedido e-SIC.

## 2. Ligação SAPL ↔ SICAM

O SAPL tem **cadastros duplicados**: "Júnior Coruja" e "Junior Coruja" (ids 8 e 19), e "Léo França" duas vezes (ids 17 e 21). O coletor pegava o cadastro errado e esses dois ficavam sem histórico.

**Correção:** a ligação agora usa o nome parlamentar **ou** o nome completo e junta todos os cadastros da mesma pessoa. Todos os 10 que foram vereadores em 2021–2024 estão ligados. Os outros 8 que estavam no SAPL nessa época (Dr. Mauro Peralta, Hingo Hammes, Eduardo do Blog, Marcelo Chitão, Marcelo Lessa, Maurinho Branco, Ronaldo Ramos e Yuri Moura) não estão no mandato atual.

## 3. Presença de suplentes (o erro mais perigoso)

O Léo França é **suplente** no período 2022–2024. O cadastro diz que o mandato vai de 31/08/2022 a 31/12/2024, mas ele tem **zero registros de presença e de voto de dez/2023 a nov/2024**. Nas atas desse período, as votações em bloco têm 15 votos (todas as cadeiras) sem ele. Na prática, ele não estava no cargo. Contar esses meses como falta daria **44% de presença**, o que seria uma acusação falsa.

**Correção (regra conservadora):** o mês em que a pessoa não tem **nenhum** registro de presença **e nenhum** voto nominal (nem "Não votou") fica fora da conta. O resultado do Léo França passou a **132 de 171 sessões (77,2%)**, com 131 sessões excluídas. Para todos os titulares, nada mudou. O site avisa que o número de suplentes é **estimativa**.

> Ainda pode haver meses parciais (ex.: out/2022, com 8 de 12 sessões) em que o suplente alternou com o titular. Por isso o número é marcado como estimativa. A resposta do e-SIC (datas de posse e licença) permitiria fazer a conta exata.

## 4. Presença e votos do SAPL × atas oficiais

Foram sorteadas 4 sessões (uma por ano). As atas são PDF escaneado, então foram lidas como imagem.

- **Sessão de 14/08/2024 (84ª):** a ata registra "aprovado com 13 votos, ausência de Octavio Sampaio e Ronaldo Ramos". No SAPL, os mesmos dois aparecem como "Não votou" ✔. "Aprovado com 14 votos, ausência do Vereador Dudu" ✔. "11 votos, ausentes Dudu, Hingo Hammes, Júnior Coruja e Marcelo Lessa" ✔. As indicações foram "aprovadas em bloco com 15 votos", e o SAPL registra 15 presentes ✔.
- **Sessão de 18/05/2023 (51ª):** a ata diz "Veto derrubado com 08 votos; Dr. Mauro Peralta votou a favor do Veto". No SAPL: 8 "Não", 1 "Sim" (Dr. Mauro), e Gilda e Octavio como "Não votou" ✔. Dudu, Júnior Coruja, Junior Paixão e Léo França estão ausentes da sessão nas duas fontes ✔.

**Uma nuance que o site agora explica:** a ata registra ausência **em cada votação**. Alguém pode assinar a presença na sessão e estar fora do plenário numa votação. No SAPL isso aparece como "Não votou", e o site diz isso ao lado do número.

## 5. Presença no perfil oficial do SICAM

O perfil de cada vereador no SICAM mostra "Média em Sessões: **0%**" para todos no mandato atual. Para o Domingos Protetor, mostra "Média de Presença (Geral): **50%**", enquanto os registros do SAPL, conferidos com as atas, dão 99,4%. Esse campo do SICAM **não é usado** no site.

## 6. Anos zerados

- **Fred Procópio:** o registro da Câmara diz "Assumiu o Cargo de Secretário de Governo", e o suplente **Carlos Alberto** "assumiu a vaga". O site mostra essas observações oficiais na ficha.
- **Domingos Protetor (só 2026), Henrique Laranja (só 2025), Adenilson Honorato e Antonio Cesar:** não estão entre os 15 titulares do cadastro de mandatos 2025–2028. O sistema público não informa as datas de posse e saída. O site avisa isso na ficha, sem tirar conclusão.

## O que continua sem confirmação

- Datas exatas de posse e licença de suplentes em 2025–2026 (dependem do e-SIC).
- Presença e votos de 2025 em diante (não publicados).
- O conteúdo dos documentos sem lista pública (Requerimentos de Informação, Moções etc.).
- A conferência com atas foi **por amostragem** (2 sessões lidas em detalhe). Vale repetir com mais sessões antes de uma divulgação grande.

## Antes de divulgar, confira você também

Abra o perfil oficial de 2 ou 3 vereadores (link "Perfil oficial na Câmara" em cada ficha) e compare o total de propostas e de leis aprovadas com o site.
