import pyvisa
import time
from powerctl import PowerControl

power = PowerControl("ASRL/dev/ttyUSB1::INSTR")
power.inst.baud_rate = 115200
power.inst.timeout = 50000  # Set timeout to 5 seconds

power.inst.write('*IDN?')
print("Instrument Identity:", power.inst.read())
power.turn_output_off(channel=1)
#time.sleep(2)

# Set voltage and current
power.set_voltage(12.0, channel=1)
power.set_current(1.0, channel=1)

# Turn output on
power.inst.write('*IDN?')
print("Instrument Identity:", power.inst.read())
# Probe for shit - and wait
for x in range(0,100):
    power.turn_output_on(channel=1)
    time.sleep(10)
    power.inst.write("BEEP:WAVE 440")
    power.turn_output_off(channel=1)
    time.sleep(1)
