# Run from an idle SC-Hub stack. Never pass credentials on the command line.
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$path=(Resolve-Path .env).Path
$old=[IO.File]::ReadAllText($path)
$new=$old
$generator=[Security.Cryptography.RandomNumberGenerator]::Create()
foreach ($key in 'RUNNER_TOKEN','SECRET_KEY','POSTGRES_PASSWORD') {
    $pattern="(?m)^$key=[^\r\n]+"
    if ([regex]::Matches($new,$pattern).Count -ne 1) {throw "Missing or duplicated key $key"}
    $bytes=New-Object byte[] 48
    $generator.GetBytes($bytes)
    $value=[Convert]::ToBase64String($bytes).Replace('+','-').Replace('/','_')
    $new=[regex]::Replace($new,$pattern,"$key=$value")
}
$generator.Dispose()
$stage=$path+'.pending.local'
if (Test-Path $stage) {throw 'Review the previous pending change first'}
Copy-Item -LiteralPath $path -Destination $stage
[IO.File]::WriteAllText($stage,$new)
$rotation=@'
import sys
from django.db import transaction,connection
from psycopg import sql
from hub.services import lock
from hub.models import Campaign,Schedule
value=sys.stdin.readline().strip()
assert len(value)==64
with transaction.atomic():
    lock()
    assert not Campaign.objects.exists() and not Schedule.objects.filter(enabled=True).exists()
    with connection.cursor() as cur:
        cur.execute(sql.SQL("ALTER ROLE hub PASSWORD {}").format(sql.Literal(value)))
'@
$value | docker compose exec -T api python manage.py shell -c $rotation.Replace('"','\"')
if ($LASTEXITCODE -ne 0) {throw 'Check the database before replacing the environment file'}
[IO.File]::WriteAllText($path,$new)
Remove-Item -LiteralPath $stage
docker compose up -d --no-build --pull never --wait --wait-timeout 120
if ($LASTEXITCODE -ne 0) {throw 'Check services using the new environment'}
