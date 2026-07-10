from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import MalteseBaseHandler


class MalteseNumberHandler(MalteseBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    Uses 'virgola' as the spoken decimal separator; decimal digits are
    read individually. Both "2,5" and "2.5" verbalize correctly (the old
    handler turned dot-decimals like "2.5" into "żero").

    Examples:
    - 1234    -> elf u mitejn u erbgħa u tletin
    - 2,5     -> tnejn virgola ħamsa
    - 2.5     -> tnejn virgola ħamsa
    - 3,14159 -> tlieta virgola wieħed erbgħa wieħed ħamsa disgħa
    - 0       -> żero
    - 1.000   -> elf
    """
