import argparse
import json
import re
import time
from calendar import timegm
from pathlib import Path

from RepairTickets import Publish, Read

UNKNOWN = "unknown"
LEVELS = {"gpt-6.1-terra": 1, "gpt-6.1-sol": 2, "gpt-6.2-sol": 2, "claude-opus-5-5": 3, "claude-opus-5-6": 3}
NAMES = {0: "0 deterministic", 1: "1 lightweight", 2: "2 strong", 3: "3 highest reasoning", UNKNOWN: "unknown level"}
TOKENS = ("input", "cached", "output", "total")
HEADER = (rb"OpenAI Codex v[^\r\n]*\r?\n-+\r?\nworkdir: [^\r\n]*\r?\nmodel: (?P<model>\S+)\r?\n"
          rb"provider: (?P<provider>\S+)\r?\n(?:(?!-+\r?\n)[^\r\n]*\r?\n)*?reasoning effort: (?P<effort>\S+)\r?\n")
MARKER = rb"repair provider \S+ \S+ requested (?P<requested>\S+)\r?\n"
FIRST = re.compile(rb"(?:" + MARKER + rb")?" + HEADER)
SWITCH = re.compile(rb"(?m)^" + MARKER + HEADER)
COMPAT = re.compile(
    rb"(?m)^" + MARKER + rb"OpenAI Codex vcompat-jsonl\r?\n--------\r?\nworkdir: withheld\r?\n"
    rb"model: unknown(?:-fallback)?\r?\nprovider: unknown\r?\nreasoning effort: unknown\r?\n--------\r?\n"
)
REFUSED = re.compile(rb"usage limit|rate.limit|quota|out of credits|too many requests|capacity|unavailable|429|5.hour limit", re.I)
START = re.compile(r"(?m)^(\S+Z) (?:([0-9a-f]{24}) (?:attempt (\d+) (?:failed: (.*)|(\S+) recipes=\S*)|(accepted) [0-9a-f]{40}.*))$")


def Cost(model, tokens, prices):
    if model in (UNKNOWN, "unknown-fallback"):
        return UNKNOWN
    rate = ((prices or {}).get("models") or {}).get(model)
    if not rate or any(tokens[name] == UNKNOWN for name in ("input", "cached", "output")):
        return UNKNOWN
    return ((tokens["input"] - tokens["cached"]) * rate["input"] + tokens["cached"] * rate["cached"]
            + tokens["output"] * rate["output"]) / 1_000_000


def Calls(raw, prices=None):
    if COMPAT.match(raw):
        return StructuredCalls(COMPAT.sub(b"", raw), prices)
    first_line = raw.split(b"\n", 1)[0]
    if Event(first_line).get("type") == "repair.attempt.started":
        return StructuredCalls(raw, prices)
    return LegacyCalls(raw, prices)


def Event(line):
    if not line.startswith(b"{"):
        return {}
    try:
        event = json.loads(line)
    except (ValueError, RecursionError):
        return {}
    return event if isinstance(event, dict) else {}


def StructuredTokens(usage):
    tokens = dict.fromkeys(TOKENS, UNKNOWN)
    if isinstance(usage, dict):
        for name, field in (("input", "input_tokens"), ("cached", "cached_input_tokens"), ("output", "output_tokens")):
            value = usage.get(field)
            if type(value) is int and 0 <= value <= 2**63 - 1:
                tokens[name] = value
    inputs, cached, outputs = (tokens[name] for name in ("input", "cached", "output"))
    if cached != UNKNOWN and (inputs == UNKNOWN or cached > inputs):
        tokens["cached"] = UNKNOWN
    if inputs != UNKNOWN and outputs != UNKNOWN:
        tokens["total"] = inputs + outputs
    return tokens


def StructuredCalls(raw, prices):
    lines = iter(raw.splitlines())
    start = Event(next(lines, b""))
    calls = []
    previous = None
    selected_fields = ("requested_model", "selected_model", "selected_effort")
    while start.get("type") == "repair.attempt.started":
        attempt = start.get("attempt")
        if type(attempt) is not int or attempt != (1 if previous is None else 2):
            return UNKNOWN
        if any(not isinstance(start.get(name), str) or not start[name] for name in selected_fields):
            return UNKNOWN
        if previous is not None and start["requested_model"] != calls[0]["requested_model"]:
            return UNKNOWN

        finish, completions = {}, []
        for line in lines:
            event = Event(line)
            kind = event.get("type")
            if kind == "repair.attempt.finished" and type(event.get("attempt")) is int and event["attempt"] == attempt:
                finish = event
                break
            if kind == "repair.attempt.started" or kind == "repair.attempt.finished":
                break
            if kind == "turn.completed":
                completions.append(event.get("usage"))

        observed = {}
        for name in ("model", "provider", "effort"):
            value = start.get(f"observed_{name}")
            observed[name] = value if isinstance(value, str) and value else UNKNOWN
        model = observed["model"]
        tokens = StructuredTokens(completions[0] if len(completions) == 1 else None)
        calls.append(dict(**observed, **{name: start[name] for name in selected_fields}, level=LEVELS.get(model, UNKNOWN),
                          tokens=tokens, cost=Cost(model, tokens, prices)))
        if not finish or not isinstance(finish.get("outcome"), str) or not finish["outcome"]:
            return UNKNOWN
        if finish.get("outcome") != "provider unavailable" or attempt == 2:
            break
        line = next(lines, b"")
        if line == b"provider switch refused: previous worktree has edits":
            break
        previous, start = attempt, Event(line)
        if start.get("type") != "repair.attempt.started":
            return UNKNOWN
    return calls or UNKNOWN


# an agent can print older logs, so a second call counts only after a refusal by the first provider
def LegacyCalls(raw, prices):
    first = FIRST.match(raw)
    if not first:
        return UNKNOWN
    found = [first]
    for switch in SWITCH.finditer(raw, first.end()):
        if switch["model"] != first["model"] and switch["requested"] == first["requested"] and REFUSED.search(
                raw[max(first.end(), switch.start() - 4096):switch.start()]):
            found.append(switch)
            break
    calls = []
    for index, header in enumerate(found):
        section = raw[header.end():found[index + 1].start() if index + 1 < len(found) else len(raw)]
        tokens = dict.fromkeys(TOKENS, UNKNOWN)
        if printed := re.findall(rb"(?m)^tokens used\r?\n([\d,]+)\r?$", section):
            tokens["total"] = int(printed[-1].replace(b",", b""))
        for line in re.findall(rb'(?m)^\{"type": ?"turn\.completed".*\}\r?$', section)[-1:]:
            try:
                usage = json.loads(line)["usage"]
                for name, field in (("input", "input_tokens"), ("cached", "cached_input_tokens"), ("output", "output_tokens")):
                    if type(usage.get(field)) is int:
                        tokens[name] = usage[field]
            except (ValueError, KeyError, AttributeError, TypeError):
                pass
        model = header["model"].decode(errors="replace")
        calls.append(dict(provider=header["provider"].decode(errors="replace"), model=model,
                          effort=header["effort"].decode(errors="replace"), level=LEVELS.get(model, UNKNOWN),
                          tokens=tokens, cost=Cost(model, tokens, prices)))
    return calls


class Run:
    def __init__(self, repairs, ticket, attempt, model, log, prices):
        self.repairs, self.log, self.prices, self.path, self.record = repairs, log, prices, None, None
        self.fields = dict(task=ticket["id"], gap=ticket.get("gap", {}).get("job"), attempt=attempt,
                           requested_model=model, level=LEVELS.get(model, UNKNOWN))

    def Write(self):
        try:
            Publish(self.path, self.record)
        except (OSError, ValueError, TypeError) as error:
            print(f"usage record not written: {type(error).__name__}", flush=True)

    def Start(self):
        folder, task = self.repairs / "Usage", self.fields["task"]
        try:
            number = max((int(path.stem.rsplit("-", 1)[1]) for path in folder.glob(f"{task}-*.json")), default=0) + 1
        except (OSError, ValueError) as error:
            print(f"usage record not started: {type(error).__name__}", flush=True)
            return
        self.path = folder / f"{task}-{number}.json"
        self.record = dict(self.fields, retries=number - 1, started=time.time(), elapsed_seconds=UNKNOWN,
                           outcome="unfinished", calls=UNKNOWN)
        self.Write()

    def Stop(self, outcome):
        if self.record is not None:
            self.record.update(elapsed_seconds=round(time.time() - self.record["started"], 1), outcome=outcome)

    def Verify(self):
        if self.record is not None:
            self.record["outcome"] = "verified"

    def Finish(self):
        if self.record is None:
            return
        try:
            self.record["calls"] = Calls(self.log.read_bytes(), self.prices)
        except (OSError, ValueError, TypeError, KeyError):
            pass
        self.Write()


# a killed dispatcher leaves runs without an outcome; their logs survive until the attempt is repeated
def Recover(repairs, prices):
    for path in (repairs / "Usage").glob("*.json"):
        try:
            record = Read(path)
            if record["outcome"] != "unfinished" or record.get("recovered"):
                continue
            folder = repairs / "Attempts" / record["task"]
            log, verified = folder / f"{record['attempt']}.log", folder / "Verified.json"
            if log.is_file() and log.stat().st_mtime >= record["started"] - 1:
                record["calls"] = Calls(log.read_bytes(), prices)
            if (verified.is_file() and verified.stat().st_mtime >= record["started"]
                    and Read(verified)["attempt"] == record["attempt"]):
                record["outcome"] = "verified"
            Publish(path, dict(record, recovered=True))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"usage record not recovered: {type(error).__name__}", flush=True)


def Past(repairs, records):
    log = repairs / "Dispatch.log"
    if not log.is_file():
        return []
    runs, latest = [], {}
    for when, task, attempt, failure, model, accepted in START.findall(log.read_text(encoding="utf-8", errors="replace")):
        if model:
            latest[task] = dict(task=task, attempt=int(attempt), started=timegm(time.strptime(when, "%Y-%m-%dT%H:%M:%SZ")),
                                level=LEVELS.get(model, UNKNOWN), outcome=UNKNOWN, calls=UNKNOWN, elapsed_seconds=UNKNOWN)
            runs.append(latest[task])
        elif task in latest and latest[task]["outcome"] == UNKNOWN:
            latest[task]["outcome"] = ("verified" if accepted else "timeout" if "'research runner' timed out" in failure
                                       else "agent_failed" if failure.startswith("agent exited") else "rejected")
    for record in sorted(records, key=lambda row: row["started"]):
        match = next((run for run in reversed(runs) if run["task"] == record["task"]
                      and run["attempt"] == record["attempt"] and run["started"] <= record["started"] + 1), None)
        if match:
            runs.remove(match)
    last, count = {}, {}
    for run in runs:
        key = run["task"], run["attempt"]
        last[key], count[key] = run, count.get(key, 0) + 1
    result = []
    for run in runs:
        key = run["task"], run["attempt"]
        path = repairs / "Attempts" / run["task"] / f"{run['attempt']}.log"
        if not path.is_file():
            continue
        stat = path.stat()
        if last[key] is run and not any((row["task"], row["attempt"]) == key for row in records):
            if stat.st_mtime < run["started"]:
                continue
            run["calls"] = Calls(path.read_bytes())
            if count[key] == 1:
                # some platforms report no creation time
                created = getattr(stat, "st_birthtime", None)
                if created is not None:
                    run["elapsed_seconds"] = max(0, stat.st_mtime - created)
        result.append(run)
    return result


def Total(values, digits=0):
    known = [value for value in values if value != UNKNOWN]
    if len(known) == len(values):
        return f"{sum(known):,.{digits}f}"
    return f"{sum(known):,.{digits}f} + {len(values) - len(known)} unknown" if known else UNKNOWN


def Summary(outputs, gap_report, prices):
    runs, old = [], 0
    for repairs in outputs:
        records = [Read(path) for path in sorted((repairs / "Usage").glob("*.json"))]
        past = Past(repairs, records)
        old += len(past)
        runs += records + past
    rows = [("level", "runs", "verified", "rejected", "unfinished", "other", "calls", *TOKENS, "cost", "hours")]
    done = Read(gap_report)["discovery"]["verified_results"] if gap_report else UNKNOWN
    rows.append((NAMES[0], UNKNOWN, str(done), *(UNKNOWN,) * 3, *("0",) * 6, UNKNOWN))
    for level in (1, 2, 3, UNKNOWN):
        mine = [run for run in runs
                if (run["level"] if run["calls"] == UNKNOWN else run["calls"][-1]["level"]) == level]
        calls = [call for run in runs if run["calls"] != UNKNOWN for call in run["calls"] if call["level"] == level]
        lost = [UNKNOWN] * sum(run["calls"] == UNKNOWN for run in mine)
        if level == UNKNOWN and not mine and not calls:
            continue
        outcomes = [run["outcome"] for run in mine]
        named = [outcomes.count(name) for name in ("verified", "rejected", "unfinished")]
        costs = [Cost(call["model"], call["tokens"], prices) for call in calls]
        rows.append((NAMES[level], str(len(mine)), *map(str, named), str(len(mine) - sum(named)),
                     Total([1] * len(calls) + lost), *(Total([call["tokens"][name] for call in calls] + lost) for name in TOKENS),
                     Total(costs + lost, 4),
                     Total([run["elapsed_seconds"] if run["elapsed_seconds"] == UNKNOWN else run["elapsed_seconds"] / 3600
                            for run in mine], 1)))
    widths = [max(len(row[column]) for row in rows) for column in range(len(rows[0]))]
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())
    print(f"\n{len(runs) - old} recorded runs, {old} runs without a record recovered from logs. Cost currency: "
          f"{(prices or {}).get('currency', UNKNOWN)}. \"unknown\" means not reported and is never estimated.")


def Main():
    parser = argparse.ArgumentParser(description="Print verified outcomes, calls, tokens and cost for each executor level")
    parser.add_argument("--repairs", required=True, type=Path, nargs="+", help="Repairs folders to add up")
    parser.add_argument("--gap-report", type=Path, help="GapProgress.json, for the deterministic level")
    parser.add_argument("--prices", type=Path, help="price file; without it, unpriced runs stay unknown")
    args = parser.parse_args()
    Summary([path.resolve(strict=True) for path in args.repairs], args.gap_report,
            json.loads(args.prices.read_bytes()) if args.prices else None)


if __name__ == "__main__":
    Main()
