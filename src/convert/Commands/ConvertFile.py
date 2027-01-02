from convert.adapters.registry.RegistryErrors import NotFoundError
from convert.api.ApiContext import GetRegistry
from convert.api.ApiWrite import WriteDocument
from convert.Commands.CliOptions import CliOptions
from convert.Commands.Qualified.PlanConversion import PlanConversion
from convert.Commands.Qualified.ReadConversion import ReadConversion
from convert.Commands.WriteReport import WriteReport
from convert.Formats.SourceFormat import ResolveFormat

# destination selection must respect writer suffixes even when users supply an explicit format
KWriterHint = (
    "Run kit formats to find a writer and its supported suffixes. "
    "Use a matching suffix and select the writer with --to FORMAT."
)

# a conflicting output must remain intact while the user chooses another path
KOutputHint = "An output already exists. Choose an unused destination path."


# file conversion must preserve reader identity while enforcing portable data and native writer policy
def ConvertFile(Options: CliOptions) -> dict[str, object]:
    if Options.Destination is None:
        raise ValueError("Conversion requires a destination")
    Registry = GetRegistry()
    DestFormat = Options.DestFormat
    if DestFormat is None:
        Writers = tuple(
            Adapter
            for Adapter in Registry.GetWriters()
            if Options.Destination.suffix.casefold()
            in {Extension.casefold() for Extension in Adapter.info.Extensions}
        )
        if not Writers:
            raise ValueError(
                f"no writer supports the destination suffix. {KWriterHint}"
            )
        if len(Writers) != 1:
            raise ValueError(f"Destination suffix is ambiguous. {KWriterHint}")
        DestFormat = Writers[0].info.FormatId
    Reader = (
        Registry.GetReader(Options.SourceFormat)
        if Options.SourceFormat
        else Registry.PickReader(Options.Source)
    )
    try:
        Writer = Registry.GetWriter(DestFormat)
    except NotFoundError as Error:
        Error.add_note(KWriterHint)
        raise
    Document = ReadConversion(
        Options.Source,
        Reader,
        Writer,
        Options.Configuration,
        HasReceipt=Options.NativeMeasurePath is not None,
    )
    Document, Values = PlanConversion(
        Document,
        Reader,
        Writer,
        Options.Source,
        Options.Destination,
        Options.NativeMeasurePath,
    )
    try:
        Result = WriteDocument(
            Document,
            Options.Destination,
            DestFormat=DestFormat,
            Configuration=Options.Configuration,
            Overwrite=Options.Overwrite,
            ValidateData=True,
            AllowCarrier=False,
            InputValues=Values,
        )
    except FileExistsError as Error:
        Error.add_note(KOutputHint)
        raise
    except NotFoundError as Error:
        Error.add_note(KWriterHint)
        raise
    return {
        "source_format": ResolveFormat(Document, Reader),
        "destination_format": Result.AdapterName,
        **WriteReport(Result),
    }
