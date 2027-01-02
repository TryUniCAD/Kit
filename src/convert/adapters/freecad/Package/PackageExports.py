from convert.LazyExport import KExportTable
from convert.adapters.freecad.Package.ReaderExports import KReaderExports

# historical spellings preserve existing callers while sharing the canonical implementation owners
KPublicExports: KExportTable = {
    **KReaderExports,
    "FreeCADAdapter": KReaderExports["FreeCadAdapter"],
    "FreeCADAdapterError": KReaderExports["FreeCadAdapterError"],
    "build_fcstd_archive": KReaderExports["BuildFcstdArchive"],
    "document_to_manifest": KReaderExports["DocToManifest"],
    "extract_freecad_manifest": KReaderExports["ExtractFreecadManifest"],
    "extract_manifest_from_fcstd": KReaderExports["ExtractManifestFromFcstd"],
    "read_freecad": KReaderExports["ReadFreecad"],
    "write_freecad": KReaderExports["WriteFreecad"],
}
