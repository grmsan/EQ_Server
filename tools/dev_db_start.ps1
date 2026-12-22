$ErrorActionPreference = 'Stop'

$base = 'D:\EQ\dev\db'
$data = Join-Path $base 'data'
$clientConfig = Join-Path $base '.dev-client.cnf'
$serverExe = 'C:\Program Files\MariaDB 10.11\bin\mariadbd.exe'
$clientExe = 'C:\Program Files\MariaDB 10.11\bin\mariadb.exe'
$port = 13308

if (-not (Test-Path -LiteralPath $data -PathType Container)) {
    throw "Dev database datadir is missing: $data"
}
if (-not (Test-Path -LiteralPath $clientConfig -PathType Leaf)) {
    throw "Dev database credentials are missing: $clientConfig"
}

$probeArgs = @(
    "--defaults-file=$clientConfig",
    '--host=127.0.0.1',
    "--port=$port",
    '--protocol=TCP',
    '--batch',
    '--raw',
    '--skip-column-names',
    '--execute=SELECT @@datadir'
)
$existing = $null
try {
    $existing = & $clientExe @probeArgs 2>$null
} catch {
    $existing = $null
}
if ($LASTEXITCODE -eq 0) {
    if ($existing.TrimEnd('\') -ne $data.TrimEnd('\')) {
        throw "Port $port is already serving a different datadir"
    }
    Write-Output "Dev database already running on 127.0.0.1:$port"
    return
}

$serverArgs = @(
    '--no-defaults',
    "--datadir=$data",
    '--bind-address=127.0.0.1',
    "--port=$port",
    '--event-scheduler=DISABLED',
    '--skip-log-bin',
    '--local-infile=0',
    '--innodb-flush-log-at-trx-commit=2',
    '--max-allowed-packet=512M',
    "--pid-file=$(Join-Path $base 'mariadbd.pid')",
    "--log-error=$(Join-Path $base 'mariadbd-error.log')"
)
# MariaDB writes its own error log. Avoid keeping a calling shell's pipes open.
$server = Start-Process -FilePath $serverExe -ArgumentList $serverArgs -WorkingDirectory $base -WindowStyle Hidden -PassThru

$deadline = (Get-Date).AddSeconds(90)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 1
    if ($server.HasExited) {
        throw "Dev database exited before startup. See $base\mariadbd-error.log"
    }
    $actual = $null
    try {
        $actual = & $clientExe @probeArgs 2>$null
    } catch {
        $actual = $null
    }
    if ($LASTEXITCODE -eq 0) {
        if ($actual.TrimEnd('\') -ne $data.TrimEnd('\')) {
            throw "Port $port is serving a different datadir"
        }
        Write-Output "Started dev database on 127.0.0.1:$port"
        return
    }
}
throw "Dev database did not become ready; inspect $base\mariadbd-error.log"
