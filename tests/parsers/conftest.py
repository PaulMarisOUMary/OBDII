import pytest

from obdii import Command, Context, Mode, Protocol


@pytest.fixture(scope="session")
def context() -> Context:
    return Context(Command(Mode.REQUEST, 0x00), Protocol.ISO_15765_4_CAN)