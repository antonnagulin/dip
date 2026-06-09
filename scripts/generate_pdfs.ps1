$pdfDir = Join-Path $PSScriptRoot "..\docs\pdf"
$edgePaths = @(
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
    "${env:ProgramFiles}\Microsoft\Edge\Application\msedge.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe"
)

$browser = $edgePaths | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $browser) {
    Write-Error "Не найден Edge или Chrome для генерации PDF."
    exit 1
}

function Render-Pdf($htmlName, $pdfName) {
    $htmlPath = (Resolve-Path (Join-Path $pdfDir $htmlName)).Path
    $pdfPath = Join-Path $pdfDir $pdfName
    $fileUrl = "file:///$($htmlPath -replace '\\','/')"
    & $browser `
        --headless=new `
        --disable-gpu `
        --no-pdf-header-footer `
        --virtual-time-budget=8000 `
        --print-to-pdf="$pdfPath" `
        $fileUrl
    Write-Host "Created $pdfName"
}

Render-Pdf "er_diagram.html" "ER-диаграмма.pdf"
Render-Pdf "algorithm_flowchart.html" "Блок-схема алгоритма.pdf"
Render-Pdf "er_plantuml.html" "ER-диаграмма (UML).pdf"
Write-Host "PDF files generated in $pdfDir"
