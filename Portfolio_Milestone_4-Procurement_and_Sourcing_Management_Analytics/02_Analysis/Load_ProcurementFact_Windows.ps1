# Run with desktop Excel installed, after extracting the ZIP. Saves a separate workbook.
$ErrorActionPreference = 'Stop'
$inputPath = Join-Path $PSScriptRoot 'Lucky_Cement_M4_Procurement.xlsx'
$data = (Resolve-Path (Join-Path $PSScriptRoot '../01_Data')).Path
$outputPath = Join-Path $PSScriptRoot 'Lucky_Cement_M4_Procurement_Refreshed.xlsx'
if (Test-Path $outputPath) { throw "Move the existing Refreshed workbook before running again." }
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $true
$book = $null
try {
    $book = $excel.Workbooks.Open($inputPath,0,$true)
    $parameter = '"' + $data.Replace('"','""') + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
    $formula = Get-Content -Raw (Join-Path $PSScriptRoot 'ProcurementFact.pq')
    foreach ($definition in @(@{Name='DataFolder'; Formula=$parameter}, @{Name='ProcurementFact'; Formula=$formula})) {
        $query = $null
        try { $query = $book.Queries.Item($definition.Name) } catch { }
        if ($null -eq $query) {
            $null = $book.Queries.Add($definition.Name,$definition.Formula)
        } else {
            $query.Formula = $definition.Formula
        }
    }
    $sheet = $book.Worksheets.Add()
    $sheet.Name = 'ProcurementFact'
    $connection = 'OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=ProcurementFact;Extended Properties=""'
    $table = $sheet.ListObjects.Add(0,$connection,$true,1,$sheet.Range('A1'))
    $qt = $table.QueryTable
    $qt.CommandType = 2
    $qt.CommandText = 'SELECT * FROM [ProcurementFact]'
    $qt.BackgroundQuery = $false
    if (-not $qt.Refresh($false)) { throw 'Excel did not complete the query refresh.' }
    $excel.CalculateUntilAsyncQueriesDone()
    if ($table.ListRows.Count -ne 10000) { throw "Expected 10000 rows, got $($table.ListRows.Count)." }
    $book.SaveAs($outputPath,51)
    Write-Host "Saved $outputPath with $($table.ListRows.Count) Power Query rows."
} finally {
    if ($null -ne $book) { $book.Close($false) }
    $excel.Quit()
    $null = [Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
}
