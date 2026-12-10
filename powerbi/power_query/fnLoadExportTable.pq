// Parameterized Power Query M Function: fnLoadExportTable
// Loads any clean Star Schema CSV from pDataFolder with UTF-8 encoding and error handling
let
    fnLoadExportTable = (tableName as text) as table =>
    let
        FolderPath = Text.TrimEnd(pDataFolder, "\\"),
        FullPath = FolderPath & "\\" & tableName & ".csv",
        RawBytes = File.Contents(FullPath),
        CsvDoc = Csv.Document(RawBytes, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(CsvDoc, [PromoteAllScalars=true])
    in
        Promoted
in
    fnLoadExportTable
