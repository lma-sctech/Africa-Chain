# Run on trusted LAN only. Never mount the operator SSH directory into Docker.
param([switch]$LanOnly, [switch]$Preview)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$sshConfig = Join-Path $HOME '.ssh\config'
$stage = New-Item -ItemType Directory -Path ("enroll-"+[guid]::NewGuid().ToString('N')+".local")
if (Test-Path $sshConfig) {
    Copy-Item $sshConfig "$stage\config"
    Copy-Item $sshConfig "$stage\previous"
}
$options = @()
$data = '{}'
if ($LanOnly) {
    $options += '--lan-only'
} else {
    $ip = ssh -n -o StrictHostKeyChecking=yes -o BatchMode=yes -o ConnectTimeout=10 x@192.168.11.101 tailscale ip -4
    if ($LASTEXITCODE -ne 0) {throw 'LAN identity verification failed'}
    $state = tailscale status --json | ConvertFrom-Json
    $peer = $state.Peer.PSObject.Properties.Value | Where-Object { $_.TailscaleIPs -contains $ip }
    if (!$peer -or !$state.Self.Online) {throw 'VPN offline'}
    $data = @{BackendState=$state.BackendState;Self=@{ID=$state.Self.ID};Peer=@{server=$peer};verified_ip=$ip} | ConvertTo-Json -Depth 8 -Compress
}
$data | docker run --rm -i --network none -v "${stage}:/config" -v "${stage}:/app" -v "${PWD}/infra:/app/infra:ro" python:3.12-slim python -B /app/infra/enroll.py @options
if ($LASTEXITCODE -ne 0) {throw 'Enrollment failed'}
if (!$Preview) {
    Copy-Item "$stage\config" $sshConfig -Force
    if (!$LanOnly) {Copy-Item "$stage\.vpn.local" .vpn.local -Force}
}
Write-Output "Staging and backup in $stage"
