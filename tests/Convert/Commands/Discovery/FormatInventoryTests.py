from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import available_adapters as ListAdapters
from convert.adapters import AdapterNotFoundError, AdapterRegistry
from tests.Convert.Commands.Discovery.ReadFormats import ReadFormats


# a narrower writer must never confer its direction on a reader alias in focused discovery
def CheckInventory(TmpPath: FilePath) -> None:
    Registry = AdapterRegistry()
    PrimaryIds = Registry.introspect()
    Reports = ReadFormats(TmpPath)
    assert tuple(Report["format"] for Report in Reports) == PrimaryIds
    assert tuple(Writer.info.format_id for Writer in Registry.writers()) == PrimaryIds
    Names: list[str] = []
    for Reader, Report in zip(ListAdapters(), Reports, strict=True):
        assert Report["format"] == Reader.format_id
        assert Report["name"] == Reader.name
        assert Report["read"] is Report["write"] is True
        assert Report["aliases"] == list(Reader.aliases)
        assert Report["extensions"] == list(Reader.extensions)
        Writer = Registry.writer(Reader.format_id).info
        assert Report.get("write_aliases", Report["aliases"]) == list(Writer.aliases)
        assert Report.get("write_extensions", Report["extensions"]) == list(
            Writer.extensions
        )
        for Identifier in (Reader.format_id, *Reader.aliases):
            Names.append(Identifier)
            Query = Identifier.upper()
            assert Registry.reader(Query).info == Reader
            CanWrite = Identifier in (Writer.format_id, *Writer.aliases)
            if CanWrite:
                assert Registry.writer(Query).info == Writer
            else:
                with ExpectError(AdapterNotFoundError):
                    _ = Registry.writer(Query)
            (Focused,) = ReadFormats(TmpPath, Query)
            assert Focused == {**Report, "write": CanWrite}, Identifier
            assert Focused["write"] is CanWrite
    assert Registry.format_ids() == tuple(sorted(Names))
