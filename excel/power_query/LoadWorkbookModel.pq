// Excel Power Query M Query: Load Clean P&L + Inventory + Sales Summary into Excel Data Model
let
    LoadCsv = (tbl as text) =>
        let
            Path = Text.TrimEnd(pDataFolder, "\\") & "\\" & tbl & ".csv",
            Raw = Csv.Document(File.Contents(Path), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
            Headers = Table.PromoteHeaders(Raw, [PromoteAllScalars=true])
        in
            Headers,
    DimCasa = LoadCsv("DimCasa"),
    DimGLAccount = LoadCsv("DimGLAccount"),
    DimInventoryItem = LoadCsv("DimInventoryItem"),
    FactPNL = LoadCsv("FactPNL")
in
    [DimCasa = DimCasa, DimGLAccount = DimGLAccount, DimInventoryItem = DimInventoryItem, FactPNL = FactPNL]
