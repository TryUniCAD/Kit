from pathlib import Path
from re import DOTALL, MULTILINE, finditer


# both entry points must stay limited to metadata before privileged jobs can start
def CheckTriggers() -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Workflow = (RootPath / ".github/workflows/AccountReview.yml").read_text()
    Dispatcher = (RootPath / ".github/workflows/ReviewRequest.yml").read_text()
    Opening = Dispatcher.split("  pull_request_target:", 1)[1].split(
        "  issue_comment:", 1
    )[0]
    assert "types: [opened]" in Opening
    assert "github.event.action == 'opened'" in Dispatcher
    assert "github.run_attempt == 1" in Dispatcher
    assert "github.rest.actions.createWorkflowDispatch" in Dispatcher
    assert "secrets:" not in Dispatcher and "actions/checkout" not in Dispatcher
    assert "workflow_dispatch:" in Workflow
    assert "github.event.sender.type == 'Bot'" in Workflow
    assert "inputs.comment == '' && inputs.opening != ''" in Workflow
    assert "github.run_attempt == 1" in Workflow
    assert "github.event.pull_request.head" not in Workflow


# each slot must load and save only its own login while holding the selected lock
def VerifySlots(ReviewJob: str) -> None:
    assert "environment: AccountReview" in ReviewJob
    assert "group: ${{ needs.admit.outputs.group }}" in ReviewJob
    for Index in range(1, 16):
        Binding = f"CODEX_AUTH_JSON_{Index:02d}"
        assert (
            f"needs.admit.outputs.secret == '{Binding}' && secrets.{Binding})"
            in ReviewJob
        )
    assert (
        "needs.admit.outputs.secret == 'CODEX_AUTH_JSON' && secrets.CODEX_AUTH_JSON)"
        in ReviewJob
    )
    assert "secrets[" not in ReviewJob
    assert "REVIEW_AUTH_SECRET: ${{ needs.admit.outputs.secret }}" in ReviewJob


# normal workflow sections expose policy edges while actionlint and zizmor validate full yaml semantics
def CheckQueueFlow() -> None:
    RootPath = Path(__file__).resolve().parents[3]
    Workflow = (RootPath / ".github/workflows/AccountReview.yml").read_text()
    JobMaps = {
        MatchData[1]: MatchData[2]
        for MatchData in finditer(
            r"^  ([a-z]+):\n(.*?)(?=\n  [a-z]+:\n|\Z)", Workflow, DOTALL | MULTILINE
        )
    }
    assert "needs: admit" in JobMaps["acknowledge"]
    assert "needs.admit.outputs.mention == 'true'" in JobMaps["acknowledge"]
    assert "concurrency:" not in JobMaps["acknowledge"]
    assert "CODEX_AUTH_JSON" not in JobMaps["acknowledge"]
    assert "secrets." not in JobMaps["admit"]
    assert "needs: [admit, budget]" in JobMaps["review"]
    assert "needs: [admit, acknowledge, budget, review]" in JobMaps["react"]
    assert "group: account-review-spending-ledger" in JobMaps["budget"]
    assert "group: account-review-spending-ledger" in JobMaps["settle"]
    assert "vars.ACCOUNT_REVIEW_CAPACITY" in JobMaps["admit"]
    assert "sparse-checkout: &ReviewTools" in JobMaps["admit"]
    for JobName in ("acknowledge", "budget", "settle", "react"):
        assert "sparse-checkout: *ReviewTools" in JobMaps[JobName]
    assert "sparse-checkout:" not in JobMaps["review"]
    assert "needs.budget.outputs.allowed == 'true'" in JobMaps["review"]
    VerifySlots(JobMaps["review"])
    assert "image: ${{ steps.image.outcome }}" in JobMaps["review"]
    assert "REVIEW_IMAGE_STATUS: ${{ needs.review.outputs.image }}" in JobMaps["react"]
    assert "if: always() && steps.image.outcome == 'success'" in JobMaps["review"]
    assert (
        JobMaps["review"].index("run: python .github/scripts/Review/PollMentions.py")
        < JobMaps["review"].index("run: python .github/scripts/Review/Prepare.py")
        < JobMaps["review"].index("run: python .github/scripts/Review/RunModel.py")
        < JobMaps["review"].index("run: python .github/scripts/Review/SaveAuth.py")
        < JobMaps["review"].index("run: python .github/scripts/Review/Publish.py")
        < JobMaps["review"].index("run: python -m Usage.CheckSlot")
    )
    assert "needs.review.outputs.published != 'true' &&" in JobMaps["react"]
    assert "name: ReviewRequest" not in Workflow


# stale image receipts force every review to rebuild when a copied source misses the publisher trigger
def CheckImagePaths() -> None:
    RootPath = Path(__file__).resolve().parents[3]
    ImageRoot = Path(".github/scripts/Review")
    Recipe = (RootPath / ImageRoot / "Dockerfile").read_text()
    Inputs = {ImageRoot / "Dockerfile"} | {
        ImageRoot / Entry.split()[1]
        for Entry in Recipe.splitlines()
        if Entry.startswith("COPY ")
    }
    Workflow = (RootPath / ".github/workflows/ReviewImage.yml").read_text()
    Receipt = (RootPath / ImageRoot / "Runtime/ImageHashes.py").read_text()
    for Source in Inputs:
        assert f"      - {Source.as_posix()}\n" in Workflow
        assert f'"{Source.as_posix()}"' in Receipt
    assert "RUN --network=none node /opt/kit-review/InstallCatalog.cjs" in Recipe
