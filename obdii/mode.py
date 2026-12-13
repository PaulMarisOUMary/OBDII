from enum import unique

from .basetypes import BaseEnum


@unique
class Mode(BaseEnum):
    NONE = ''
    """Special mode used for the REPEAT command"""

    AT = "AT"
    """Special mode to send AT commands"""

    REQUEST = 0x01
    """Request current data"""
    FREEZE_FRAME = 0x02
    """Request freeze frame data"""
    STATUS_DTC = 0x03
    """Request stored DTCs (Diagnostic Trouble Codes)"""
    CLEAR_DTC = 0x04
    """Clear/reset DTCs (Diagnostic Trouble Codes)"""
    O2_SENSOR = 0x05
    """Request oxygen sensor monitoring test results (non-CAN only)"""
    TEST_RESULTS = 0x06
    """Request on-board monitoring test results for specific monitored systems"""
    PENDING_DTC = 0x07
    """Request pending DTCs (Diagnostic Trouble Codes) detected during the current or last driving cycle"""
    CONTROL_COMPONENT = 0x08
    """Control operation of an on-board component"""
    VEHICLE_INFO = 0x09
    """Request vehicle information"""
    PERMANENT_DTC = 0x0A
    """Request permanent DTCs (Diagnostic Trouble Codes)"""
