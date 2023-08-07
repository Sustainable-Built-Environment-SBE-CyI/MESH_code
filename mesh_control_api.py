#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Apr  1 13:38:24 2023

File name: mesh_control_api

@author: aascontrol
"""
#from pymodbus.client import ModbusSerialClient
from pymodbus3.client.sync import ModbusSerialClient


NONE = 0
OPEN = 1 
CLOSE = 2
MIN = 3
MID = 4
MAX = 5



class control_api:
    
    def __init__(self):
        
        
        self.client = None
        self.set_point = 0
        self.override_control_address = 1
        self.command = 2
        self.actuator_type = 3
        

    def connect(self):
        # Create a ModbusSerialClient object to connect to the actuator 
        #(dmesg for the USB number)
        self.client = ModbusSerialClient(method='rtu', port='/dev/ttyUSB0', 
                                         baudrate=38400, bytesize=8, timeout=2,
                                         stopbits=2, parity='N', 
                                         debug_enabled=False)
        con = self.client.connect()
        if not con:
            self.client = ModbusSerialClient(method='rtu', port='/dev/ttyUSB1', 
                                         baudrate=38400, bytesize=8, timeout=2,
                                         stopbits=2, parity='N', 
                                         debug_enabled=False)
            con = self.client.connect()
            if not con:
                print('Unable to connect to Modbus RTU device')    
        else:
            print('Modbus RTU device is connected!')
        # Connect to the actuator
        return con
        #print(dir(self.client))

    def close_valve(self, slave_address=1):
        try:
            self.client.write_register(self.override_control_address, CLOSE, 
                                       unit=slave_address)
        except Exception as e:
            print(e)
            
    def open_valve(self, slave_address=1):
        try:
            self.client.write_register(self.override_control_address, OPEN, 
                                       unit=slave_address)
        except Exception as e:
            print(e)
    
    def middle_valve(self, slave_address=1):
        try:
            self.client.write_register(self.override_control_address, MID, 
                                       unit=slave_address)
        except Exception as e:
            print(e)
                
 
