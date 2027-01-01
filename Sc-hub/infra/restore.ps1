# PostgreSQL tools execute inside containers. Keep the dump in memory only.
$ErrorActionPreference='Stop'
$name='sc-hub-restore-'+[guid]::NewGuid().ToString('N').Substring(0,10)
$query='SELECT (SELECT COUNT(*) FROM hub_source),(SELECT COUNT(*) FROM hub_publication),(SELECT COUNT(*) FROM hub_schedule),(SELECT COUNT(*) FROM hub_site)'
$before=docker compose exec -T db psql -U hub -Atc $query
if ($LASTEXITCODE -ne 0) {throw 'Source unavailable'}
$dump=docker compose exec -T db sh -ec 'set -o pipefail; pg_dump -U hub -Fc --no-owner -t hub_source -t hub_publication -t hub_schedule -t hub_site | base64'
if ($LASTEXITCODE -ne 0 -or !$dump) {throw 'Dump failed'}
docker run -d --rm --network none --name $name --tmpfs /var/lib/postgresql/data:rw,size=128m -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_USER=hub postgres:17-alpine
if ($LASTEXITCODE -ne 0) {throw 'Test database unavailable'}
try {
    for ($i=0; $i -lt 40; $i++) {
        docker exec $name pg_isready -h 127.0.0.1 -U hub | Out-Null
        if ($LASTEXITCODE -eq 0) {break}
        Start-Sleep -Seconds 1
    }
    $dump | docker exec -i $name sh -ec 'set -o pipefail; base64 -d | pg_restore --exit-on-error --no-owner -U hub -d hub'
    if ($LASTEXITCODE -ne 0) {throw 'Restore failed'}
    $after=docker exec $name psql -U hub -Atc $query
    $clean=docker exec $name psql -U hub -Atc "SELECT to_regclass('hub_job') IS NULL AND to_regclass('hub_campaign') IS NULL"
    if ($clean -ne 't' -or $before -ne $after) {throw 'Unexpected tables or counts'}
    Write-Output "Restore OK $after"
} finally {
    docker stop $name | Out-Null
}
