param([switch]$Once, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
New-Item -ItemType Directory -Force runtime.local | Out-Null
function Write-VpnStatus {
    $config = Get-Content .vpn.local -Raw | ConvertFrom-Json
    $status = & "$env:ProgramFiles\Tailscale\tailscale.exe" status --json | ConvertFrom-Json
    $peer = $status.Peer.PSObject.Properties.Value | Where-Object ID -eq $config.server |
        Select-Object ID,Online,TailscaleIPs,Active,Relay,CurAddr
    $data = @{
        timestamp = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
        BackendState = $status.BackendState
        Self = $status.Self | Select-Object ID,Online
        Peer = @{server = $peer}
    }
    $dir = (Resolve-Path runtime.local).Path
    [IO.File]::WriteAllText("$dir\vpn.tmp", ($data | ConvertTo-Json -Depth 6 -Compress))
    if (Test-Path "$dir\vpn.json") {
        [IO.File]::Replace("$dir\vpn.tmp","$dir\vpn.json","$dir\vpn.previous")
    } else {
        [IO.File]::Move("$dir\vpn.tmp","$dir\vpn.json")
    }
}
if ($Once) { Write-VpnStatus; exit }
$started = $false
$compose = $null
$opened = $NoBrowser
while ($true) {
    try { Write-VpnStatus } catch { Write-Warning 'VPN status unavailable' }
    if (!$started) {
        if (!$compose) {
            $compose = Start-Process docker.exe -ArgumentList 'compose up -d --no-build --pull never' -WindowStyle Hidden -PassThru
        } elseif ($compose.HasExited) {
            $started = $compose.ExitCode -eq 0
            $compose = $null
        }
    }
    if ($started -and !$opened) {
        try {
            $null = Invoke-RestMethod http://127.0.0.1:3170/api/v1/session -TimeoutSec 3
            Start-Process 'http://127.0.0.1:3170/'
            $opened = $true
        } catch { Write-Warning 'Portal not ready' }
    }
    Start-Sleep -Seconds 5
}
