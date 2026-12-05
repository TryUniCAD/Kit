import math


def confirmed_lifetime(observation):
    life = observation["process_lifetime"]
    pid = life["pid"]
    started, attached, ended = (life[key] for key in ("started", "attached", "ended"))
    if (
        life.get("exit_observed") is not True or life.get("forced_stop") is not True
        or type(pid) is not int or pid < 1 or pid != observation["pid"]
        or type(life.get("exit_code")) is not int
        or not all(type(value) in (float, int) and math.isfinite(value) for value in (started, attached, ended))
        or not started <= attached <= ended or started == ended
    ):
        raise ValueError("native verification process exit was not confirmed")
    return life


class OwnedDesktopProcesses:
    def __init__(self):
        self.by_pid = {}
        self.by_nonce = {}

    def register(self, phase, group, observation):
        life = confirmed_lifetime(observation)
        pid, nonce = life["pid"], observation["nonce"]
        if not isinstance(nonce, str) or not nonce:
            raise ValueError("native verification session identity was missing")
        identity = phase, group, life
        if nonce in self.by_nonce:
            if self.by_nonce[nonce] != identity:
                raise ValueError("native verification session identity was reused")
            return life
        for earlier in self.by_pid.get(pid, ()):
            if not (life["ended"] < earlier["started"] or earlier["ended"] < life["started"]):
                raise ValueError("native verification process lifetimes overlap on a reused PID")
        self.by_nonce[nonce] = identity
        self.by_pid.setdefault(pid, []).append(life)
        return life
