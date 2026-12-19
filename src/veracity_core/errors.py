class RequirementNotRatified(Exception):
    """Draft or retired requirements cannot be assessed for certification (brief 6.3, 13.2)."""


class ExternalFactWithoutCapture(Exception):
    """Every external fact must reference a CaptureRecord (brief 2.3)."""


class InvalidRequirement(ValueError):
    pass


class InvalidInput(ValueError):
    pass
