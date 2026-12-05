class DesktopCaseRejected(ValueError):
    def __init__(self, message, *, stage=None, details=None):
        super().__init__(message)
        self.stage = stage
        self.details = details
