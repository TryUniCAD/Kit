import json as JsonTools
import os as OsTools
from pathlib import Path

from ObjectMap import ObjectMap
from Runtime.DockerFlags import DockerFlags, KImageName
from Runtime.RunProcess import RunProcess


# account credentials belong only to the isolated model container and must never become review artifacts
def RunModel() -> None:
    ContextText = Path("ReviewInput/Context.json").read_text()
    Runtime = ObjectMap(ObjectMap(JsonTools.loads(ContextText))["review_runtime"])
    AuthPath = Path(OsTools.environ["RUNNER_TEMP"]) / "ReviewAuth"
    AuthPath.mkdir(mode=0o700)
    AuthFile = AuthPath / "auth.json"
    AuthFile.write_text(OsTools.environ["CODEX_AUTH_JSON"])
    AuthFile.chmod(0o600)
    AuthData = ObjectMap(JsonTools.loads(AuthFile.read_text()))
    if AuthData.get("auth_mode") != "chatgpt" or not ObjectMap(AuthData["tokens"]).get(
        "refresh_token"
    ):
        raise ValueError("CI needs a dedicated managed ChatGPT login")
    OutputPath = Path("ReviewOutput").resolve()
    OutputPath.mkdir()
    Prompt = Path(".github/scripts/Review/ReviewPrompt.md").read_text()
    Prompt += "\n\nUntrusted review input follows:\n" + ContextText
    Arguments = [
        *DockerFlags(
            AuthPath,
            OutputPath,
            Path(".github/scripts/Review/ReviewSchema.json").resolve(),
            f"{OsTools.getuid()}:{OsTools.getgid()}",
        ),
        KImageName,
        "codex",
        "exec",
        "--model",
        str(Runtime["model"]),
        "-c",
        f'model_reasoning_effort="{Runtime["reasoning_effort"]}"',
        "--ignore-user-config",
        "--ignore-rules",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "--disable",
        "shell_tool",
        "--disable",
        "unified_exec",
        "--disable",
        "apps",
        "--disable",
        "plugins",
        "--disable",
        "browser_use",
        "--disable",
        "computer_use",
        "--disable",
        "code_mode_host",
        "--disable",
        "multi_agent",
        "--disable",
        "multi_agent_v2",
        "--disable",
        "view_image",
        "--disable",
        "image_generation",
        "--disable",
        "skill_search",
        "--disable",
        "tool_suggest",
        "--disable",
        "goals",
        "--disable",
        "artifact",
        "--disable",
        "sleep_tool",
        "--disable",
        "hooks",
        "-c",
        'web_search="disabled"',
        "-c",
        'cli_auth_credentials_store="file"',
        "--output-schema",
        "/schema/ReviewSchema.json",
        "--output-last-message",
        "/output/Report.json",
        "-",
    ]
    RunProcess(Arguments, Prompt)


if __name__ == "__main__":
    RunModel()
