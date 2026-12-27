# SPDX-License-Identifier: MIT
from pathlib import Path
from types import MappingProxyType

from OwnerExpectations import bind_expectations
from PrepareWriterReopenInput import EXPECTATION_LIMIT, check_directories, read_pinned
from ReconcileWriterCharges import directory
from RunWriterParentBridge import run_parent_sequence
from WriterAdmission import AdmissionRefused, make_admission


# one owner must keep custody from input binding through independent journal retention
def run_owner_sequence(
    *,
    root,
    phase_inputs,
    phase_sha256,
    ledger_path,
    output,
    approve,
    stop_requested,
    ownership,
    observe,
    retain_terminal,
):
    if not all(map(callable, (approve, stop_requested, observe, retain_terminal))):
        raise TypeError("explicit approval, stop, observer, and terminal retention callbacks are required")

    with ownership as acquired:
        if acquired is not True:
            raise AdmissionRefused("exclusive sequence ownership was not acquired")

        output = Path(output)
        if not output.name or output.name == "..":
            raise ValueError("use a fresh local output directory")
        directory(output.parent)
        output = output.parent.resolve(strict=True) / output.name
        directory(Path(phase_inputs))
        ledger = Path(ledger_path)
        directory(ledger.parent)
        if not ledger.is_absolute() or ledger != ledger.resolve(strict=True) or not ledger.is_file():
            raise ValueError("use an existing canonical absolute owner ledger")
        check_directories(ledger)
        owner = bind_expectations(phase_inputs=phase_inputs, phase_sha256=phase_sha256, output=output)

        # approval belongs to the owner and must still hold when accounting commits
        def check_freshness(plan_sha256, role):
            if approve(plan_sha256, role) is not True:
                raise AdmissionRefused(f"owner approval is denied or unknown for {role}")
            return owner.check_freshness(plan_sha256, role)

        admit = make_admission(
            ledger_path=ledger,
            plan_sha256=owner.phase_sha256,
            output=owner.output,
            expected_for_role=owner.expected_for_role,
            stop_requested=stop_requested,
            check_freshness=check_freshness,
        )
        result = run_parent_sequence(
            owner.phase_inputs, owner.phase_sha256, owner.output, root=root, admit=admit, observe=observe
        )
        terminal = result["dispatch_journal"]
        path = owner.output / "DispatchJournal" / "SequenceCompleted.json"
        _, current = read_pinned(path, terminal["sha256"], EXPECTATION_LIMIT, "terminal dispatch journal")
        if current != terminal:
            raise ValueError("terminal dispatch journal pin differs")
        if retain_terminal(owner.phase_sha256, MappingProxyType(terminal)) is not True:
            raise AdmissionRefused("owner did not confirm independent terminal journal retention")
        return result

    raise AdmissionRefused("exclusive ownership suppressed a failed sequence")
