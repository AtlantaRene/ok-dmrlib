import enum
from datetime import date, time
from typing import Union, Optional, Literal

from okdmr.dmrlib.hytera.pdu.hdap import HDAP, HyteraServiceType
from okdmr.dmrlib.hytera.pdu.radio_ip import RadioIP
from okdmr.dmrlib.utils.bytes_interface import BytesInterface


class StateType(enum.Enum):
    LocationProtocolState = 8
    RadioRegistrationServiceState = 17
    TelemetryProtocolState = 18
    DataTransmitProtocolState = 19

class DataDeliveryResultCode(enum.Enum):
    OK = 0
    FAIL = 1
    LIMITED_TIMEOUT = 4
    NO_ACK = 5
    ERROR_ACK = 6
    REPEATER_WAKEUP_FAIL = 7
    TX_INTERRUPTED = 8
    TX_DENY = 9
    INVALID_PARAMS = 10

class DataDeliveryState(HDAP):

    def __init__(
        self,
        state_type: Union[int, StateType],
        radio_ip: Union[bytes, RadioIP],
        opcode: Union[int, bytes],
        result: Union[int, bytes] = 0,  # 0 = OK, SUCCESS RESULT
        is_reliable: bool = False,
    ):
        super().__init__(is_reliable=is_reliable)
        self.state_type: StateType = StateType(
            state_type
            if isinstance(state_type, int)
            else int.from_bytes(state_type, byteorder="big")
        )
        self.opcode = (
            opcode
            if isinstance(opcode, int)
            else int.from_bytes(opcode, byteorder="big")
        )
        self.radio_ip: RadioIP = (
            radio_ip
            if isinstance(radio_ip, RadioIP)
            else RadioIP.from_bytes(radio_ip)
        )
        self.result: DataDeliveryResultCode = DataDeliveryResultCode(
            result
            if isinstance(result, int)
            else int.from_bytes(result, byteorder="big")
        )

    def get_service_type(self) -> HyteraServiceType:
        return HyteraServiceType.DDS

    def get_opcode(self) -> bytes:
        return self.opcode.value.to_bytes(length=2, byteorder="big")

    @staticmethod
    def from_bytes(
        data: bytes, endian: Literal["big", "little"] = "big"
    ) -> "DataDeliveryState":
        """
        Deserialize from bytes, if no bytes provided or data cannot be deserialized on that interface, return None
        :param data:
        :param endian:
        :return:
        """
        return DataDeliveryState(
            state_type=data[2:3],
            radio_ip=data[5:9],
            opcode=data[9:11],
            result=data[11:12]
        )

    # TO DO cleanup hardcoded values
    def as_bytes(self, endian: Literal["big", "little"] = "big") -> bytes:
        """
        Serialize to bytes
        :param endian:
        :return:
        """
        # service = HyteraServiceType.DDS.value
        reserved = byte(1)
        payload = self.radio_ip.as_bytes() + self.opcode.as_bytes(2, byteorder=endian) + self.result.as_bytes(1, byteorder=endian)
        checked = reserved + self.state_type.as_bytes(1) + len(payload).to_bytes(2, byteorder=endian) + payload
        checksum = HDAP.get_hdap_checksum(checked)
        result = checked + checksum + HDAP.MSG_END
        return result

    def __repr__(self) -> str:
        return f"[DataDeliveryState {self.state_type.name}] [Radio IP {self.radio_ip}] [OPCODE 0x{self.opcode:04X}] [Result {self.result.name}]"
