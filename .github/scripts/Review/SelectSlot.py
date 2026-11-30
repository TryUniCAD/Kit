# admission assigns only public slot metadata before any account secret is loaded
import os as OsTools

# output paths retain the same trusted channel checks as review admission
from Security.ResolveChannel import ResolveChannel


# independent serialized streams distribute requests without sharing rotating credentials
def SelectSlot() -> None:
    Capacity = int(OsTools.environ.get("REVIEW_CAPACITY") or "1")
    if not 1 <= Capacity <= 15:
        raise ValueError("Review capacity must be between 1 and 15")
    RunNumber = int(OsTools.environ["GITHUB_RUN_NUMBER"])
    if RunNumber < 1:
        raise ValueError("Invalid workflow run number")
    SlotIndex = (RunNumber - 1) % Capacity + 1
    SecretName = "CODEX_AUTH_JSON"
    GroupName = "account-review-auth"
    if SlotIndex > 1:
        SecretName += f"_{SlotIndex:02d}"
        GroupName += f"-{SlotIndex:02d}"
    with ResolveChannel(OsTools.environ["GITHUB_OUTPUT"]).open("a") as OutputFile:
        OutputFile.write(f"secret={SecretName}\ngroup={GroupName}\n")


if __name__ == "__main__":
    SelectSlot()
