import enum
from datetime import date, time
from typing import Union, Optional, Literal

from okdmr.dmrlib.hytera.pdu.hdap import HDAP, HyteraServiceType
from okdmr.dmrlib.hytera.pdu.radio_ip import RadioIP
from okdmr.dmrlib.utils.bytes_interface import BytesInterface


class StateType(enum.Enum):
    location_protocol_state = 8
    radio_registration_service_state = 17
    telemetry_protocol_state = 18
    data_transmit_protocol_state = 19

class DataDeliveryResultCode(enum.Enum):
    ok = 0
    fail = 1
    limited_timeout = 4
    no_ack = 5
    error_ack = 6
    repeater_wakeup_fail = 7
    tx_interrupted = 8
    tx_deny = 9
    invalid_params = 10

class DataDeliveryState(HDAP):

    def __init__(
        self,
        state_type: Union[int, StateType],
        opcode: Union[int, bytes],
        radio_ip: Union[bytes, RadioIP],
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
            if isinstance(result, int)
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
        return self.specific_service.value.to_bytes(length=2, byteorder="big")

    def get_payload(self) -> bytes:
        raise ValueError(f"LP get_payload not implemented for {self.specific_service}")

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
            opcode=data[9:11],
            radio_ip=data[5:9],
            result=data[11:12]
        )


    def as_bytes(self, endian: Literal["big", "little"] = "big") -> bytes:
        """
        Serialize to bytes
        :param endian:
        :return:
        """
        pass

    def __repr__(self) -> str:
        return f"[DDS {self.state_type.name}] [Radio IP {self.radio_ip}] [OPCODE 0x{self.opcode:04X}] [Result {self.result.name}]"
