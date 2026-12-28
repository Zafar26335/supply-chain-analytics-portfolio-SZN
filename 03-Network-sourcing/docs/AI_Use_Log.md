# AI use and verification
- User request: “ok sure. Move onto milestone 3. provide the complete package.”
- Model brief: carry forward approved BOM v1.0 and 50 kg OPC dealer planning data. Generate real-keyed, clearly labeled synthetic distribution records, compare a legacy dispatch rule with an allocation LP and a location MILP, and return story-driven dashboards for three audiences.
- AI prepared source review, schema, Python solver, scenario calculations, workbook formulas, dashboards and memo. No internal company records were requested or accessed.
- Corrections included fixing the inherited unit-cost field alias, pinning to the tested PuLP CBC interface, applying a 0.0001-tonne/equivalent-trip numerical tolerance to rounded solver output, and separating shipment volume from multi-leg mileage and cost.
- Verified customer bag totals against the frozen Milestone 2 input, checksummed the ZIP, reconciled monthly cost components, checked facility and fleet limits, and reproduced the mathematical small instance independently.
- Desktop Excel Power Query and native slicer runtime are outside the verification environment. Interactive dashboard filters are provided in HTML.
