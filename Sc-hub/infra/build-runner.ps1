$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
# Production builds only use the catalogue agent. Atlas is isolated in tests.
& (Join-Path $PSScriptRoot 'build-v2.ps1')
if ($LASTEXITCODE -ne 0) {throw 'Build failed'}
$stage = New-Item -ItemType Directory -Path ("runner/build-"+[guid]::NewGuid().ToString('N')+".local")
docker save -o "$stage/sc-runner.tar" sc-hub-runner:catalogue-v2
if ($LASTEXITCODE -ne 0) {throw 'Export failed'}
ssh sc-hub 'mkdir -p ~/sc-hub-pilot/docker-v2'
if ($LASTEXITCODE -ne 0) {throw 'Staging failed'}
scp "$stage/sc-runner.tar" infra/ubuntu/launch.sh infra/ubuntu/links.sh infra/ubuntu/install-container.sh sc-hub:sc-hub-pilot/docker-v2/
if ($LASTEXITCODE -ne 0) {throw 'Transfer failed'}
$expected=(Get-FileHash -Algorithm SHA256 -LiteralPath "$stage/sc-runner.tar").Hash.ToLower()
$actual=ssh -o BatchMode=yes sc-hub 'sha256sum ~/sc-hub-pilot/docker-v2/sc-runner.tar'
if ($LASTEXITCODE -or !$actual -or ($actual -split '\s+')[0] -ne $expected) {throw 'Verification failed'}
& (Join-Path $PSScriptRoot 'clear-stage.ps1') -Path $stage.FullName
Write-Output 'Image staged. Load and install from the administrative SSH session.'
