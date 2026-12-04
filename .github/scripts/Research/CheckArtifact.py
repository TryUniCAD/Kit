import ast as SyntaxTree
import json as JsonCodec


# research files need syntax and executable checks without running their code or CAD loaders
def CheckArtifact(SourcePath):
    if SourcePath.is_symlink():
        raise ValueError(f"Research artifact cannot be a symbolic link: {SourcePath}")
    with SourcePath.open("rb") as SourceFile:
        Signature = SourceFile.read(4)
    if (
        SourcePath.suffix.lower() in {".dll", ".exe", ".msi", ".pdb", ".dylib", ".so"}
        or Signature
        in {
            b"\x7fELF",
            b"\xcf\xfa\xed\xfe",
            b"\xce\xfa\xed\xfe",
            b"\xfe\xed\xfa\xcf",
            b"\xfe\xed\xfa\xce",
        }
        or Signature.startswith(b"MZ")
    ):
        raise ValueError(f"Executable vendor artifacts are prohibited: {SourcePath}")
    if SourcePath.suffix == ".py":
        SyntaxTree.parse(SourcePath.read_bytes(), filename=str(SourcePath))
    elif SourcePath.suffix == ".json":
        JsonCodec.loads(SourcePath.read_bytes())
    elif SourcePath.suffix == ".jsonl":
        with SourcePath.open(encoding="utf-8") as SourceFile:
            for LineText in SourceFile:
                if LineText.strip():
                    JsonCodec.loads(LineText)
