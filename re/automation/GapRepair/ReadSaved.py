import json
import sys
from pathlib import Path

def decode(source):
    from convert import open_document

    return open_document(
        source, source_format="solidworks.sldprt", strict=True,
        include_brep=False, include_tessellation=False,
    ).to_json(indent=None)


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_bytes()
    try:
        document = decode(source)
        if decode(source) != document:
            raise ValueError("candidate reader returned inconsistent documents")
    except Exception as error:
        sys.stdout.buffer.write(json.dumps({"error": type(error).__name__}).encode())
    else:
        sys.stdout.buffer.write(document.encode("utf-8"))
