# Radar Petrópolis — passo a passo

Adaptação do manual "Como criar o Radar da sua cidade" (radarptlandia.org, Hortolândia-SP) para a **Câmara Municipal de Petrópolis/RJ**.

---

## 0. O que já foi verificado (11/12/2026)

O teste de viabilidade do manual já foi feito. **Petrópolis passa**, com uma ressalva importante.

| Sistema | Endereço | O que tem | Situação |
|---|---|---|---|
| **SAPL** (o mesmo de Hortolândia) | https://sapl.petropolis.rj.leg.br/api/ | API aberta em JSON: vereadores, legislaturas, ~27,8 mil matérias, autorias, 583 sessões, ~7,4 mil registros de presença, ~18 mil votações e ~56 mil votos individuais | **Parado.** Última sessão registrada em jun/2025, última matéria em dez/2025, **nada de 2026** |
| **SICAM** (sistema atual) | https://petropolis.sicam.app/areapublica/ | Processos, parlamentares, pautas, atas, comissões, leis. A busca usa `api.sicam.app/pesquisar` | **Ativo.** É onde estão os dados de 2026 |
| Portal da Transparência | https://cmpetropolis.eloweb.net/portaltransparencia/ | Gastos, folha e e-SIC | Fora do escopo inicial |

**O que isso muda em relação ao manual:**
1. O robô precisa coletar de **duas fontes**: o SAPL para o histórico (2021 a 2025) e o SICAM para o período atual. Depois junta tudo sem duplicar.
2. O SAPL é fácil porque a API é documentada. O SICAM é a parte incerta, porque ainda não se sabe se ele entrega **presença** e **voto nominal** de forma estruturada ou só em ata (PDF). Isso define o tamanho do projeto e tem que ser resolvido no Passo 1.
3. Os tipos de proposta mudam de nome entre os dois sistemas (ex.: "Indicação Simples" no SAPL vira "Indicação" no SICAM). A classificação do Passo 3 precisa de uma tabela de equivalência.

---

> **Atualização (Passo 1 executado em 11/12/2026):** veja [PASSO-1-RESULTADO.md](PASSO-1-RESULTADO.md). Em resumo: o SICAM tem todas as propostas de 2021 até hoje; presença e voto nominal só existem no SAPL até nov/2024; para 2025 em diante não há presença nem voto publicados como dado.

---

## O que você precisa

- Claude com acesso à web e execução de código (este Claude Code já serve).
- Conta gratuita no GitHub.
- Uma tarde, ou duas por causa do segundo sistema.
- Opcional: domínio (ex.: `radarpetropolis.org`).

---

## Passo 1. Mapear as duas fontes de dados

É o passo mais importante, e em Petrópolis ele é maior do que em Hortolândia.

> **COPIE E COLE NO CLAUDE**
>
> Quero criar um site que mostre, só com dados oficiais, o que cada vereador de Petrópolis-RJ faz: presença nas sessões, propostas apresentadas e como votou. A Câmara tem dois sistemas:
> 1. SAPL antigo, com API em https://sapl.petropolis.rj.leg.br/api/ (dados até 2025);
> 2. SICAM atual em https://petropolis.sicam.app/areapublica/ (processos, parlamentares, pautas, atas), cuja busca chama api.sicam.app/pesquisar.
>
> Para cada sistema, descubra: (a) como baixar automaticamente a lista de vereadores, as propostas com autor, a presença em sessão e o voto nominal; (b) qual o período coberto; (c) o que só existe em PDF/ata. Diga exatamente onde termina um sistema e começa o outro, e se há sobreposição. Coleta devagar e se identificando, sem pesar no servidor. Me mostre os números reais de um vereador da legislatura atual (2025–2028) nas duas fontes.

**Não aceite "acho que dá".** Exija os números de um vereador. Antes de seguir, confira três perguntas:
- O SICAM tem presença por sessão em formato de dado? Se só tiver em ata, a presença de 2026 vai depender de leitura de PDF e deve aparecer como **estimativa**.
- O SICAM tem voto nominal? Se não tiver, o site mostra votos só até jun/2025 e **diz isso claramente**.
- Os vereadores têm o mesmo nome nos dois sistemas? Peça uma tabela que ligue o ID do SAPL ao ID do SICAM.

---

## Passo 2. Primeira versão do site

> **COPIE E COLE NO CLAUDE**
>
> Monte a primeira versão do site com os dados reais de todos os vereadores da legislatura atual (2025–2028) de Petrópolis. Quem vai usar é o morador comum, no celular, que não sabe a diferença entre moção e indicação. Linguagem simples, fundo branco, e em cada número um link para a fonte oficial (SAPL ou SICAM, a que for). Mostre em cada ficha de qual período e de qual sistema vem cada dado. Não dê nota nem opinião: só mostre o dado.

Dica: deixe a legislatura anterior (2021–2024) para depois, numa aba "histórico". Comece pequeno.

---

## Passo 3. Separar homenagem de trabalho

Petrópolis tem **muitos** tipos de homenagem: Medalha Koeler, Título de Cidadania Petropolitana, Cidadão Benemérito, Diploma de Honra ao Mérito, Utilidade Pública e mais de dez prêmios (Zilda Arns, Padre Quinha, Oswaldo Cruz, Chico Mendes, Educador Nota 10, Personalidade do Ano...). Se isso não for separado, vai parecer que um vereador "trabalha muito" quando na verdade só homenageou.

> **COPIE E COLE NO CLAUDE**
>
> Classifique todas as propostas em grupos que qualquer pessoa entenda: pedidos de melhoria nos bairros (indicações), perguntas e cobranças (requerimentos de informação), homenagens (moções, medalhas, títulos, diplomas, prêmios, utilidade pública, nome de rua, data comemorativa), propostas de lei e outros. Os tipos do SAPL e do SICAM têm nomes diferentes: monte uma tabela de equivalência e me mostre. Use a mesma regra para todos os vereadores e escreva a regra no site. Separe também o que é de autoria do Executivo (tipos "GP - ...") do que é dos vereadores. Deixe a pessoa abrir cada grupo e ler proposta por proposta.

---

## Passo 4. Busca por bairro e "problemas que não somem"

É o diferencial do projeto. Em Petrópolis há uma camada a mais, que são os **5 distritos** (Petrópolis/Centro, Cascatinha, Itaipava, Pedro do Rio e Posse). Também há um tema que pesa muito na cidade: **encostas, contenção, drenagem e rios**.

> **COPIE E COLE NO CLAUDE**
>
> Crie uma busca em que a pessoa digita o bairro, a rua ou o distrito de Petrópolis e vê tudo o que foi pedido para lá e por quem. Normalize nomes escritos de jeitos diferentes (ex.: "Estr. União Indústria", "Estrada União e Indústria"). Depois cruze os pedidos e mostre quando o mesmo tipo de pedido volta várias vezes para a mesma rua, com a contagem e as datas. Crie também um filtro por tema: encosta/contenção, drenagem/rio, asfalto/buraco, iluminação, transporte, saúde, poda. Avise no site que pedido repetido não prova que a Prefeitura ignorou.

Para a lista de bairros, a própria página da Câmara aponta um projeto de abairramento (`pedrohne.github.io/abairramento`). Pode servir de **referência para padronizar nomes**, mas não como fonte de números.

---

## Passo 5. Conferir os números (obrigatório)

Com dois sistemas, o risco de erro dobra. Os pontos clássicos são a sessão contada duas vezes na virada SAPL → SICAM e o vereador que aparece com dois nomes.

> **COPIE E COLE NO CLAUDE**
>
> Antes de publicar, confira os dados. (1) Compare a presença calculada com as atas oficiais de pelo menos 5 sessões, metade do SAPL e metade do SICAM. (2) Verifique se alguma sessão ou proposta aparece duplicada na junção dos dois sistemas. (3) Confira se o total de propostas por vereador bate com a busca da área pública do SICAM. Me diga onde os números batem, onde não batem e por quê. Liste tudo o que é estimativa ou que não deu para confirmar.

Depois, **abra você mesmo** a ficha de dois ou três vereadores no SICAM e compare com o site.

---

## Passo 6. Colocar no ar pelo GitHub

1. Crie a conta em github.com e um repositório **público** (ex.: `radar-petropolis`).
2. No repositório: **Settings → Pages → Source: GitHub Actions**.
3. No Claude, conecte o GitHub e libere só esse repositório (aqui no Claude Code, o `gh` CLI também serve).

> **COPIE E COLE NO CLAUDE**
>
> Meu repositório no GitHub é [USUÁRIO/radar-petropolis]. Suba o site e crie um robô (GitHub Actions) que rode todo dia de madrugada, colete os dados novos do SICAM (o SAPL é histórico e pode ser coletado só uma vez por semana) e republique o site sozinho. Se a coleta vier incompleta ou estranha (ex.: menos vereadores que o esperado ou queda brusca no total de propostas), o robô não publica e o site fica com a última versão boa. Rode uma vez agora e me mostre que funcionou.

---

## Passo 7. Domínio próprio (opcional)

Compre o domínio, cadastre em **Settings → Pages → Custom domain** e peça ao Claude as entradas de DNS. O HTTPS pode levar algumas horas.

---

## Seis cuidados (iguais aos do original, e mais importantes ainda num ano pré-eleitoral)

- **Só dado oficial.** SAPL, SICAM e atas. Nada de print, boato ou reportagem como fonte de número.
- **Mesma régua para todos.** Todos os vereadores, de todos os partidos, com a mesma regra.
- **Diga o que é estimativa.** Principalmente presença e votos de 2026, se vierem de ata.
- **Só contato público.** E-mail de gabinete (`@cmpleg.com.br`) e telefone da Câmara. Número pessoal, nunca.
- **Dado ausente não é falta.** Sessão sem registro de presença no sistema não pode virar acusação. Isso vale em especial na lacuna entre jun/2025 e o início dos dados do SICAM.
- **Porta aberta para correção.** Formulário ou e-mail para avisar de erro, e correção rápida.

## O que pode dar errado em Petrópolis

- **O SICAM mudar ou bloquear o robô.** É um sistema comercial e não uma API pública documentada como o SAPL. Colete devagar, identifique o robô, e se quebrar peça ao Claude para ajustar.
- **Lacuna entre os sistemas.** Se houver meses sem dado estruturado em nenhum dos dois, mostre a lacuna no site em vez de escondê-la.
- **Pico de visitas.** Se um vídeo viralizar, peça ao Claude para deixar a página mais leve.

---

*Base: manual de Gabriel Damasceno (@eugabrieldamasceno) para Hortolândia-SP. Os dados de Petrópolis citados aqui foram checados em 11/12/2026 e podem mudar.*
