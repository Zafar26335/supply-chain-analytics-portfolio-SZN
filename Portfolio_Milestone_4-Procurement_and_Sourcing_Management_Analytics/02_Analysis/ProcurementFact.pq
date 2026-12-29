// Set DataFolder to the extracted data folder.
let
    Read = (name as text) => Table.PromoteHeaders(Csv.Document(File.Contents(DataFolder & "/" & name & ".csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true]),
    POs = Table.TransformColumnTypes(Read("po_lines"),{{"qty",Int64.Type},{"unit_price_pkr",type number},{"agreed_discount",type number},{"promised",type date}},"en-US"),
    Receipts = Table.TransformColumnTypes(Read("grn_lines"),{{"accepted_qty",Int64.Type},{"received_qty",Int64.Type}},"en-US"),
    ReceiptSum = Table.Group(Receipts,{"po_line"},{{"received",each List.Sum([received_qty]),Int64.Type},{"accepted",each List.Sum([accepted_qty]),Int64.Type}}),
    Billed = Table.TransformColumnTypes(Read("invoice_lines"),{{"net_pkr",Currency.Type}},"en-US"),
    Cash = Table.TransformColumnTypes(Read("payment_allocations"),{{"allocated_pkr",Currency.Type}},"en-US"),
    CashByInvoiceLine = Table.Group(Cash,{"invoice_line"},{{"paid_gross",each List.Sum([allocated_pkr]),Currency.Type}}),
    BilledWithCash = Table.ExpandTableColumn(Table.NestedJoin(Billed,{"invoice_line"},CashByInvoiceLine,{"invoice_line"},"cash",JoinKind.LeftOuter),"cash",{"paid_gross"}),
    InvoiceSum = Table.Group(BilledWithCash,{"po_line"},{{"invoiced_net",each List.Sum([net_pkr]),Currency.Type},{"paid_gross",each List.Sum(List.RemoveNulls([paid_gross])),Currency.Type}}),
    WithReceipts = Table.ExpandTableColumn(Table.NestedJoin(POs,{"po_line"},ReceiptSum,{"po_line"},"gr",JoinKind.LeftOuter),"gr",{"received","accepted"}),
    WithInvoices = Table.ExpandTableColumn(Table.NestedJoin(WithReceipts,{"po_line"},InvoiceSum,{"po_line"},"inv",JoinKind.LeftOuter),"inv",{"invoiced_net","paid_gross"}),
    Zero = Table.ReplaceValue(WithInvoices,null,0,Replacer.ReplaceValue,{"received","accepted","invoiced_net","paid_gross"}),
    Committed = Table.AddColumn(Zero,"committed",each Number.Round([qty]*[unit_price_pkr]*(1-[agreed_discount]),2),Currency.Type),
    Result = if Table.RowCount(Committed) = 10000 and Table.RowCount(Table.Distinct(Committed,{"po_line"}))=10000 then Committed else error "PO-line grain mismatch"
in
    Result
