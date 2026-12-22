$ErrorActionPreference = 'Stop'

$base = 'D:\EQ\dev\db'
$data = Join-Path $base 'data'
$rootConfig = Join-Path $base '.root-client.cnf'
$clientExe = 'C:\Program Files\MariaDB 10.11\bin\mariadb.exe'
$adminExe = 'C:\Program Files\MariaDB 10.11\bin\mariadb-admin.exe'
$port = 13308

if (-not (Test-Path -LiteralPath $rootConfig -PathType Leaf)) {
    throw "Dev database admin credentials are missing: $rootConfig"
}

$probeArgs = @(
    "--defaults-file=$rootConfig",
    '--host=127.0.0.1',
    "--port=$port",
    '--protocol=TCP',
    '--batch',
    '--raw',
    '--skip-column-names',
    '--execute=SELECT @@datadir'
)
$actual = & $clientExe @probeArgs
if ($LASTEXITCODE -ne 0) {
    throw "Could not verify the MariaDB server at 127.0.0.1:$port; refusing shutdown"
}
if (-not [string]::Equals($actual.Trim().TrimEnd([char]92), $data.TrimEnd([char]92), [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Port $port is serving a different datadir; refusing shutdown"
}

$adminArgs = @(
    "--defaults-file=$rootConfig",
    '--host=127.0.0.1',
    "--port=$port",
    '--protocol=TCP',
    'shutdown'
)
& $adminExe @adminArgs
if ($LASTEXITCODE -ne 0) {
    throw "MariaDB shutdown failed with exit code $LASTEXITCODE"
}
Write-Output "Stopped dev database on 127.0.0.1:$port"
