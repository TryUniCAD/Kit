from pathlib import Path
import sys

from ReaderSources import reader_sources, research_sources


def ReplayIdentity(root):
    root = Path(root).resolve(strict=True)
    automation = Path(__file__).resolve().parents[2]
    tool_sources = research_sources(automation.parents[1], ("InferenceGrid/Authoring/ReplayRetained.py",))
    return dict(version=1, application='solidworks', stage='retained-decode-comparison',
                sdk_sources=reader_sources(root, 'solidworks'), tool_sources=tool_sources,
                python=sys.version, options=dict(strict=True, include_brep=False, include_tessellation=False))
