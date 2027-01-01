from convert.LazyExport import KExportTable

# canonical names keep adapter implementations deferred until a caller requests their contracts
KReaderExports: KExportTable = {
    "FreeCadAdapter": ("convert.adapters.freecad.Adapter", "FreeCADAdapter"),
    "FreeCadAdapterError": ("convert.adapters.freecad.Adapter", "FreeCADAdapterError"),
    "DocToManifest": ("convert.adapters.freecad.Adapter", "document_to_manifest"),
    "ExtractFreecadManifest": (
        "convert.adapters.freecad.Adapter",
        "extract_freecad_manifest",
    ),
    "ReadFreecad": ("convert.adapters.freecad.Adapter", "read_freecad"),
    "WriteFreecad": ("convert.adapters.freecad.Adapter", "write_freecad"),
    "ExtractManifestFromFcstd": (
        "convert.adapters.freecad.Archive",
        "extract_manifest_from_fcstd",
    ),
    "BuildFcstdArchive": (
        "convert.adapters.freecad.ArchiveOutput.ArchiveWrite",
        "build_fcstd_archive",
    ),
}
