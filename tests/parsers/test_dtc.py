import pytest

from obdii import Command, Context, Protocol
from obdii.parsers.dtc import DTC

CAN = Protocol.ISO_15765_4_CAN
NON_CAN = [
    Protocol.SAE_J1850_PWM,
    Protocol.SAE_J1850_VPW,
    Protocol.ISO_9141_2,
    Protocol.ISO_14230_4_KWP,
    Protocol.ISO_14230_4_KWP_FAST,
]


def codes(protocol, unparsed):
    context = Context(Command(0x03, ""), protocol)
    return [str(dtc) for dtc in DTC.parse(context, unparsed)]


@pytest.mark.parametrize(
    "unparsed, expected",
    [
        ([], []),
        ([0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00], []),
        ([0x01, 0x01, 0x33, 0x00, 0x00, 0x00, 0x00], ["P0133"]),
        ([0x02, 0xC1, 0x58, 0x01, 0x96, 0x00, 0x00, 0x00], ["U0158", "P0196"]),
    ],
)
def test_parse_can_with_count(unparsed, expected):
    assert codes(CAN, unparsed) == expected


def test_parse_can_payload_too_short():
    with pytest.raises(ValueError):
        codes(CAN, [0x02, 0xC1, 0x58])


@pytest.mark.parametrize("protocol", NON_CAN)
@pytest.mark.parametrize(
    "unparsed, expected",
    [
        ([], []),
        ([0x00, 0x00, 0x00, 0x00, 0x00, 0x00], []),
        ([0x01, 0x33, 0x00, 0x00, 0x00, 0x00], ["P0133"]),
        ([0xC1, 0x58, 0x01, 0x96, 0x00, 0x00], ["U0158", "P0196"]),
        (
            [0x00, 0x87, 0x01, 0x91, 0x02, 0x01, 0x03, 0x80, 0x00, 0x00, 0x00, 0x00],
            ["P0087", "P0191", "P0201", "P0380"],
        ),
    ],
)
def test_parse_without_count(protocol, unparsed, expected):
    assert codes(protocol, unparsed) == expected