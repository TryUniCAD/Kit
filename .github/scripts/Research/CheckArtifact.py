import ast as SyntaxTree
import json as JsonCodec


# research files need syntax and executable checks without running their code or cad loaders
def CheckArtifact(SourcePath):
    if (
        SourcePath.is_symlink()
        or not SourcePath.is_file()
        or SourcePath.stat().st_mode & 0o111
    ):
        raise ValueError(
            f"Expected a regular non-executable research file: {SourcePath}"
        )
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
        or (Signature.startswith(b"#!") and SourcePath.suffix.lower() != ".py")
    ):
        raise ValueError(f"Executable vendor artifacts are prohibited: {SourcePath}")
    if SourcePath.suffix.lower() == ".py":
        SyntaxTree.parse(SourcePath.read_bytes(), filename=str(SourcePath))
    elif SourcePath.suffix.lower() == ".json":
        JsonCodec.loads(SourcePath.read_bytes())
    elif SourcePath.suffix.lower() == ".jsonl":
        with SourcePath.open(encoding="utf-8") as SourceFile:
            for LineText in SourceFile:
                if LineText.strip():
                    JsonCodec.loads(LineText)
