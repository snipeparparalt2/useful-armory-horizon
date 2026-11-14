param([string]$OutputDirectory)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression
$root=Split-Path $PSScriptRoot -Parent
if (-not $OutputDirectory) { $OutputDirectory=Join-Path $root 'dist' }
[IO.Directory]::CreateDirectory($OutputDirectory) | Out-Null
$names=@('reefsplitter','cindermaul','veilblade','prism_bow','coil_spear','briar_staff','tidal_pincer','furnace_heart','veil_membrane','prismatic_wing_shard','runed_vertebra','heartwood_core','antler_fragment')
$file=Join-Path $OutputDirectory 'useful-armory-new-item-textures-v2.zip'
$stream=[IO.File]::Open($file,[IO.FileMode]::Create)
$zip=[IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create)
function Entry([string]$name,[byte[]]$bytes) {
    $entry=$zip.CreateEntry($name,[IO.Compression.CompressionLevel]::Optimal)
    $entry.LastWriteTime=[DateTimeOffset]::new(2026,11,14,0,0,0,[TimeSpan]::Zero)
    $s=$entry.Open()
    try { $s.Write($bytes,0,$bytes.Length) } finally { $s.Dispose() }
}
try {
    $metadata='{"pack":{"description":"Useful Armory - 13 new items, richer colors and crisp outlines","min_format":[97,1],"max_format":[97,1]}}'
    Entry 'pack.mcmeta' ([Text.Encoding]::UTF8.GetBytes($metadata))
    foreach ($name in $names) {
        $relative='assets/useful_armory/textures/item/'+$name+'.png'
        Entry $relative ([IO.File]::ReadAllBytes((Join-Path $root ('content/'+$relative))))
    }
    $readme=@'
Useful Armory: new item textures v2

For the six-creature development roster on Horizon fdc87ae (26.3).
Put this ZIP in the game's resourcepacks folder, enable it in Resource Packs,
and place it above other packs that change the same items.

This pack replaces only the 13 new item sprites. It does not add the items
or mobs; the creature-roster version of Useful Armory must already be installed.
The updated pixels are also saved in that roster's content/assets directory.

Each sprite is original 32x32 pixel art with a transparent background.
Hypixel+ was used as a visual reference only; no files from it are included.
No in-game testing was performed on this texture revision, at the owner's request.
'@
    Entry 'README.txt' ([Text.Encoding]::UTF8.GetBytes($readme))
} finally { $zip.Dispose(); $stream.Dispose() }
$check=[IO.Compression.ZipFile]::OpenRead($file)
try {
    if ($check.Entries.Count -ne 15) { throw 'Unexpected texture pack entry count' }
    foreach($entry in $check.Entries){if($entry.Length -eq 0){throw ('Empty ZIP entry: '+$entry.FullName)}}
} finally { $check.Dispose() }
Get-FileHash -Algorithm SHA256 $file | ForEach-Object { $_.Hash.ToLower()+'  '+[IO.Path]::GetFileName($file) } | Set-Content (Join-Path $OutputDirectory 'useful-armory-new-item-textures-v2.sha256')
Write-Output $file
