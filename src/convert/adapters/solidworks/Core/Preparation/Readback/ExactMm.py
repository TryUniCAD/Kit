from math import isfinite as IsFinite

from convert.adapters.solidworks.Core.Preparation.Readback.FindColdMm import (
    FindColdMm,
)


# the displayed millimetres may not multiply back to the original metre word
def ExactMm(Native: object, Display: float) -> float:
    if (
        type(Native) is not float
        or not IsFinite(Native)
        or (Native / 0.001).hex() != Display.hex()
    ):
        raise ValueError("SOLIDWORKS metre value disagrees with its public length")

    # signed zero must survive so words compare by their exact hexadecimal form
    return FindColdMm(
        Display,
        lambda LengthValue: (LengthValue * 0.001).hex() == Native.hex(),
    )


# sketch parameters without a stored metre word derive it by dividing the public size
def SketchMm(Native: object, Display: float) -> float:
    if (
        type(Native) is float
        and IsFinite(Display)
        and (Display / 1000.0).hex() == Native.hex()
    ):
        return Display
    return ExactMm(Native, Display)
