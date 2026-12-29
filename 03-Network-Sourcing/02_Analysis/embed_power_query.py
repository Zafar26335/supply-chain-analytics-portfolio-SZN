"""Place the DistributionFact and DataFolder query definitions in the XLSX package."""
from base64 import b64encode, b64decode
from io import BytesIO
from pathlib import Path
from struct import pack, unpack_from
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from uuid import uuid4

root = Path(__file__).resolve().parents[1]
workbook = root / "02_Analysis/Lucky_Cement_M3_Distribution.xlsx"
m = (root / "02_Analysis/DistributionFact.pq").read_text().strip()
mash = "http://schemas.microsoft.com/DataMashup"
rels = "http://schemas.openxmlformats.org/package/2006/relationships"
office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
store = "http://schemas.openxmlformats.org/officeDocument/2006/customXml"
ct = "http://schemas.openxmlformats.org/package/2006/content-types"
identifier = str(uuid4()).upper()
item = "customXml/m3DistributionMashup.xml"
props = "customXml/m3DistributionMashupProps.xml"
item_rels = "customXml/_rels/m3DistributionMashup.xml.rels"

def xml(element):
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)

def sized(data):
    return pack("<I", len(data)) + data

section = (
    'section Section1;\r\n\r\n'
    'shared DataFolder = "SET_DATA_FOLDER" meta [IsParameterQuery=true, '
    'Type="Text", IsParameterQueryRequired=true];\r\n\r\n'
    f'shared DistributionFact = {m};\r\n'
)
parts = BytesIO()
with ZipFile(parts, "w", ZIP_DEFLATED) as inner:
    inner.writestr("[Content_Types].xml", f'<Types xmlns="{ct}"><Default Extension="xml" ContentType="text/xml"/><Default Extension="m" ContentType="text/plain"/></Types>')
    inner.writestr("Config/Package.xml", f'<Package xmlns="{mash}"><Version>2.130.0.0</Version><MinVersion>2.21.0.0</MinVersion><Culture>en-US</Culture></Package>')
    inner.writestr("Formulas/Section1.m", section.encode("utf-8-sig"))
metadata = f'<LocalPackageMetadataFile xmlns="{mash}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><Items>'
for name in ("DataFolder","DistributionFact"):
    metadata += ('<Item><ItemLocation><ItemType>Formula</ItemType><ItemPath>Section1/'
                 +name+'</ItemPath></ItemLocation><StableEntries/></Item>')
metadata += '</Items></LocalPackageMetadataFile>'
permissions = (f'<PermissionList xmlns="{mash}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
               '<CanEvaluateFuturePackages>false</CanEvaluateFuturePackages><FirewallEnabled>true</FirewallEnabled>'
               '<WorkbookGroupType xsi:nil="true"/></PermissionList>')
payload = (pack("<I",0)+sized(parts.getvalue())+sized(permissions.encode())+
           sized(pack("<I",0)+sized(metadata.encode())+pack("<I",0))+sized(b"\x00"))
custom_xml = f'<?xml version="1.0" encoding="UTF-8"?><DataMashup xmlns="{mash}" sqmid="{identifier}">{b64encode(payload).decode()}</DataMashup>'
custom_props = (f'<ds:datastoreItem ds:itemID="{{{identifier}}}" xmlns:ds="{store}">'
                f'<ds:schemaRefs><ds:schemaRef ds:uri="{mash}"/></ds:schemaRefs></ds:datastoreItem>')
custom_rels = f'<Relationships xmlns="{rels}"><Relationship Id="rId1" Type="{office}customXmlProps" Target="m3DistributionMashupProps.xml"/></Relationships>'

output = workbook.with_suffix(".tmp")
with ZipFile(workbook) as old, ZipFile(output,"w",ZIP_DEFLATED) as new:
    rel_path = "xl/_rels/workbook.xml.rels"
    type_path = "[Content_Types].xml"
    relationships = ET.fromstring(old.read(rel_path))
    content_types = ET.fromstring(old.read(type_path))
    for relationship in list(relationships):
        if relationship.attrib.get("Target") == "../"+item:
            relationships.remove(relationship)
    ET.SubElement(relationships,f"{{{rels}}}Relationship",{
        "Id":"rIdM3DistributionMashup","Type":office+"customXml","Target":"../"+item})
    for override in list(content_types):
        if override.attrib.get("PartName")=="/"+props:
            content_types.remove(override)
    ET.SubElement(content_types,f"{{{ct}}}Override",{
        "PartName":"/"+props,"ContentType":"application/vnd.openxmlformats-officedocument.customXmlProperties+xml"})
    for name in old.namelist():
        if name not in {rel_path,type_path,item,props,item_rels}:
            new.writestr(name,old.read(name))
    new.writestr(rel_path,xml(relationships))
    new.writestr(type_path,xml(content_types))
    new.writestr(item,custom_xml)
    new.writestr(props,custom_props)
    new.writestr(item_rels,custom_rels)
with ZipFile(output) as archive:
    assert archive.testzip() is None
    payload = b64decode(ET.fromstring(archive.read(item)).text)
    length = unpack_from("<I",payload,4)[0]
    with ZipFile(BytesIO(payload[8:8+length])) as inner:
        assert inner.read("Formulas/Section1.m").decode("utf-8-sig")==section
output.replace(workbook)
print("Verified both query definitions are embedded in the workbook package.")
