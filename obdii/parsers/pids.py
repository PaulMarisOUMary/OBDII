from typing import Any, Dict, Iterable, List, Tuple, Union

from ..response import Context


class SupportedPIDS:
    """
    Parse supported PIDs from the response data.

    Each bit in the 4 byte (32 bit) response represents support for one PID, starting from the Base PID.
    A bit set to 1 indicates the PID is supported, 0 means it is not.
    Bits are read from most-significant to least-significant.

    Example
    -------
    .. code-block:: python3

        unparsed = [190, 31, 168, 19]
        # 190       31        168       19
        # B    E    1    F    A    8    1    3
        # 1011 1110 0001 1111 1010 1000 0001 0011

        supported_pids = SupportedPIDS(0x01)
        result = supported_pids(context, unparsed)

        >>> result
        [0x01, 0x03, 0x04, 0x05, 0x06, 0x07, 0x0C, 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x13, 0x15, 0x1C, 0x1F, 0x20]
    """

    def __init__(self, base_pid: int) -> None:
        """
        Initialize SupportedPIDS with a given base PID.

        Parameters
        ----------
        base_pid: :class:`int`
            The base PID from which the support bits start.
        """
        self.base_pid = base_pid

    def __call__(self, context: Context, unparsed: List[int]) -> List[int]:
        """
        Parse supported PIDs from the response data.

        Parameters
        ----------
        context: Context
            The context of the query the response belongs to. Not used by this parser.
        unparsed: List[int]
            The 4 response data bytes.

        Returns
        -------
        List[int]
            List of supported PIDs.
        """
        if not unparsed:
            raise ValueError("Invalid unparsed: must contain at least one value.")

        binary_string = ''.join(f"{byte:08b}" for byte in unparsed)

        supported_pids = [
            self.base_pid + i for i, bit in enumerate(binary_string) if bit == '1'
        ]

        return supported_pids


class EnumeratedPIDS:
    """
    Map the response data bytes to enumerated values.

    Example
    -------
    .. code-block:: python3

        unparsed = [0, 0]

        fuel_system_status = EnumeratedPIDS(
            {
                0: "The motor is off",
                1: "Open loop due to insufficient engine temperature",
                2: "Closed loop, using oxygen sensor feedback to determine fuel mix",
                4: "Open loop due to engine load OR fuel cut due to deceleration",
                8: "Open loop due to system failure",
                16: "Closed loop, using at least one oxygen sensor but there is a fault in the feedback system",
            }
        )
        result = fuel_system_status(context, unparsed)

        >>> result
        [(0, "The motor is off"), (0, "The motor is off")]
    """

    def __init__(self, mapping: Dict[Union[int, Iterable[int]], Any]) -> None:
        """
        Initialize EnumeratedPIDS with a mapping dictionary.

        Parameters
        ----------
        mapping: Dict[Union[:class:`int`, Iterable[:class:`int`]], Any]
            A dictionary mapping byte values to their corresponding enumerated meanings.
        """
        self.mapping = self._extend_mapping(mapping)

    def _extend_mapping(
        self, mapping: Dict[Union[int, Iterable[int]], Any]
    ) -> Dict[int, Any]:
        extended = {}

        for key, value in mapping.items():
            if isinstance(key, int):
                extended[key] = value
            else:
                for k in key:
                    extended[k] = value

        return extended

    def __call__(self, context: Context, unparsed: List[int]) -> List[Tuple[int, Any]]:
        """
        Map the response data bytes to enumerated values.

        Parameters
        ----------
        context: Context
            The context of the query the response belongs to. Not used by this parser.
        unparsed: List[int]
            The response data bytes to map.

        Returns
        -------
        List[Tuple[int, Any]]
            List of tuples containing the byte value and its corresponding enumerated meaning.
        """
        if not unparsed:
            raise ValueError("Invalid unparsed: must contain at least one value.")

        return [(byte, self.mapping.get(byte, None)) for byte in unparsed]
