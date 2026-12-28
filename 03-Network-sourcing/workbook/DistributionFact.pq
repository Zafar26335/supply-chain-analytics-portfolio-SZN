// DataFolder is a local text parameter set to the extracted data directory.
let
    CSV = (file as text) => Table.PromoteHeaders(
        Csv.Document(File.Contents(DataFolder & "/" & file),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
        [PromoteAllScalars=true]),
    Unique = (t as table, key as list) => if Table.RowCount(t) = Table.RowCount(Table.Distinct(t,key)) then t else error "Duplicate source key",
    Extend = (t as table, leftKey as list, dim as table, uniqueKey as list, alias as text, keep as list) as table =>
        Table.ExpandTableColumn(Table.NestedJoin(t,leftKey,Unique(dim,uniqueKey),uniqueKey,alias,JoinKind.LeftOuter),
            alias,keep,List.Transform(keep,each alias & "." & _)),
    Raw = Unique(CSV("shipments.csv"),{"shipment_id"}),
    OptionalDate = (v as nullable text) as nullable datetime => if v=null or Text.Trim(v)="" then null else DateTime.FromText(v,[Culture="en-US"]),
    Timestamps = Table.TransformColumns(Raw,{{"dispatch",OptionalDate,type datetime},{"promised",OptionalDate,type datetime},
        {"delivered",OptionalDate,type nullable datetime}}),
    Shipment = Table.TransformColumnTypes(Timestamps,{{"bags",Int64.Type},{"tonnes",type number},{"tonne_km",type number},{"freight_pkr",Currency.Type}},"en-US"),
    Lane = Extend(Shipment,{"lane"},CSV("lanes_and_distances.csv"),{"lane"},"lane_info",{"road_km","service_limit_h","mode"}),
    Rate = Extend(Lane,{"lane"},CSV("freight_rates.csv"),{"lane"},"tariff",{"pkr_t","min_charge_pkr","truck_payload_t"}),
    Demand = Extend(Rate,{"month","zone","sku"},CSV("demand_monthly.csv"),{"month","zone","sku"},"demand",{"gross_t","fulfilled_t","event_flag"}),
    Supply = Extend(Demand,{"origin"},CSV("supply.csv"),{"plant"},"supply",{"dispatch_cap_t","production_pkr_t"}),
    DC = Extend(Supply,{"dc"},CSV("dc_costs.csv"),{"dc"},"dc_cost",{"fixed_monthly_pkr","handling_pkr_t"}),
    Typed = Table.TransformColumnTypes(DC,{{"lane_info.road_km",type number},{"lane_info.service_limit_h",type number},
        {"tariff.pkr_t",Currency.Type},{"demand.gross_t",type number},{"demand.fulfilled_t",type number},
        {"supply.dispatch_cap_t",type number},{"dc_cost.fixed_monthly_pkr",Currency.Type},{"dc_cost.handling_pkr_t",Currency.Type}},"en-US"),
    Fact = if Table.RowCount(Typed)<>Table.RowCount(Raw) or List.Contains(Typed[#"lane_info.mode"],null)
        or List.Contains(Typed[#"demand.gross_t"],null) or List.Contains(Typed[#"supply.dispatch_cap_t"],null)
        or List.Contains(Typed[#"tariff.pkr_t"],null)
        or not Table.IsEmpty(Table.SelectRows(Typed, each [dc] <> null and [dc] <> "" and [#"dc_cost.fixed_monthly_pkr"] = null))
        then error "Fact rows changed or source dimension missing" else Typed
in
    Fact
