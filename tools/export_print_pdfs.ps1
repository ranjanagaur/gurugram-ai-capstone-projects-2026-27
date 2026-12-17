$ErrorActionPreference = "Stop"
$root = "C:\Users\Ranjana Gaur\Downloads\final grade XII projects\GURUGRAM_AI_CAPSTONE_PROJECTS_2026_27"
$tempRoot = Join-Path $root "tools\_pdf_build"
if (Test-Path $tempRoot) { Remove-Item $tempRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$folders = Get-ChildItem $root -Directory | Where-Object { $_.Name -match '^\d{2}_' -and $_.Name -notlike '99*' }
try {
    foreach ($folder in $folders) {
        $out = Join-Path $folder.FullName "PRINT_READY_SUBMISSION"
        $temp = Join-Path $tempRoot $folder.Name
        New-Item -ItemType Directory -Force -Path $temp | Out-Null
        foreach ($name in @(
            "01_Logbook_Cover_Page.docx",
            "02_Project_Logbook.docx",
            "03_Project_Report_Cover_Page.docx",
            "04_Detailed_Project_Report.docx"
        )) {
            $docx = Join-Path $out $name
            $pdf = Join-Path $temp ($name -replace '\.docx$', '.pdf')
            $doc = $word.Documents.Open($docx, $false, $false, $false)
            foreach ($toc in @($doc.TablesOfContents)) { $toc.Update() }
            $null = $doc.Fields.Update()
            $doc.Save()
            $doc.ExportAsFixedFormat($pdf, 17)
            $doc.Close($false)
            Write-Output "exported $($folder.Name) $name"
        }
    }
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
Write-Output "WORD_DONE"
