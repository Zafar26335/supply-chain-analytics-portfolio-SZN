from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
output = root.parent / "Lucky_Cement_Milestone_2.zip"
with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=7) as archive:
    for path in sorted(root.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and not path.name.endswith(".inspect.ndjson"):
            archive.write(path, path.relative_to(root.parent))
with ZipFile(output) as archive:
    assert archive.testzip() is None
    print(output, len(archive.namelist()), "verified files")
