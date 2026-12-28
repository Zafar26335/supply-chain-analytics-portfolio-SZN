from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
dest=root.parent/"Lucky_Cement_Milestone_4.zip"
with ZipFile(dest,"w",ZIP_DEFLATED,compresslevel=7) as archive:
    for f in sorted(root.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith(".inspect.ndjson"):
            archive.write(f,f.relative_to(root.parent))
with ZipFile(dest) as archive:
    assert archive.testzip() is None
    print(f"Verified {len(archive.namelist())} files in {dest.name}.")
