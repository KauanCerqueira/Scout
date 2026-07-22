param(
    [string]$RedisUrl = "redis://localhost:6379/0",
    [string]$WslDistribution = "ScoutUbuntu"
)

$scoutRoot = Split-Path -Parent $PSScriptRoot

wsl.exe -d $WslDistribution -u root -- systemctl start redis-server
if ($LASTEXITCODE -ne 0) {
    throw "Não foi possível iniciar o Redis na distro WSL $WslDistribution."
}

$previousRedisUrl = $env:SCOUT_REDIS_URL
$env:SCOUT_REDIS_URL = $RedisUrl
python -c "from backend.app.workers.queue import redis_connection; assert redis_connection().ping()"
$redisCheckExitCode = $LASTEXITCODE
if ($null -eq $previousRedisUrl) {
    Remove-Item -LiteralPath Env:SCOUT_REDIS_URL
} else {
    $env:SCOUT_REDIS_URL = $previousRedisUrl
}
if ($redisCheckExitCode -ne 0) {
    throw "O Redis não respondeu em $RedisUrl."
}

$worker = Start-Process -FilePath "python" -ArgumentList "-m", "rq.cli", "worker", "scout-discovery", "--url", $RedisUrl -WorkingDirectory $scoutRoot -WindowStyle Hidden -PassThru
$cron = Start-Process -FilePath "python" -ArgumentList "-m", "rq.cli", "cron", "backend.app.workers.cron_config", "--url", $RedisUrl -WorkingDirectory $scoutRoot -WindowStyle Hidden -PassThru

Write-Output "Scout worker PID: $($worker.Id)"
Write-Output "Scout cron PID: $($cron.Id)"
