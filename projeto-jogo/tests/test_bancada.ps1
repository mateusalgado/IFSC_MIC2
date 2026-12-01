# Tests the flashing helper with an explicitly fake programmer. No USB access.
$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$fixture = Join-Path $projectRoot ('build/test-bancada/' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path (Join-Path $fixture 'scripts') -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $projectRoot 'scripts/bancada.ps1') -Destination (Join-Path $fixture 'scripts')
$items = @()
foreach ($variant in @('campanha','campanha-audio','diagnostico')) {
    $stem = if ($variant -eq 'diagnostico') { 'diagnostico-spi1' } else { 'labirinto-campanha' }
    New-Item -ItemType Directory -Path (Join-Path $fixture "build/$variant") -Force | Out-Null
    foreach ($extension in @('hex','elf','bin')) {
        $relative = "build/$variant/$stem.$extension"
        $path = Join-Path $fixture $relative
        'FAKE FIRMWARE FOR TEST ONLY' | Set-Content -LiteralPath $path -Encoding ASCII
        $items += @{ path=$relative; sha256=(Get-FileHash -LiteralPath $path).Hash }
    }
}
@{ files=$items } | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $fixture 'build/firmware-manifest.json') -Encoding UTF8
$fake = Join-Path $fixture 'fake-programmer.ps1'
@'
$mode = Get-Content (Join-Path $PSScriptRoot 'mode.txt') -Raw
($args -join '|') | Add-Content (Join-Path $PSScriptRoot 'calls.txt')
if ($args -contains '-l') {
    'ST-LINK SN : FAKE_TEST_SERIAL'; exit 0
}
if ($args -contains '-u') {
    $index = [array]::IndexOf($args,'-u')
    $length = if ($mode.Trim() -eq 'short-backup') { 1 } else { 524288 }
    [IO.File]::WriteAllBytes($args[$index+3], (New-Object byte[] $length))
    'Data read successfully'; exit 0
}
if ($args -contains '-d') {
    if ($mode.Trim() -eq 'unverified') { 'Programming attempted'; exit 0 }
    'Download verified successfully'; 'Software reset is performed'; exit 0
}
if ($mode.Trim() -eq 'wrong-target') { 'Device ID : 0x410' }
else { 'Device ID : 0x431' }
'NVM size : 512 KBytes'
'Core is running'
exit 0
'@ | Set-Content -LiteralPath $fake -Encoding UTF8
$helper = Join-Path $fixture 'scripts/bancada.ps1'
function Set-Scenario([string]$Mode) {
    $Mode | Set-Content (Join-Path $fixture 'mode.txt')
    '' | Set-Content (Join-Path $fixture 'calls.txt')
}
function Assert-Rejected([string]$Expected) {
    $message = ''
    try { & $helper -Programador $fake -Gravar -Variante audio | Out-Null }
    catch { $message = $_.Exception.Message }
    if ($message -notmatch $Expected) { throw "Expected rejection $Expected; got: $message" }
}
Set-Scenario 'wrong-target'
Assert-Rejected 'Alvo diferente'
if ((Get-Content (Join-Path $fixture 'calls.txt') -Raw) -match '\|-d\||\|-u\|') {
    throw 'Wrong target reached backup/flash commands.'
}
Set-Scenario 'short-backup'
Assert-Rejected 'Backup incompleto'
if ((Get-Content (Join-Path $fixture 'calls.txt') -Raw) -match '\|-d\|') {
    throw 'Incomplete backup reached flash command.'
}
Set-Scenario 'unverified'
Assert-Rejected 'confirmacao de verificacao'
Set-Scenario 'success'
& $helper -Programador $fake -Gravar -Variante audio | Out-Null
$calls = Get-Content (Join-Path $fixture 'calls.txt') -Raw
if ($calls.IndexOf('|-u|') -lt 0 -or $calls.IndexOf('|-d|') -le $calls.IndexOf('|-u|')) {
    throw 'Backup must precede flash.'
}
if ($calls -notmatch '\|-v\|-rst') { throw 'Verification/reset flags missing.' }
Set-Scenario 'success'
'DAMAGED' | Set-Content (Join-Path $fixture 'build/campanha-audio/labirinto-campanha.hex')
Assert-Rejected 'hash divergente'
if ((Get-Content (Join-Path $fixture 'calls.txt') -Raw).Trim()) {
    throw 'Damaged firmware must be rejected before programmer access.'
}
Write-Output 'PASS: wrong target, incomplete backup, missing verification, backup-before-flash and corrupted firmware. Programmer was mocked; no USB access.'
