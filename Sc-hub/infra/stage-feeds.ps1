$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$stage=(New-Item -ItemType Directory -Path ("runner/feed-"+[guid]::NewGuid().ToString("N")+".local")).FullName
docker tag sc-hub-runner:catalogue-v2 sc-hub-runner:feed-transport
if ($LASTEXITCODE) {throw "tag"}
docker save -o "$stage/feed.tar" sc-hub-runner:feed-transport
if ($LASTEXITCODE) {throw "save"}
$sum=(Get-FileHash -Algorithm SHA256 -LiteralPath "$stage/feed.tar").Hash.ToLower()
[IO.File]::WriteAllText("$stage/feed.tar.sha256","$sum  feed.tar`n",[Text.Encoding]::ASCII)
$remote=ssh -o BatchMode=yes sc-hub 'mktemp -d ~/sc-hub-pilot/feeds.XXXXXXXX'
if($LASTEXITCODE -or $remote -notmatch '^/home/[^/]+/sc-hub-pilot/feeds\.[a-zA-Z0-9]+$'){throw 'staging'}
Write-Output $remote
scp -q "$stage/feed.tar" "$stage/feed.tar.sha256" infra/ubuntu/install-feed-transport.sh infra/ubuntu/launch-feed.sh "sc-hub:$remote/"
if($LASTEXITCODE){throw 'scp'}
ssh sc-hub "cd $remote && sha256sum -c feed.tar.sha256 && bash -n install-feed-transport.sh && sh -n launch-feed.sh"
if($LASTEXITCODE){throw 'Verification failed'}
& (Join-Path $PSScriptRoot 'clear-stage.ps1') -Path $stage
