import pyvisa
import time
import sys
rm = pyvisa.ResourceManager()

# Connect to power supply 
psu = rm.open_resource('ASRL/dev/ttyUSB1::INSTR')
psu.baud_rate = 115200

# Connect to oscilloscope 
scope = rm.open_resource('TCPIP::192.168.0.105::INSTR')

# Verify connections
print(f"PSU: {psu.query('*IDN?').strip()}")
print(f"Scope: {scope.query('*IDN?').strip()}")

# Configure power supply: 3.3V, 500mA limit
psu.write('VOLT 5.0')
psu.write('CURR 0.5')

# Configure oscilloscope channel 1
scope.write(':CHAN1:DISP ON')
scope.write(':CHAN1:SCAL 0.5')       # 500mV/div
scope.write(':TIM:MAIN:SCAL 0.05')  # 50ms/div
# 
# # Configure falling edge trigger for UART start bit
scope.write(':TRIG:MODE EDGE')
scope.write(':TRIG:EDGE:SOUR CHAN1')
scope.write(':TRIG:EDGE:LEV 1.5')
scope.write(':TRIG:EDGE:SLOP NEG')
# scope.write(':TRIG:HOLD 10E-3')

# Arm the scope in single trigger mode
scope.write(':SING')
psu.write('OUTP OFF')
time.sleep(.5)
# Power on the target
psu.write('OUTP ON')
print("Target powered on, waiting for trigger...")

# Wait for the scope to trigger
while scope.query(':TRIG:STAT?').strip() != 'STOP':
    time.sleep(0.5)
print("Triggered! Reading data...")

# Take a screenshot
png_data = scope.query_binary_values(':DISP:DATA? PNG', datatype='B', container=bytes)
with open('capture_screenshot.png', 'wb') as f:
    f.write(png_data)
print(f"Screenshot saved ({len(png_data)} bytes)")

# Read waveform data
scope.write(':WAV:SOUR CHAN1')
scope.write(':WAV:MODE RAW')
scope.write(':WAV:FORM BYTE')
preamble = scope.query(':WAV:PRE?')
raw_data = scope.query_binary_values(':WAV:DATA?', datatype='B', container=bytes)
print(f"Captured {len(raw_data)} data points")

# Save waveform data
with open('capture.bin', 'wb') as f:
    f.write(raw_data)

# Save preamble for later analysis
with open('capture_preamble.txt', 'w') as f:
    f.write(preamble)

# Power off the target
psu.write('OUTP OFF')
print("Target powered off. Capture complete!")

# Clean up
psu.close()
scope.close()
rm.close()