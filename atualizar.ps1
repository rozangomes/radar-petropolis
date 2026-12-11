# Atualização diária do Radar Petrópolis, feita neste computador.
# Coleta os dados oficiais, confere e, se estiver tudo certo, envia ao GitHub (o que republica o site).
# Se a coleta falhar ou vier estranha, nada é enviado e o site continua com a última versão boa.
# Registro de cada execução: coleta\atualizacao.log

$ErrorActionPreference = "Stop"
$raiz = $PSScriptRoot
$python = "C:\Users\rozan\AppData\Local\Programs\Python\Python312\python.exe"
$log = Join-Path $raiz "coleta\atualizacao.log"
Set-Location $raiz

function Registrar($texto) {
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $texto" | Out-File -FilePath $log -Append -Encoding utf8
}

try {
    Registrar "Início"
    git pull --rebase -q 2>&1 | Out-Null

    # O SAPL (2021-2024) é histórico: coleta completa só aos domingos.
    $argsColeta = @("-I", "coleta\coletar.py")
    if ((Get-Date).DayOfWeek -ne "Sunday") { $argsColeta += "--sem-sapl" }

    $saida = & $python @argsColeta 2>&1
    $saida | Out-File -FilePath $log -Append -Encoding utf8
    if ($LASTEXITCODE -ne 0) { throw "coleta falhou ou foi abortada pela trava de segurança (código $LASTEXITCODE)" }

    git add site/dados
    git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Registrar "Nada mudou."; exit 0 }

    git commit -q -m "Dados atualizados em $(Get-Date -Format 'dd/MM/yyyy HH:mm')"
    if ($LASTEXITCODE -ne 0) { throw "commit falhou" }
    git push -q 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
    if ($LASTEXITCODE -ne 0) { throw "envio ao GitHub falhou" }
    Registrar "OK: dados enviados; o site será republicado em cerca de 1 minuto."
}
catch {
    Registrar "ERRO: $_"
    git reset -q site/dados 2>&1 | Out-Null
    git checkout -q -- site/dados 2>&1 | Out-Null   # volta para a última versão boa
    exit 1
}
