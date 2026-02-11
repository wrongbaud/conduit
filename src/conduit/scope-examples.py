import pyvisa
import time
from scopectl import ScopeControl,interpose_digital_captures
scope = ScopeControl("TCPIP::192.168.0.103::INSTR")
scope.extract_waveform(["1"],f"huawai_uart-analog")
scope.get_screenshot("huawei_uart.png")
