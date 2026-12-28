from pathlib import Path

from convert.Formats.Fusion.DocumentCodec.Records.DocumentCatalog import DocumentCatalog
from convert.Formats.Fusion.DocumentCodec.Vocabulary.ReadVocabulary import (
    ReadVocabulary,
)
from convert.Formats.Fusion.EntityCodec.Schema.BindProfile import BindProfile
from convert.Formats.Fusion.EntityCodec.Schema.ClassSchema import ClassSchema
from convert.Formats.Fusion.EntityCodec.Schema.EntityProfile import EntityProfile
from convert.Formats.Fusion.EntityCodec.Schema.ExternalTarget import ExternalTarget
from convert.Formats.Fusion.EntityCodec.Vocabulary.CloseCatalog import CloseCatalog
from convert.Formats.Fusion.EntityCodec.Vocabulary.NativeRoot import KNativeRoot
from convert.Formats.Fusion.EntityCodec.Vocabulary.SelectClasses import SelectClasses
from convert.Formats.Fusion.SegmentCodec.Metadata.MetaRows import MetaClass


# tracking declarations belong in the design closure because auxiliary segments persist their entire schema catalog
def MakeDesignProf(
    Schemas: tuple[ClassSchema, ...],
    Classes: tuple[MetaClass, ...],
    Targets: tuple[ExternalTarget, ...],
) -> EntityProfile:
    Tracking = ReadVocabulary(
        Path(__file__).parents[1] / "Vocabulary" / "TrackedClasses.json"
    )
    Catalog = DocumentCatalog(Schemas + tuple(Entry.Value for Entry in Tracking))
    Selected = SelectClasses(Classes, Catalog, True)
    Profile = EntityProfile(
        KNativeRoot,
        CloseCatalog(Selected, Catalog, Targets),
        Targets,
        Catalog.NamedTypes,
    )
    _ = BindProfile(Profile, Classes)
    return Profile
