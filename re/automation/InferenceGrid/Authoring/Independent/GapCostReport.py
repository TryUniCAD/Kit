# SPDX-License-Identifier: MIT
"""Reconcile gap budget reservations with Windows repair attempts, without writing the store."""

import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from decimal import Decimal

PROFILES = {"gpt-6.1-terra": "high", "gpt-6.2-sol": "medium"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def price(model, tokens, rates):
    values = [tokens.get(k) for k in ("input", "cached", "output")]
    if model not in rates or any(type(x) != int or x < 0 for x in values):
        return None
    i, c, o = values
    if c > i:
        return None
    a, b, d = (Decimal(str(rates[model][k])) for k in ("input", "cached", "output"))
    short = Decimal((i - c) * a + c * b + o * d) / 1000000
    long = Decimal(2 * ((i - c) * a + c * b) + Decimal("1.5") * o * d) / 1000000
    return str(short), str(long) if i > 272000 else None


def events(raw, r, rates):
    calls = r["calls"]
    check(type(calls) == list and len(calls) in (1, 2) and r["outcome"] != "unfinished", "incomplete usage")
    rows = []
    active = None
    usage = None
    previous = None
    check(raw.endswith(b"\n"), "partial log")
    lines = raw.splitlines()
    for pos, line in enumerate(lines):
        if not line.startswith(b"{"):
            continue
        event = json.loads(line)
        kind = event["type"]
        if kind == "repair.attempt.started":
            n = len(rows) + 1
            check(
                active is None
                and n <= len(calls)
                and type(event["attempt"]) is int
                and event["attempt"] == n
                and event["requested_model"] == r["requested_model"],
                "attempt mismatch",
            )
            model = event["selected_model"]
            check(
                model in PROFILES
                and (n == 1 or (model != rows[0]["selected"] and previous == "provider unavailable")),
                "invalid model switch",
            )
            requested = r["requested_model"]
            chosen = "gpt-6.2-sol" if requested == "gpt-6.1-sol" else requested
            effort = PROFILES[model]
            check(
                (n != 1 or model == chosen)
                and event["selected_effort"] == effort
                and event["observed_model"] is None,
                "unverified model",
            )
            label = "unknown" if n == 1 else "unknown-fallback"
            expected = [
                f"repair provider {model} {effort} requested {requested}",
                "OpenAI Codex vcompat-jsonl",
                "--------",
                "workdir: withheld",
                f"model: {label}",
                "provider: unknown",
                "reasoning effort: unknown",
                "--------",
            ]
            check(pos >= 8 and lines[pos - 8 : pos] == [x.encode() for x in expected], "header mismatch")
            call = calls[n - 1]
            if "selected_model" in call:
                check(
                    call["model"] == "unknown"
                    and call["selected_model"] == model
                    and call["selected_effort"] == effort
                    and call["requested_model"] == requested,
                    "usage selection mismatch",
                )
            else:
                check(call["model"] == label, "legacy model mismatch")
            active = event
            usage = None
        elif kind == "turn.completed":
            check(active and usage is None, "unbound completion")
            usage = event["usage"]
            check(isinstance(usage, dict), "invalid usage")
        elif kind == "repair.attempt.finished":
            check(
                active and type(event["attempt"]) is int and active["attempt"] == event["attempt"],
                "unbound finish",
            )
            t = calls[len(rows)]["tokens"]
            for key, field in zip(
                ("input", "cached", "output"), ("input_tokens", "cached_input_tokens", "output_tokens")
            ):
                value = (usage or {}).get(field, "unknown")
                check(
                    t[key] == value
                    and type(t[key]) is type(value)
                    and (value == "unknown" or type(value) is int and value >= 0),
                    "token disagreement",
                )
            previous = event["outcome"]
            estimates = price(model, t, rates)
            rows.append(
                dict(
                    selected=model,
                    observed=active.get("observed_model"),
                    effort=active["selected_effort"],
                    outcome=previous,
                    tokens=t,
                    reference_usd=estimates[0] if estimates and estimates[1] is None else None,
                    reference_short_context_usd=estimates[0] if estimates else None,
                    reference_possible_long_context_usd=estimates[1] if estimates else None,
                    actual_usd=None,
                )
            )
            active = None
        else:
            raise ValueError("unknown event")
    check(
        active is None and len(rows) == len(calls) == len(re.findall(rb"(?m)^repair provider ", raw)),
        "ambiguous log",
    )
    return rows


def snapshot(root, rates):
    budget = root / "GapRepairBudget.json"

    def read_budget():
        return budget.read_bytes() if budget.exists() else b"[]"

    check(budget.resolve() == budget, "redirected budget")
    raw = read_budget()
    charges = json.loads(raw)
    check(isinstance(charges, list), "invalid budget")

    def timestamp(value):
        return type(value) in (float, int) and math.isfinite(value) and value >= 0

    check(
        all(timestamp(c["started"]) and re.fullmatch("gap-[a-f0-9]{64}", c["job"]) for c in charges),
        "invalid reservation",
    )

    def paths():
        return sorted((root / "gap-repairs").glob("*/Repairs/Usage/*.json"))

    check(
        (root / "gap-repairs").is_dir() and (root / "gap-repairs").resolve() == root / "gap-repairs",
        "missing or redirected repair store",
    )

    def logs():
        return set((root / "gap-repairs").glob("*/Repairs/Attempts/*/*.log"))

    originals = logs()
    linked = {}
    roster = paths()
    records = []
    documents = {}
    for f in roster:
        check(f.resolve() == f, "redirected record")
        data = documents[f] = f.read_bytes()
        r = json.loads(data)
        job, task, n = r["gap"], r["task"], r["attempt"]
        check(
            re.fullmatch("gap-[a-f0-9]{64}", job)
            and job[:24] == f.parents[2].name
            and re.fullmatch("[a-f0-9]{24}", task)
            and type(n) == int
            and n > 0
            and f.name == f"{task}-{r['retries'] + 1}.json",
            "invalid usage identity",
        )
        check(timestamp(r["started"]) and type(r["retries"]) is int and r["retries"] >= 0, "invalid record")
        row = dict(
            job=job,
            task=task,
            attempt=n,
            started=r["started"],
            outcome=r["outcome"],
            usage_sha256=sha(data),
            actual_usd=None,
        )
        records.append(row)
        log = f.parents[1] / "Attempts" / task / f"{n}.log"
        linked.setdefault(log, []).append(row)
        try:
            check(
                log.resolve() == log
                and timestamp(r["elapsed_seconds"])
                and r["started"] - 1 <= log.stat().st_mtime <= r["started"] + r["elapsed_seconds"] + 1,
                "stale or unfinished",
            )
            folder = root / "gap-attempts"
            bindings = [folder / key / "repair-ticket.json" for key in (job, job[:24]) if (folder / key).exists()]
            check(len(bindings) == 1 and bindings[0].resolve() == bindings[0], "ambiguous binding")
            binding_data = bindings[0].read_bytes()
            binding = json.loads(binding_data)
            recipe = binding["recipe"]
            check(
                re.fullmatch("[a-zA-Z0-9_-]+", recipe)
                and binding["output"] == str(f.parents[2])
                and binding["id"] == task,
                "wrong ticket",
            )
            ticket_path = f.parents[1] / recipe / "Ticket.json"
            check(ticket_path.resolve() == ticket_path, "redirected ticket")
            ticket_data = ticket_path.read_bytes()
            ticket = json.loads(ticket_data)
            check(
                sha(ticket_data) == binding["ticket_sha256"]
                and ticket["gap"]["job"] == job
                and ticket["id"] == task
                and ticket["recipe"] == recipe,
                "ticket mismatch",
            )
            row.update(recipe=recipe, gap=ticket["gap"]["id"], ticket_sha256=sha(ticket_data))
            content = log.read_bytes()
            row["log_sha256"] = sha(content)
            calls = events(content, r, rates)

            documents.update({log: content, bindings[0]: binding_data, ticket_path: ticket_data})
            row["calls"] = calls
        except (OSError, ValueError, TypeError, KeyError, IndexError):
            row["hold"] = "missing, ambiguous or changing attempt evidence"
    orphaned = sorted(str(log.relative_to(root)) for log in originals - linked.keys())
    ambiguous_jobs = {log.parents[3].name.casefold() for log in originals - linked.keys()}
    for siblings in linked.values():
        if len(siblings) > 1:
            for r in siblings:
                r["hold"] = "attempt number reused, unique log attribution unavailable"
                r.pop("calls", None)
    check(all(file.read_bytes() == content for file, content in documents.items()), "evidence changed")
    check(read_budget() == raw and paths() == roster and logs() == originals, "snapshot changed")
    for i, c in enumerate(charges):
        end = charges[i + 1]["started"] if i + 1 < len(charges) else float("inf")
        check(c["started"] < end, "nonmonotonic budget")
        matches = [r for r in records if r["job"] == c["job"] and c["started"] <= r["started"] < end]
        pins = c.get("usage_sha256")
        if "usage_sha256" in c:
            check(
                isinstance(pins, list) and all(re.fullmatch("[a-f0-9]{64}", pin) for pin in pins),
                "invalid usage pins",
            )
            matches = [r for r in records if r["job"] == c["job"] and r["usage_sha256"] in pins]
            c["binding"] = "digest"
        else:
            c["binding"] = "legacy time window"
        c["usage"] = [r["usage_sha256"] for r in matches]
        if pins is not None and sorted(c["usage"]) != sorted(pins):
            c["hold"] = "settled usage changed"
        if pins is None and sum(x["job"] == c["job"] for x in charges) > 1:
            c["hold"] = "legacy repeated reservation"

        check(
            type(c["reserved"]) == int
            and c["reserved"] == 2
            and (c["calls"] is None or type(c["calls"]) == int and c["calls"] >= 0),
            "bad reservation",
        )
        if (
            "hold" in c
            or c["job"][:24].casefold() in ambiguous_jobs
            or c["calls"] is None
            or c["calls"] > c["reserved"]
            or any("hold" in r for r in matches)
            or sum(len(r.get("calls", [])) for r in matches) != c["calls"]
        ):
            c["hold"] = "reservation or count unresolved"
            for record in matches:
                record["hold"] = "reservation or count unresolved"
        c["conservative_calls"] = max(c["reserved"], c["calls"] or 0) if "hold" in c else c["calls"]
    matched = [s for c in charges for s in c["usage"]]
    for c in charges:
        if any(matched.count(pin) != 1 for pin in c["usage"]):
            c["hold"] = "reused usage"
            c["conservative_calls"] = max(c["reserved"], c["calls"] or 0)
    for r in records:
        if matched.count(r["usage_sha256"]) != 1:
            r["hold"] = "no unique reservation"
        if "hold" in r:
            for call in r.get("calls", []):
                call["reference_usd"] = None
                call["reference_short_context_usd"] = None
                call["reference_possible_long_context_usd"] = None
    status = (
        "review"
        if orphaned or any("hold" in x for x in records + charges)
        else "observed"
        if records
        else "no usage"
    )
    return dict(
        status=status,
        unmatched_logs=orphaned,
        reservations=charges,
        records=records,
        budget_sha256=sha(raw),
        actual_usd=None,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument(
        "--prices", type=Path, help="Optional standard text reference rates in USD per million tokens"
    )
    args = parser.parse_args()
    try:
        raw = args.prices.read_bytes() if args.prices else None
        rates = json.loads(raw)["models"] if raw else {}
        check(isinstance(rates, dict) and (not args.prices or rates), "missing reference rates")
        for rate in rates.values():
            for key in ("input", "cached", "output"):
                v = rate[key]
                check(type(v) in (int, float) and math.isfinite(v) and v >= 0, "invalid rate")
        report = snapshot(args.store.resolve(strict=True), rates)
        report.update(
            prices_sha256=sha(raw) if raw else None,
            basis="Selected model text rates only. Cumulative usage cannot identify long-context requests. Actual billing unknown.",
        )
        print(json.dumps(report, indent=2, allow_nan=False))
        return 2 if report["status"] == "review" else 0
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        OverflowError,
        RecursionError,
    ) as exc:
        print(json.dumps(dict(status="unavailable", error=type(exc).__name__)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
