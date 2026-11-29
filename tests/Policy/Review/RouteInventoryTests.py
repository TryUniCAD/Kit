import ast as AstTools
import json as JsonTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path

# the inventory reads the production review scripts and workflow from this checkout
KRootPath = Path(__file__).resolve().parents[3]

# every api helper whose first argument becomes a gh api route
KRouteCallers = frozenset(("ApiCall", "ReadPages"))

# representative runtime values keep each substituted expression in the shape its caller produces
KSamples = (
    ("base_sha", "b" * 40),
    ("sha", "a" * 40),
    ("Sha", "a" * 40),
    ("GITHUB_REPOSITORY", "TryUniCAD/Kit"),
    ("RepoName", "TryUniCAD/Kit"),
    ("quote(", "feature/review-fix"),
    ("QueryText", "app_id=1&check_name=Account+review+result&filter=all"),
    ("AppSlug", "unifiedcad"),
)

# the real validator runs in a separate interpreter exactly as review scripts import it
KCheckText = """import json, sys
from ApiRoute import ApiRoute
Rejected = []
for Route in json.load(sys.stdin):
    try:
        ApiRoute(Route)
    except ValueError:
        Rejected.append(Route)
print(json.dumps(Rejected))
"""


# substituted expressions render from their source text so new value kinds use a conservative sample
def RenderValue(AstNode: AstTools.expr, Bindings: dict[str, AstTools.expr]) -> str:
    if isinstance(AstNode, AstTools.Name) and AstNode.id in Bindings:
        return RenderRoute(Bindings[AstNode.id], Bindings)
    SourceText = AstTools.unparse(AstNode)
    for Marker, Sample in KSamples:
        if Marker in SourceText:
            return Sample
    return "42"


# routes are literal strings or f strings and any other expression is an unreviewed route source
def RenderRoute(AstNode: AstTools.expr, Bindings: dict[str, AstTools.expr]) -> str:
    if isinstance(AstNode, AstTools.Constant) and isinstance(AstNode.value, str):
        return AstNode.value
    if isinstance(AstNode, AstTools.Name) and AstNode.id in Bindings:
        return RenderRoute(Bindings[AstNode.id], Bindings)
    assert isinstance(AstNode, AstTools.JoinedStr), AstTools.unparse(AstNode)
    return "".join(RenderPart(RoutePart, Bindings) for RoutePart in AstNode.values)


# literal fragments stay verbatim while formatted values render from their substituted expression
def RenderPart(RoutePart: AstTools.expr, Bindings: dict[str, AstTools.expr]) -> str:
    if isinstance(RoutePart, AstTools.Constant):
        return str(RoutePart.value)
    assert isinstance(RoutePart, AstTools.FormattedValue)
    return RenderValue(RoutePart.value, Bindings)


# string assignments let a named route such as a reaction endpoint resolve to its literal template
def ReadBindings(SyntaxTree: AstTools.Module) -> dict[str, AstTools.expr]:
    Bindings: dict[str, AstTools.expr] = {}
    for AstNode in AstTools.walk(SyntaxTree):
        if isinstance(AstNode, AstTools.Assign) and len(AstNode.targets) == 1:
            Target = AstNode.targets[0]
            if isinstance(Target, AstTools.Name) and isinstance(
                AstNode.value, (AstTools.JoinedStr, AstTools.Constant)
            ):
                Bindings[Target.id] = AstNode.value
    return Bindings


# every production api call site contributes its rendered route including the pagination suffix
def CollectRoutes() -> list[str]:
    Routes: list[str] = []
    for SourcePath in sorted((KRootPath / ".github/scripts/Review").rglob("*.py")):
        if SourcePath.name == "ReadPages.py":
            continue
        SyntaxTree = AstTools.parse(SourcePath.read_text())
        Bindings = ReadBindings(SyntaxTree)
        for AstNode in AstTools.walk(SyntaxTree):
            if not (
                isinstance(AstNode, AstTools.Call)
                and isinstance(AstNode.func, AstTools.Name)
                and AstNode.func.id in KRouteCallers
            ):
                continue
            Route = RenderRoute(AstNode.args[0], Bindings)
            if AstNode.func.id == "ReadPages":
                Route += ("&" if "?" in Route else "?") + "per_page=100&page=1"
            Routes.append(Route)
    return Routes


# the stricter route grammar must accept every route the hosted reviewer actually builds
def CheckRoutes() -> None:
    Routes = CollectRoutes()
    assert len(Routes) >= 30, Routes
    Result = ProcessTools.run(
        [SysTools.executable, "-c", KCheckText],
        cwd=KRootPath / ".github/scripts/Review",
        input=JsonTools.dumps(Routes),
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    assert JsonTools.loads(Result.stdout) == [], Result.stdout


# trusted path roots assume the default checkout location and repository root working directory in every review job
def CheckCheckouts() -> None:
    WorkflowText = (KRootPath / ".github/workflows/AccountReview.yml").read_text()
    Steps = WorkflowText.split("\n      - ")
    Checkouts = [StepText for StepText in Steps if "actions/checkout@" in StepText]
    assert len(Checkouts) >= 4
    for StepText in Checkouts:
        assert "\n          path:" not in StepText, StepText
    assert "working-directory:" not in WorkflowText
