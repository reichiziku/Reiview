[CmdletBinding()]
param(
    [Parameter(Mandatory=$true,Position=0)][string]$Project,
    [string]$Archive
)
$ErrorActionPreference = 'Stop'
$projectPath = (Get-Item -LiteralPath $Project).FullName
if (!(Test-Path -LiteralPath $projectPath -PathType Container)) { throw 'Choose an existing project folder.' }
$destination = Join-Path $projectPath '_Reiview'
if (Test-Path -LiteralPath $destination) { throw "Existing installation left intact: $destination" }
$version = '1.0'
$name = "Reiview-$version-Windows-x64.zip"
$url = "https://github.com/reichiziku/Reiview/releases/download/v$version"
$stage = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ('Reiview-' + [guid]::NewGuid().ToString('N')))
try {
    if (!$Archive) {
        $Archive = Join-Path $stage.FullName $name
        Invoke-WebRequest -UseBasicParsing -Uri "$url/$name" -OutFile $Archive
        Invoke-WebRequest -UseBasicParsing -Uri "$url/$name.sha256" -OutFile "$Archive.sha256"
    }
    $expected = ((Get-Content -LiteralPath "$Archive.sha256" -TotalCount 1) -split '\s+')[0]
    if ($expected -notmatch '^[0-9a-f]{64}$' -or (Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash -ne $expected) {
        throw 'SHA-256 mismatch. Download the ZIP and checksum again.'
    }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory((Get-Item -LiteralPath $Archive).FullName, $stage.FullName)
    $root = Join-Path $stage.FullName 'Reiview'
    & (Join-Path $root 'runtime\python.exe') -B -X utf8 (Join-Path $root 'start.py') install $projectPath
    if ($LASTEXITCODE -ne 0) { throw 'Reiview could not be installed.' }
    Write-Host "Ready: $destination\Review.cmd"
} finally {
    $tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
    if ($stage.Parent.FullName.TrimEnd('\') -eq $tempRoot -and $stage.Name -match '^Reiview-[a-f0-9]{32}$') {
        Remove-Item -LiteralPath $stage.FullName -Recurse -Force
    }
}
