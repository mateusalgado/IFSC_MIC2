<# Detectar/gravar os binarios preparados. Requer STM32CubeProgrammer ou CubeIDE.
   Sem -Gravar, apenas conecta e retoma a CPU. Nao altera option bytes.
   O manifesto e uma verificacao de integridade do pacote, nao uma assinatura.
#>
[CmdletBinding()]
param(
    [ValidateSet('campanha','diagnostico','audio')][string]$Variante = 'campanha',
    [switch]$Gravar,
    [switch]$ConferirArquivos,
    [string]$Programador,
    [string]$Serial,
    [ValidateRange(100,4000)][int]$Frequencia = 100
)
$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$manifestPath = Join-Path $projectRoot 'build/firmware-manifest.json'
if (!(Test-Path -LiteralPath $manifestPath)) {
    throw 'Manifesto ausente. Use o pacote gerado por scripts/pack_bench.py.'
}
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
foreach ($entry in $manifest.files) {
    $path = [IO.Path]::GetFullPath((Join-Path $projectRoot $entry.path))
    if (!$path.StartsWith($projectRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Caminho fora do projeto no manifesto.'
    }
    if (!(Test-Path -LiteralPath $path) -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $entry.sha256) {
        throw "Arquivo ausente ou hash divergente: $($entry.path)"
    }
}
Write-Output 'Integridade dos nove arquivos de firmware conferida.'
if ($ConferirArquivos) { return }
if (!$Programador) {
    $command = Get-Command STM32_Programmer_CLI.exe -ErrorAction SilentlyContinue
    if ($command) { $Programador = $command.Source }
    else {
        $roots = @('C:\ST','C:\Program Files\STMicroelectronics','C:\Program Files (x86)\STMicroelectronics')
        $candidates = foreach ($root in $roots) {
            if (Test-Path -LiteralPath $root) {
                Get-ChildItem -LiteralPath $root -Filter STM32_Programmer_CLI.exe -File -Recurse -ErrorAction SilentlyContinue
            }
        }
        $candidate = $candidates | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($candidate) { $Programador = $candidate.FullName }
    }
}
if (!$Programador -or !(Test-Path -LiteralPath $Programador)) {
    throw 'STM32CubeProgrammer nao encontrado. Instale o CubeIDE/Programmer ou informe -Programador <caminho.exe>.'
}
$logDir = Join-Path $projectRoot ('build/sessoes/' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [guid]::NewGuid().ToString('N').Substring(0,6))
New-Item -ItemType Directory -Path $logDir | Out-Null
function Invoke-Programmer {
    param([string[]]$Arguments, [string]$Name)
    $lines = @(& $Programador @Arguments 2>&1)
    $nativeExit = $LASTEXITCODE
    $content = ($lines | ForEach-Object { $_.ToString() }) -join [Environment]::NewLine
    $content | Set-Content -LiteralPath (Join-Path $logDir ($Name + '.log')) -Encoding UTF8
    Write-Host $content
    if ($nativeExit -ne 0 -or $content -match '(?m)^Error:') {
        throw "Falha em $Name. Logs: $logDir"
    }
    return $content
}
if (!$Serial) {
    $list = Invoke-Programmer -Arguments @('-l','stlink') -Name 'programadores'
    $serials = @([regex]::Matches($list,'ST-LINK SN\s*:\s*(\S+)') | ForEach-Object { $_.Groups[1].Value })
    if ($serials.Count -ne 1) { throw 'Conecte um ST-LINK, ou informe -Serial para escolher um entre varios.' }
    $Serial = $serials[0]
}
$connect = @('-c','port=SWD',"sn=$Serial",'mode=HOTPLUG',"freq=$Frequencia")
$detected = Invoke-Programmer -Arguments ($connect + @('-score')) -Name 'alvo'
if ($detected -notmatch 'Device ID\s*:\s*0x431\b' -or $detected -notmatch 'NVM size\s*:\s*512\s*KBytes') {
    throw 'Alvo diferente do STM32F411 de 512 KB validado para este pacote. Nenhuma gravacao realizada.'
}
if (!$Gravar) {
    if ($detected -match 'Core is halted') {
        $null = Invoke-Programmer -Arguments ($connect + @('-run','-score')) -Name 'retomar'
    }
    Write-Output 'Conexao conferida. Use -Gravar -Variante campanha, diagnostico ou audio para gravar.'
    return
}
$relative = switch ($Variante) {
    'campanha' { 'build/campanha/labirinto-campanha.hex' }
    'diagnostico' { 'build/diagnostico/diagnostico-spi1.hex' }
    'audio' { 'build/campanha-audio/labirinto-campanha.hex' }
}
$firmware = Join-Path $projectRoot $relative
$backup = Join-Path $logDir 'firmware-anterior.bin'
$null = Invoke-Programmer -Arguments ($connect + @('-u','0x08000000','0x80000',$backup)) -Name 'backup'
if ((Get-Item -LiteralPath $backup).Length -ne 524288) { throw 'Backup incompleto; gravacao cancelada.' }
Get-FileHash -LiteralPath $backup,$firmware -Algorithm SHA256 | Format-List | Out-File (Join-Path $logDir 'hashes.txt')
$flashConnect = @('-c','port=SWD',"sn=$Serial",'mode=NORMAL',"freq=$Frequencia")
$result = Invoke-Programmer -Arguments ($flashConnect + @('-d',$firmware,'-v','-rst')) -Name 'gravacao'
if ($result -notmatch 'Download verified successfully') { throw 'Nao foi encontrada a confirmacao de verificacao; conferir log.' }
Write-Output "Firmware $Variante gravado, verificado e reiniciado. Logs e backup: $logDir"
