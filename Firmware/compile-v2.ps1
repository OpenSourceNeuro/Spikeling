# SPDX-License-Identifier: GPL-3.0-or-later
<#
.SYNOPSIS
    Compile-check the modernised V2 firmware targets without uploading.
.DESCRIPTION
    Requires Arduino CLI and esp32:esp32 core 3.3.12. Uses the repository's
    bundled MCP_ADC and Arduino-SerialCommand libraries and a fresh temporary
    build directory for each target. Saves compiler logs and ELF/bin outputs.
    This is not hardware acceptance. Do not upload the generated images.
#>
[CmdletBinding()]
param(
    [string] $ArduinoCli,
    [string] $ConfigFile,
    [ValidateSet('Both', 'Spikeling_V2.5', 'Spikeling_V2')]
    [string] $Target = 'Both',
    [string] $OutputRoot,
    [switch] $VerboseCompiler
)

$ErrorActionPreference = 'Stop'

if (-not $ArduinoCli) {
    $cmd = Get-Command arduino-cli.exe -CommandType Application -ErrorAction SilentlyContinue
    if (-not $cmd) {
        $cmd = Get-Command arduino-cli -CommandType Application -ErrorAction SilentlyContinue
    }
    if ($cmd) {
        $ArduinoCli = $cmd.Source
    } else {
        $candidates = @(
            (Join-Path $env:ProgramFiles 'Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe'),
            (Join-Path $env:LOCALAPPDATA 'Programs\Arduino IDE\resources\app\lib\backend\resources\arduino-cli.exe')
        )
        $ArduinoCli = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    }
}
if (-not $ArduinoCli) {
    throw 'Arduino CLI not found. Install it or pass -ArduinoCli with the executable path.'
}
$cli = (Get-Command $ArduinoCli -CommandType Application -ErrorAction Stop).Source
$globalArgs = @()
if ($ConfigFile) {
    $globalArgs += @('--config-file', (Resolve-Path -LiteralPath $ConfigFile).Path)
}
Write-Host "Arduino CLI: $cli"
& $cli @globalArgs version
if ($LASTEXITCODE -ne 0) { throw 'Arduino CLI version check failed.' }
$coreList = & $cli @globalArgs core list
if ($LASTEXITCODE -ne 0) { throw 'Arduino CLI core list failed.' }
$coreList | Write-Host
if (($coreList -join "`n") -notmatch '(?m)^\s*esp32:esp32\s+3\.3\.12(?:\s|$)') {
    throw 'Arduino-ESP32 3.3.12 is required. Install that version via Boards Manager before retrying.'
}

$root = $PSScriptRoot
$adcLibrary = Join-Path $root 'Librairies\MCP_ADC'
$serialLibrary = Join-Path $root 'Librairies\Arduino-SerialCommand'
foreach ($lib in @($adcLibrary, $serialLibrary)) {
    if (-not (Test-Path -LiteralPath (Join-Path $lib 'library.properties') -PathType Leaf)) {
        throw "Missing bundled library: $lib"
    }
}

if (-not $OutputRoot) {
    $OutputRoot = Join-Path $env:TEMP ('spikeling-v2-m1g-' + [guid]::NewGuid().ToString('N'))
}
New-Item -ItemType Directory -Path $OutputRoot -Force | Out-Null
$OutputRoot = (Resolve-Path -LiteralPath $OutputRoot).Path

$fqbn = 'esp32:esp32:esp32'
$targets = if ($Target -eq 'Both') { @('Spikeling_V2.5', 'Spikeling_V2') } else { @($Target) }
$results = @()
foreach ($name in $targets) {
    $sketch = Join-Path $root $name
    if (-not (Test-Path -LiteralPath (Join-Path $sketch "$name.ino") -PathType Leaf)) {
        throw "Missing sketch: $name"
    }
    # Keep logs outside --build-path because --clean may clear that directory.
    $build = Join-Path $OutputRoot ($name + '-build')
    $log = Join-Path $OutputRoot ($name + '.log')
    $compileArgs = @(
        'compile', '--fqbn', $fqbn,
        '--warnings', 'all',
        '--clean', '--build-path', $build,
        '--library', $adcLibrary,
        '--library', $serialLibrary,
        $sketch
    )
    if ($VerboseCompiler) { $compileArgs = @($compileArgs[0], '--verbose') + $compileArgs[1..($compileArgs.Count - 1)] }

    Write-Host "`n=== Compile-only check: $name ==="
    # Windows PowerShell may represent native stderr lines as ErrorRecords.
    # Retain them in the log; use the native exit status for acceptance.
    $savedPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & $cli @globalArgs @compileArgs 2>&1 | Tee-Object -FilePath $log
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $savedPreference
    }
    $results += [pscustomobject]@{
        Target = $name
        ExitCode = $code
        Result = if ($code -eq 0) { 'COMPILED' } else { 'FAILED' }
        Log = $log
        BuildDirectory = $build
    }
}
$results | Format-Table Target, ExitCode, Result, Log -AutoSize
$results | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $OutputRoot 'results.json') -Encoding UTF8
Write-Host "Compiler logs and build outputs: $OutputRoot"
if ($results | Where-Object { $_.ExitCode -ne 0 }) {
    throw 'One or more firmware compilations failed. Inspect the corresponding logs.'
}
Write-Host 'Requested compile checks completed. Review warnings, library selection and memory usage. No upload was performed.'
