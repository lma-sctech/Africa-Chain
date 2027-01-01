# Run from Sc-hub. Only a generated marker and aggregate counts leave the checks.
$ErrorActionPreference = 'Stop'
$since = [DateTime]::UtcNow.AddSeconds(-2).ToString('yyyy-MM-ddTHH:mm:ssZ')
$marker = 'sample-' + [guid]::NewGuid().ToString('N')
docker compose run --rm --no-deps tools python tests/privacy_sample.py $marker
if ($LASTEXITCODE -ne 0) { throw 'Simulation failed' }
Start-Sleep -Seconds 2
$matchesFound = docker compose logs --no-color --since $since api web bridge clock tunnel db |
    Select-String -SimpleMatch $marker | Measure-Object
if ($LASTEXITCODE -ne 0) { throw 'Log query failed' }
if ($matchesFound.Count -ne 0) { throw 'Marker found in service logs' }
@"
from django.apps import apps
from django.db import connection
tables = [m._meta.db_table for m in apps.get_app_config('hub').get_models()]
assert tables
with connection.cursor() as cursor:
    for table in tables:
        name = connection.ops.quote_name(table)
        cursor.execute(f'SELECT 1 FROM {name} AS r WHERE strpos(row_to_json(r)::text, %s)>0 LIMIT 1', ['$marker'])
        assert cursor.fetchone() is None, table
print('No sample marker in', len(tables), 'hub tables')
"@ | docker compose exec -T api python manage.py shell
if ($LASTEXITCODE -ne 0) { throw 'Database check failed' }
Write-Output 'No sample marker in responses or recent Compose logs'
