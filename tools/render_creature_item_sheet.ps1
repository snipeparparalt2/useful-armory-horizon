param([string]$OutputPath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Split-Path $PSScriptRoot -Parent
if (-not $OutputPath) { $OutputPath = Join-Path $root 'docs/images/creature-item-redraws.png' }
$names = @('reefsplitter','cindermaul','veilblade','prism_bow','coil_spear','briar_staff','tidal_pincer','furnace_heart','veil_membrane','prismatic_wing_shard','runed_vertebra','heartwood_core','antler_fragment')
$sheet = [Drawing.Bitmap]::new(980,480)
$g = [Drawing.Graphics]::FromImage($sheet)
$g.Clear([Drawing.Color]::FromArgb(36,38,44))
$g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
$g.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::Half
$font = [Drawing.Font]::new('Arial',10)
try {
    for ($i=0; $i -lt $names.Length; $i++) {
        $x=($i%7)*140; $y=[math]::Floor($i/7)*240
        $im=[Drawing.Bitmap]::FromFile((Join-Path $root ('content/assets/useful_armory/textures/item/'+$names[$i]+'.png')))
        try {
            $g.DrawImage($im,[Drawing.Rectangle]::new($x+6,$y+12,128,128))
            $g.DrawImage($im,[Drawing.Rectangle]::new($x+54,$y+154,32,32))
            $g.DrawString($names[$i].Replace('_',' '),$font,[Drawing.Brushes]::White,[Drawing.RectangleF]::new($x+5,$y+199,134,40))
        } finally { $im.Dispose() }
    }
    [IO.Directory]::CreateDirectory((Split-Path $OutputPath -Parent)) | Out-Null
    $sheet.Save($OutputPath)
} finally { $font.Dispose(); $g.Dispose(); $sheet.Dispose() }
Write-Output $OutputPath
