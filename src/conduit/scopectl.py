import os
import sys
import pyvisa
import logging
import time 
import struct 

class ScopeControl:

    def __init__(self,resource_string):
        self.rm = pyvisa.ResourceManager()
        self.res = resource_string
        try:
            self.inst = self.rm.open_resource(self.res)
        except Exception as err:
            logging.error(f"Unable to open the resquested instrument: {self.res}, returned with error: {err}")
    
    def set_single_trigger(self):
        logging.debug("Enabling SINGLE Trigger")
        self.inst.write(':SING')

    def get_screenshot(self,filepath):
        logging.debug(f"Requesting current screenshot to file: {filepath}")
        try:
            png_dat = self.inst.query_binary_values(':DISP:DATA? PNG', datatype='B', container=bytes)
            with open(filepath,'wb') as ofile:
                ofile.write(png_dat)
        except Exception as err:
            logging.error(f"Unable to extract screenshot, error: {err}")
    '''
    sav_wav: Save the current waveform captured by the scope to a WMF file locally
    Arguments:
        - filepath: Output path on instrument
            - Note: On Rigol scopes, external storage devices are mounted at D:\
    Example:
        - inst.save_wav("D:\example-capture.wmf)
    '''
    def save_wav(self,filepath):
        self.inst.write(f':SAVE:WAV {filepath}')

    '''
    sav_wav: Save the current waveform captured by the scope to a CSV file locally
    Arguments:
        - filepath: Output path on instrument
            - Note: On Rigol scopes, external storage devices are mounted at D:\
    Example:
        - inst.save_wav("D:\example-capture.csv)
    '''
    def save_csv(self,filepath):
        self.inst.write(f':SAVE:CSV {filepath}')

    '''
    channel_display: Toggle the specified channel on or off
    Arguments:
        - channel: Target channel to toggle
        - status: Status determinine whether signal is on or off
    '''
    def channel_display(self,channel,status):
        if not status:
            self.inst.write(f':CHAN{channel}:DISP 0')
        else:
            self.inst.write(f':CHAN{channel}:DISP 1')
    '''
    Arguments:
        - channels: a list strings representing channel names/numbers
        - output_path: Target directory for resulting data, if it does not exist, it will be created
    Example Usage:
        - inst.waveform_test(["1","2"],"example-captures")
    '''
    def extract_logic(self,channels,output_path:str):
        if not os.path.exists(output_path):
            os.mkdir(output_path)
        for channel in channels:
            self.inst.write(f':WAV:SOUR D{channel}')
            self.inst.write(':WAV:MODE RAW')
            self.inst.write(':WAV:FORM BYTE')
            channel_data = self.inst.query_binary_values(':WAV:DATA?',datatype='B',container=bytes)
            with open(f"{output_path}/CHANNEL_{channel}_{time.time()}.bin",'wb') as ofile:
                ofile.write(channel_data)


    '''
    Arguments:
        - channels: a list strings representing channel names/numbers
        - output_path: Target directory for resulting data, if it does not exist, it will be created
    Example Usage:
        - inst.waveform_test(["1","2"],"example-captures")
    '''
    def extract_waveform(self,channels,output_path:str):
        if not os.path.exists(output_path):
            os.mkdir(output_path)
        for channel in channels:
            self.inst.write(f':WAV:SOUR CHAN{channel}')
            self.inst.write(':WAV:MODE RAW')
            self.inst.write(':WAV:FORM BYTE')
            channel_data = self.inst.query_binary_values(':WAV:DATA?',datatype='B',container=bytes)
            with open(f"{output_path}/CHANNEL_{channel}_{time.time()}.bin",'wb') as ofile:
                ofile.write(channel_data)

    def get_channel_statistics(self,channel):
        self.inst.write(f":MEAS:SOUR CHAN{int(channel)}")

    def set_statistic_display(self,status):
        x = 0 if status == False else 1
        self.inst.write(f':MEASure:STATistic:DISPlay {x}')

    def get_stats_from_capture(self,channel):
        return

    def get_average_voltages(self,channel):
        return 

    def get_trigger_setup(self,channel):
        return

    def set_trigger_profile(self,channel):
        return 

    def set_trigger_channel(self,channel):
        return

    def set_trigger_threshold(self,voltage):
        return 

    def set_trigger_edge(self,edge):
        return

    def set_trigger_type(self,trig_type):
        return

'''
Trigger profile information

'''

def interpose_analog_captures(filepath,output_file=None):
    #  How many captures are in this directory?
    capture_files = os.listdir(filepath)
    # Open the files and read the binary data from the extracted trace
    capture_data = {}
    for file in capture_files:
        capture_data[file] = bytearray(open(f"{filepath}/{file}",'rb').read())
    # Ensure that they are all the same length
    lens = map(len,capture_data.values())
    if len(set(lens)) == 0:
        logging.error("Not all capture files are the same length! Aborting")
        sys.exit()
    # Interpose the captures, allowing them to be imported into Pulseview
    ofile_name = "interposed-capture.bin" if output_file == None else output_file
    with open(f"{filepath}/{ofile_name}",'wb') as ofile:
        for index in range(0,len(capture_data[capture_files[0]])):
            for file in capture_files:
                ofile.write(struct.pack("B",capture_data[file][index]))

def interpose_digital_captures(filepath,output_file=None):
    #  How many captures are in this directory?
    capture_files = os.listdir(filepath)
    # Open the files and read the binary data from the extracted trace
    capture_data = {}
    for file in capture_files:
        capture_data[file] = bytearray(open(f"{filepath}/{file}",'rb').read())
    # Ensure that they are all the same length
    lens = map(len,capture_data.values())
    if len(set(lens)) == 0:
        logging.error("Not all capture files are the same length! Aborting")
        sys.exit()
    # Interpose the captures, allowing them to be imported into Pulseview
    ofile_name = "interposed-capture.bin" if output_file == None else output_file
    with open(f"{filepath}/{ofile_name}",'wb') as ofile:
        for index in range(0,len(capture_data[capture_files[0]])):
            byte_val=0
            x=0
            for file in capture_files:
                print(f"Byte value for {file} at index {index}: {capture_data[file][index]}")
                byte_val |= (capture_data[file][index] << x)
                x += 1
                print(f"Current byte value {byte_val}")
            ofile.write(struct.pack("B",byte_val))
