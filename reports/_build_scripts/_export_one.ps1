param([string]$SrcDoc, [string]$Pdf, [string]$Log)
$ErrorActionPreference = 'Stop'
$sb = New-Object System.Text.StringBuilder
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
    $doc = $w.Documents.Open($SrcDoc, $false, $true)
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $shapes = $doc.InlineShapes.Count
    $tables = $doc.Tables.Count
    if (Test-Path -LiteralPath $Pdf) { Remove-Item -LiteralPath $Pdf -Force }
    $doc.ExportAsFixedFormat($Pdf, 17)
    $size = (Get-Item -LiteralPath $Pdf).Length
    [void]$sb.AppendLine(('OK|pages={0}|words={1}|shapes={2}|tables={3}|pdf={4}' -f $pages, $words, $shapes, $tables, $size))
    $doc.Close($false)
} catch {
    [void]$sb.AppendLine(('FAIL|' + $_.Exception.Message))
} finally {
    $w.Quit()
}
[System.IO.File]::WriteAllText($Log, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
