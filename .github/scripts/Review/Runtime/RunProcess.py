import json as JsonTools
import re as RegexTools
import subprocess as ProcessTools
import time as TimeTools
from pathlib import Path
from tempfile import TemporaryFile

from Runtime.ModelArguments import ModelArguments


# hosted failures need actionable categories without exposing account credentials or untrusted model output
def RunProcess(Runtime: dict[str, object], Prompt: str, Timeout: float) -> None:
    Arguments = ModelArguments(Runtime)
    Deadline = TimeTools.monotonic() + Timeout
    Session = None
    ContextRetried = False
    for Attempt in range(4):
        Current = Arguments.copy()
        ReportPath = Path(f"ReviewOutput/Report-{Attempt}.json")
        Current[Current.index("--output-last-message") + 1] = (
            f"/output/Report-{Attempt}.json"
        )
        Current[Current.index("--name") + 1] += f"-{Attempt}"
        if Session is not None:
            Current[-1:] = ["resume", Session, "-"]
        with TemporaryFile() as ErrorFile, TemporaryFile() as EventsFile:
            try:
                Result = ProcessTools.run(
                    Current,
                    input=Prompt,
                    text=True,
                    check=False,
                    timeout=max(0.001, Deadline - TimeTools.monotonic()),
                    stdout=EventsFile,
                    stderr=ErrorFile,
                )
            except ProcessTools.TimeoutExpired:
                ProcessTools.run(
                    [
                        "docker",
                        "stop",
                        "--time=10",
                        Current[Current.index("--name") + 1],
                    ],
                    timeout=20,
                    check=False,
                    stdout=ProcessTools.DEVNULL,
                    stderr=ProcessTools.DEVNULL,
                )
                raise TimeoutError(
                    "Model exceeded its twenty minute execution safety limit"
                ) from None
            if Result.returncode:
                ErrorFile.seek(max(0, ErrorFile.tell() - 65536))
                ErrorText = ErrorFile.read().decode(errors="replace").lower()
                for Marker, Category in (
                    (
                        "refresh_token_reused",
                        "account refresh token was already rotated",
                    ),
                    ("refresh token", "account refresh failed"),
                    ("401 unauthorized", "account authentication was rejected"),
                    ("model_not_found", "requested model is unavailable"),
                    ("not supported", "requested capability is unsupported"),
                    ("unknown feature", "runtime feature configuration was rejected"),
                    (
                        "unexpected argument",
                        "runtime command configuration was rejected",
                    ),
                    (
                        "permission denied",
                        "runtime filesystem or sandbox permission was denied",
                    ),
                    ("bwrap:", "linux sandbox initialization failed"),
                    ("landlock", "linux sandbox initialization failed"),
                    ("operation not permitted", "container operation was denied"),
                    ("unknownissuer", "runtime certificate authority is unavailable"),
                    (
                        "certificate verify failed",
                        "runtime certificate verification failed",
                    ),
                    (
                        "invalid peer certificate",
                        "runtime certificate verification failed",
                    ),
                    ("error sending request", "account service connection failed"),
                    ("rate limit", "account service rate limit was reached"),
                    ("quota", "account service quota was reached"),
                ):
                    if Marker in ErrorText:
                        raise RuntimeError(
                            f"Review runtime failed: {Category}"
                        ) from None
                raise RuntimeError(
                    f"Review runtime exited with status {Result.returncode}"
                )
            EventsFile.seek(0)
            Started = []
            for Line in EventsFile:
                Event = JsonTools.loads(Line)
                if Event.get("type") == "thread.started":
                    Started.append(Event.get("thread_id"))
            if (
                len(Started) != 1
                or not isinstance(Started[0], str)
                or not RegexTools.fullmatch(
                    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
                    Started[0],
                )
                or (Session is not None and Started[0] != Session)
            ):
                raise ValueError("Invalid review session identity")
            Session = Started[0]
        Report = JsonTools.loads(ReportPath.read_text())
        if type(Report.get("complete")) is not bool:
            raise ValueError("Invalid review completion state")
        Coverage = ProcessTools.run(
            [
                "node",
                ".github/scripts/Review/Bundle/Validate.cjs",
                "ReviewInput/Bundle/Manifest.json",
                "ReviewCoverage/Reads.jsonl",
                str(Runtime["bundle_sha256"]),
                "--missing",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=max(0.001, Deadline - TimeTools.monotonic()),
        )
        Missing = JsonTools.loads(Coverage.stdout)["missing"]
        if Attempt == 3 or (not Missing and (Report["complete"] or ContextRetried)):
            ReportPath.replace("ReviewOutput/Report.json")
            return
        if not Missing:
            ContextRetried = True
            Prompt = (
                "Continue the same review. Required source receipts are complete, but your verdict was incomplete. "
                "Use the source tools to seek any specific missing caller context and reassess using the original context. "
                "If material context remains unavailable, retain an incomplete verdict."
            )
        else:
            Prompt = (
                "Continue the same review. The trusted receipt identifies these exact unread source byte ranges: "
                + JsonTools.dumps(Missing, separators=(",", ":"))
                + ". Read them with review_source and reassess the review using the original context. "
                "If material context remains unavailable, retain an incomplete verdict."
            )
