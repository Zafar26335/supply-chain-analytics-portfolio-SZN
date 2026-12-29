// Create a Power Query text parameter named DataFolder, then paste this query into Advanced Editor.
let
    ReadCsv = (file as text) as table => Table.PromoteHeaders(
        Csv.Document(File.Contents(DataFolder & "/" & file),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
        [PromoteAllScalars=true]),
    Demand = Table.TransformColumnTypes(ReadCsv("demand_daily.csv"),
        {{"date",type date},{"series",type text},{"gross_demand",Int64.Type},{"fulfilled",Int64.Type},{"lost",Int64.Type},
         {"returns_rejected",Int64.Type},{"promotion",Int64.Type},{"stockout",Int64.Type},{"bom_version",type text}},"en-US"),
    Inventory = Table.TransformColumnTypes(ReadCsv("inventory_daily.csv"),
        {{"date",type date},{"series", type text},{"opening",Int64.Type},{"receipts",Int64.Type},
         {"issues",Int64.Type},{"adjustments",Int64.Type},{"closing",Int64.Type},{"on_order",Int64.Type},
         {"inventory_position",Int64.Type},{"aged_units",Int64.Type},{"stock_value_pkr",Currency.Type}},"en-US"),
    Sites = Table.SelectColumns(ReadCsv("sites_and_locations.csv"),{"series","region","bin","capacity","uom"}),
    Checked = (t as table, keys as list) as table =>
        if Table.RowCount(t)=Table.RowCount(Table.Distinct(Table.SelectColumns(t,keys))) then t
        else error "Duplicate relationship key",
    Joined = Table.NestedJoin(Checked(Demand,{"date","series"}),{"date","series"},
        Checked(Inventory,{"date","series"}),{"date","series"},"inventory",JoinKind.LeftOuter),
    WithStock = Table.ExpandTableColumn(Joined,"inventory",{"opening","receipts","issues","adjustments","closing","on_order",
        "inventory_position","aged_units","stock_value_pkr"}),
    JoinedSites = Table.NestedJoin(WithStock,{"series"},Checked(Sites,{"series"}),{"series"},"site_info",JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(JoinedSites,"site_info",{"region","bin","capacity","uom"}),
    Typed = Table.TransformColumnTypes(Expanded,{{"capacity",Int64.Type}},"en-US"),
    Result = if List.Contains(Typed[closing],null) or List.Contains(Typed[uom],null) then error "Unmapped fact row" else Typed
in
    Result
