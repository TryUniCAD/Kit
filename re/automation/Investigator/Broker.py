from Investigator.Actions import validate
from Investigator.Privacy import check_public


class Broker:
    def __init__(self, sources, evidence, native, verification):
        self.sources, self.evidence, self.native, self.verification = sources, evidence, native, verification

    def execute(self, decision):
        validate(decision)
        action = decision["action"]
        name, args = action["tool"], action["arguments"]
        methods = {
            "overview": self.evidence.overview, "search_source": self.sources.search,
            "read_source": self.sources.read, "failure_groups": self.evidence.failures,
            "stream_inventory": self.evidence.inventory, "correlate": self.evidence.correlate,
            "native_recipes": self.native.recipes, "capture": self.native.start,
            "capture_status": self.native.status, "wait_capture": self.native.wait,
            "resume_capture": self.native.resume,
            "stage_edit": self.sources.edit, "create_note": self.sources.create_note,
            "verify": self.verification.verify, "publish": self.verification.publish,
        }
        if name == "stop":
            return check_public({"status": "stopped", **args})
        if name == "loader_capability":
            return {"status": "capability_unavailable", "capability": "rea_loader_analysis",
                    "reason": "no configured loader provider; correlation cannot confirm format rules"}
        return check_public(methods[name](**args))
