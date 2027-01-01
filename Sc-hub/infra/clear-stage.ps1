param([Parameter(Mandatory)][string]$Path)
$ErrorActionPreference = 'Stop'
$runner = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../runner')).Path
$dir = Get-Item -Force -LiteralPath $Path
if (!$dir.PSIsContainer -or $dir.Parent.FullName -ne $runner -or
    $dir.Name -notmatch '^(build|feed)-[0-9a-f]{32}\.local$' -or
    ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Unexpected staging directory'
}
foreach ($entry in Get-ChildItem -LiteralPath $dir.FullName -Force) {
    if ($entry.PSIsContainer -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Unexpected staging entry'
    }
}
Remove-Item -LiteralPath $dir.FullName -Recurse -Force
