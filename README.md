# Radar Petrópolis

Site que mostra, só com dados oficiais da Câmara Municipal de Petrópolis-RJ, o que cada vereador(a) apresentou, com link para a fonte em cada proposta.

## Como atualizar os dados e ver o site

1. Coletar os dados (leva uns 5 minutos, porque a coleta é lenta de propósito):

   ```powershell
   python -I coleta/coletar.py
   ```

2. Abrir o site no computador:

   ```powershell
   python -m http.server 8765 --directory site
   ```

   Depois acesse http://localhost:8765

## Arquivos

- `coleta/coletar.py`: coletor (SICAM para propostas de 2025–2026; SAPL para presença e votos de 2021–2024). Se a coleta vier incompleta, ele aborta sem sobrescrever os dados.
- `site/`: o site (HTML, CSS e JS puros, sem dependências). Os dados ficam em `site/dados/`.
- `PASSO-1-RESULTADO.md`: mapa das fontes de dados.
- `PEDIDO-ESIC-CAMARA-PETROPOLIS.md`: pedido de acesso à informação (ainda não enviado; fica só no seu computador, fora do repositório).

## Antes de divulgar (pendências)

- [ ] Preencher `CONTATO_CORRECAO` em `site/app.js` (canal para o público avisar de erros).
- [x] **Passo 5 (conferência)**: feito em 11/12/2026. Veja `PASSO-5-CONFERENCIA.md`. Falta você mesmo comparar 2 ou 3 fichas com o perfil oficial.
- [x] Pedido e-SIC inclui Requerimentos de Informação e Moções (a enviar).
- [x] Passo 3: propostas separadas em 8 grupos por uma regra única (`coleta/classificar.py`), explicada no site em "Como separamos". Para reaplicar sem coletar de novo: `python -I coleta/reclassificar.py`.
- [x] Passo 4: busca por rua e bairro (`#/bairros`), página de cada bairro e ruas com pedidos repetidos (`#/repetidos`). Regra em `coleta/locais.py`; arquivos montados por `coleta/montar_locais.py` (roda sozinho no fim de `coletar.py` e de `reclassificar.py`). `site/dados/locais.json` tem ~4,5 MB e só carrega nessas páginas.
- [x] Passo 6 (preparado): robô em `.github/workflows/atualizar.yml`. Falta você criar o repositório e subir (veja abaixo).

## O robô (GitHub Actions)

- **Site no ar:** https://rozangomes.github.io/radar-petropolis/ (repositório: https://github.com/rozangomes/radar-petropolis).
- **Importante (11/12/2026):** o SICAM recusa a coleta feita dos computadores do GitHub (erro 403 do Cloudflare). Por isso a coleta agendada no GitHub está desligada. A coleta roda no seu computador (`python -I coleta/coletar.py --sem-sapl`) e os dados são enviados com `git add site/dados`, `git commit` e `git push`. Cada envio republica o site sozinho.
- **Atualização automática neste computador:** a tarefa "Radar Petropolis - atualizar dados" do Agendador de Tarefas do Windows roda `atualizar.ps1` todo dia às 7h. Se o computador estiver desligado nesse horário, ela roda assim que ele for ligado. O script coleta os dados (aos domingos também o SAPL), confere e, se estiver tudo certo, envia ao GitHub, o que republica o site. Se algo falhar, nada é enviado. Cada execução fica registrada em `coleta/atualizacao.log`.
  - Rodar agora: `Start-ScheduledTask -TaskName "Radar Petropolis - atualizar dados"`
  - Desligar: `Disable-ScheduledTask -TaskName "Radar Petropolis - atualizar dados"`
- **No GitHub:** dá para rodar a coleta à mão em *Actions → Atualizar e publicar → Run workflow*, o que é útil para testar se o bloqueio acabou.
- **O que faz:** coleta o SICAM, confere, grava os dados no repositório (fica o histórico de cada mudança) e republica o site no GitHub Pages.
- **SAPL (2021–2024):** é histórico, então só é coletado de novo aos domingos ou quando você marca a opção ao rodar à mão. Nos outros dias o robô reaproveita a última coleta.
- **Trava de segurança:** o robô para sem gravar nem publicar nada se vierem 3 vereadores a menos que na última versão, se o total de propostas cair mais de 5%, ou se o total oficial de alguém cair mais de 10% ou não for lido. O site continua com a última versão boa, e o GitHub manda um e-mail avisando da falha.
- **Mudou o site à mão** (texto, cor)? Ao subir a mudança, o robô só republica, sem coletar.

## Como colocar no ar (Passo 6)

1. Crie uma conta em github.com (se ainda não tiver) e um repositório **público** chamado `radar-petropolis`, **vazio** (sem README).
2. Nesta pasta, rode (troque `SEU-USUARIO`):

   ```powershell
   git remote add origin https://github.com/SEU-USUARIO/radar-petropolis.git
   ```

   ```powershell
   git push -u origin main
   ```

   Na primeira vez, o Windows abre uma janela para você entrar na sua conta do GitHub.
3. No repositório: **Settings → Pages → Source: GitHub Actions**.
4. Em **Actions → Atualizar e publicar → Run workflow**, rode a primeira vez. Em uns 10 minutos o site estará em `https://SEU-USUARIO.github.io/radar-petropolis/`.

Ficam fora do repositório (veja `.gitignore`): o PDF do manual original (é de outro autor) e o rascunho do pedido e-SIC.

**Risco conhecido:** o SICAM é um sistema comercial. Se ele bloquear os computadores do GitHub, a coleta vai falhar todo dia (o site não quebra, só para de atualizar). Nesse caso, dá para coletar no seu computador e subir os dados à mão.
