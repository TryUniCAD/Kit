from typing import TYPE_CHECKING

from convert.LazyExport import ListExports
from convert.LazyExport import LoadExportMut
from convert.adapters.freecad.Package.PackageExports import KPublicExports

if TYPE_CHECKING:
    from convert.adapters.freecad.Adapter import (
        FreeCADAdapter as FreeCadAdapter,
        FreeCADAdapterError as FreeCadAdapterError,
        document_to_manifest as DocToManifest,
        extract_freecad_manifest as ExtractFreecadManifest,
        read_freecad as ReadFreecad,
        write_freecad as WriteFreecad,
        FreeCADAdapter as FreeCADAdapter,
        FreeCADAdapterError as FreeCADAdapterError,
    )
    from convert.adapters.freecad.Archive import (
        extract_manifest_from_fcstd as ExtractManifestFromFcstd,
    )
    from convert.adapters.freecad.ArchiveOutput.ArchiveWrite import (
        build_fcstd_archive as BuildFcstdArchive,
    )

    # historical import spelling retains its callable contract for static consumers
    document_to_manifest = DocToManifest

    # historical import spelling retains its callable contract for static consumers
    extract_freecad_manifest = ExtractFreecadManifest

    # historical import spelling retains its callable contract for static consumers
    read_freecad = ReadFreecad

    # historical import spelling retains its callable contract for static consumers
    write_freecad = WriteFreecad

    # historical import spelling retains its callable contract for static consumers
    extract_manifest_from_fcstd = ExtractManifestFromFcstd

    # historical import spelling retains its callable contract for static consumers
    build_fcstd_archive = BuildFcstdArchive

# historical discovery callers retain their documented public adapter roster
KAllValue = [
    "FreeCADAdapter",
    "FreeCADAdapterError",
    "build_fcstd_archive",
    "document_to_manifest",
    "extract_freecad_manifest",
    "extract_manifest_from_fcstd",
    "read_freecad",
    "write_freecad",
]


# wildcard callers retain historical names while their implementation owners remain deferred
__all__ = (
    "FreeCadAdapter",
    "FreeCadAdapterError",
    "DocToManifest",
    "ExtractFreecadManifest",
    "ReadFreecad",
    "WriteFreecad",
    "ExtractManifestFromFcstd",
    "BuildFcstdArchive",
    "FreeCADAdapter",
    "FreeCADAdapterError",
    "build_fcstd_archive",
    "document_to_manifest",
    "extract_freecad_manifest",
    "extract_manifest_from_fcstd",
    "read_freecad",
    "write_freecad",
    "KAllValue",
)


# format constants must not load freecad writers during another format read
def __getattr__(NameText: str) -> object:
    return LoadExportMut(__name__, globals(), KPublicExports, NameText)


# interactive callers can discover compatibility exports before loading their owners
def __dir__() -> list[str]:
    return ListExports(globals(), KPublicExports)
