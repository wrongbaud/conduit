import os
import sys
import pyvisa
import logging
import time 
import struct 

class PowerControl:

    def __init__(self,resource_string):
        self.rm = pyvisa.ResourceManager()
        self.res = resource_string
        try:
            self.inst = self.rm.open_resource(self.res)
        except Exception as err:
            logging.error(f"Unable to open the resquested instrument: {self.res}, returned with error: {err}")

    def set_voltage(self, voltage, channel=1):
        self.inst.write(f'VOLT {voltage}, (@{channel})')    
        
    def set_current(self, current, channel=1):
        self.inst.write(f'CURR {current}, (@{channel})')    

    def get_current(self, channel=1):
        return self.inst.query(f'CURR? (@{channel})')
    
    def get_voltage(self, channel=1):
        return self.inst.query(f'VOLT? (@{channel})')
        
    def turn_output_off(self, channel=1):
        self.inst.write(f'OUTP OFF')      
        
    def turn_output_on(self, channel=1):
        self.inst.write(f'OUTP ON')

    def measure_current(self, channel=1):
        return self.inst.query(f'MEAS:CURR? (@{channel})')
    
    def measure_voltage(self, channel=1):
        return self.inst.query(f'MEAS:VOLT? (@{channel})')
    
