#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Mar 31 00:09:58 2023

@author: aascontrol
"""


import json
import numpy as np
import pandas as pd
import time
import matplotlib.pyplot as plt


from meteostat import Stations, Point, Hourly
from datetime import datetime, timedelta, date

#from pymodbus.client import ModbusSerialClient
from pymodbus3.client.sync import ModbusSerialClient

from cao_met_data import *

from mesh_control_api import control_api



# Define the default modbus address of  Belimo actuator
port = control_api()

port.connect()

#%% initialization


slave_address_289 =1 #ser_no= 30289 # not in use
slave_address_290 =2 #ser_no= 30290 "outlet chimney"
slave_address_288 =3 #ser_no= 30288 "south side - top"
slave_address_299 =4 #ser_no= 30299 "east side - top"
slave_address_298 =5 #ser_no= 30298 "south side - down
slave_address_278 =6 #ser_no= 30278 "east side - middle
slave_address_280 =7 #ser_no= 30280 "inlet chimney"
slave_address_294 =8 #ser_no= 30294 "east down"


# load excel file "sphensor installation pilots.xlsx"
installation = pd.read_excel("Sensors_tracking.xlsx", sheet_name= 'Sheet1')# need to change in your location of this excel file

positions = installation['Position'].dropna() 

names = installation['Name'].dropna() 

installation.groupby('Position')['Name'].count()

columns = ["Temperature", "RelHumidity",
           "1POWerSupply", "1INsideTEmp", "1TEMperatu1", "1TEMperatu2","1TEMperatu3","1TEMperatu4", "1TeSUrface1", "1TeSUrface2", "1TeSUrface3", "1TeSUrface4", 
           "2POWerSuppl", "2INsideTEmp", "2RELHumidit", "2AIRTemp","2TeSUrface1", "2TeSUrface2", "2TeSUrface3", "2TeSUrface4", "2TG1", "2TG2",
           "3POWerSuppl", "3INsideTEmp", "3RELHumidit", "3AIRTemp", "3TEMPeratur", "3TeSUrface1", "3TeSUrface2", "3TeSUrface3", "3DIffPress1", "3DIffPress2",
           "4POWerSuppl", "4INsideTEmp", "4RELHumidit", "4AIRTemp", "4TEMPeratur", "4TeSUrface", "4AIrSpeed1", "4AIrSpeed2", "4AIrSpeed3", "4AIrSpeed4",
           "5TEMPeratur", "5INsideTEmp", "5AIrSpeed",
           "6TEMPeratur", "6INsideTEmp", "6AIrSpeed",
           "7TEMPeratur", "7INsideTEmp", "7AIrSpeed",
           "8TeSUrface", "8INsideTEmp", "8AIrSpeed",
           "timestamp", 'AirTC_Avg']

col_act = ["Actuator1", "Actuator2", "Actuator3", "Actuator4", "Actuator5", "Actuator6", "Actuator7", "Actuator8", "timestamp"]

#%% load real-time data in a dataframe

# Flag to track if the code has been executed
is_executed = False

# Code to execute only once
if not is_executed:
    # Your code here
    print("This code will execute only once.")
    df_total = pd.DataFrame(columns=columns)
    df1 = pd.DataFrame(columns=columns)
    
    df_total_act = pd.DataFrame(columns=col_act)
    df_act = pd.DataFrame(columns=col_act)
    # Update the flag to indicate that the code has been executed
    is_executed = True
    
    
while True:
    # Code to execute every 5 seconds
    print("This code will execute every 10 seconds.")

    # Delay for 10 seconds
    time.sleep(10)

    
    # Read the JSON file
    with open("mqtt_messages.json", "r") as file:
        for line in file:
            json_data = line.strip()
        
            try:
                data = json.loads(json_data)
            except json.JSONDecodeError as e:
                print(f"JSONDecodeError: {e}")
                continue
    
    
    data['topic']
    inst_data=json.loads(data['payload'])
    
    inst_data['inst']
    inst_data['time']


    # Rest of your code
    
    data = np.array(np.transpose(inst_data['inst']))
                
    data = np.append(data, inst_data['time'])
    
    data= np.append(data, ds.AirTC_Avg.values[0])
    
    df1.loc[0] = data
    
    df_total = pd.concat([df_total, df1], ignore_index=True)
    
    df_total.to_csv('sensor_measurements.csv')
    
    print(df_total)
    
    # get outdoor temp from CAO met
    # runcell(0, '/home/aascontrol/mesh_control_algo/cao_met_data')
    
    ds = get_cao_met_data()
    
    actuator=[0]*8

    #%% # East - top : 19, 17, 12 
    
    TeSUrface = []
    TEMPeratur = []
    
    for i in [12, 17, 19]:
        
        indexPositions = np.where(installation.Position==i)[0]
        
        for ind in indexPositions:
        #ind = indexPositions[0]
        
            name = installation.Name[ind]
            
            if 'TeSUrface' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TeSUrface.append(0)
                else:
                    TeSUrface.append(temp[-1])
            if 'TEMPeratur' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TEMPeratur.append(0)
                else:
                    TEMPeratur.append(temp[-1])        
    
    
    #% control logic based on outdoor conditions
    
    #if np.average(TeSUrface)  
    
    if np.average(TEMPeratur) > ds.AirTC_Avg[-1]:   # average inside air temp > outdoor air temp
        port.open_valve(slave_address=slave_address_299)      
        open_msg_1=port.client.receive(10)
        print(open_msg_1, open_msg_1.hex()) 
        actuator[slave_address_299-1]= 1
    else:
        port.close_valve(slave_address=slave_address_299)
        close_msg_1=port.client.receive(10)
        print(close_msg_1, close_msg_1.hex())
        actuator[slave_address_299-1]= 0

    #%% # East - bottom : 13, 14, 15, 16, 18 
    
    TeSUrface = []
    TEMPeratur = []
    
    for i in [13, 14, 15, 16, 18]:
        
        indexPositions = np.where(installation.Position==i)[0]
        
        for ind in indexPositions:
        #ind = indexPositions[0]
        
            name = installation.Name[ind]
            
            if 'TeSUrface' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TeSUrface.append(0)
                else:
                    TeSUrface.append(temp[-1])
            if 'TEMPeratur' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TEMPeratur.append(0)
                else:
                    TEMPeratur.append(temp[-1])        
    
    
    #% control logic outdoor conditions
    
    #if np.average(TeSUrface)  
    
    if np.average(TEMPeratur) > ds.AirTC_Avg[-1]:   # average inside air temp > outdoor air temp
        port.open_valve(slave_address=slave_address_278)      
        open_msg_1=port.client.receive(10)
        print(open_msg_1, open_msg_1.hex())
        actuator[slave_address_278-1]= 1
        
    else:
        port.close_valve(slave_address=slave_address_278)
        close_msg_1=port.client.receive(10)
        print(close_msg_1, close_msg_1.hex())
        actuator[slave_address_278-1]= 0

    #%% # South - top : 1, 2, 3, 4, 5, 7
    
    TeSUrface = []
    TEMPeratur = []
    
    for i in [1, 2, 3, 4, 5, 7]:
        
        indexPositions = np.where(installation.Position==i)[0]
        
        for ind in indexPositions:
        #ind = indexPositions[0]
        
            name = installation.Name[ind]
            
            if 'TeSUrface' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TeSUrface.append(0)
                else:
                    TeSUrface.append(temp[-1])
            if 'TEMPeratur' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TEMPeratur.append(0)
                else:
                    TEMPeratur.append(temp[-1])        
    
    
    #% control logic outdoor conditions
    
    #if np.average(TeSUrface)  
    
    if np.average(TEMPeratur) > ds.AirTC_Avg[-1]:   # average inside air temp > outdoor air temp
        port.open_valve(slave_address=slave_address_288)      
        open_msg_1=port.client.receive(10)
        print(open_msg_1, open_msg_1.hex()) 
        actuator[slave_address_288-1]= 1
    else:
        port.close_valve(slave_address=slave_address_288)
        close_msg_1=port.client.receive(10)
        print(close_msg_1, close_msg_1.hex())
        actuator[slave_address_288-1]= 0
        
        
    #%% # South - bottom : 6, 8
    
    TeSUrface = []
    TEMPeratur = []
    
    for i in [6, 8]:
        
        indexPositions = np.where(installation.Position==i)[0]
        
        for ind in indexPositions:
        #ind = indexPositions[0]
        
            name = installation.Name[ind]
            
            if 'TeSUrface' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TeSUrface.append(0)
                else:
                    TeSUrface.append(temp[-1])
            if 'TEMPeratur' in name:
            
                temp = df_total[name].values
                
                if temp[-1]==None:
                    TEMPeratur.append(0)
                else:
                    TEMPeratur.append(temp[-1])        
    
    
    #% control logic outdoor conditions
    
    #if np.average(TeSUrface)  
    
    if np.average(TEMPeratur) > ds.AirTC_Avg[-1]:   # average inside air temp > outdoor air temp
        port.open_valve(slave_address=slave_address_298)      
        open_msg_1=port.client.receive(10)
        print(open_msg_1, open_msg_1.hex()) 
        actuator[slave_address_298-1]= 1
    else:
        port.close_valve(slave_address=slave_address_298)
        close_msg_1=port.client.receive(10)
        print(close_msg_1, close_msg_1.hex())  
        actuator[slave_address_298-1]= 0

    data_actuator = np.array(actuator)
    data_actuator = np.append(data_actuator, inst_data['time'])
    df_act.loc[0] = data_actuator
    
    df_total_act = pd.concat([df_total_act, df_act], ignore_index=True)
    
    df_total_act.to_csv('control_commands.csv')
    
    print(df_total_act)
    
    
# stations = Stations()
# # set buildings' coordinates 
# #| Cypriot Pilot Buildings: CYI, Nicosia, Building coordinates 35.1414598117012, 33.37997421169489
# stations = stations.nearby(35.1414598117012, 33.37997421169489) # G2Elab : Grenoble
# station = stations.fetch(1)

# print(station)

# date_start = date.today() - timedelta(days=1) 
# date_end = date.today() 

# start = datetime.fromordinal(date_start.toordinal())
# end = datetime.fromordinal(date_end.toordinal())

# data = Hourly(station, start=start, end=end)
# data = data.normalize()
# data = data.fetch()


#%%%
# close all valves

port.close_valve(slave_address=slave_address_289)
close_msg_1=port.client.receive(10)
print(close_msg_1, close_msg_1.hex())


port.close_valve(slave_address=slave_address_294)
close_msg_2=port.client.receive(10)
print(close_msg_2, close_msg_2.hex())

#%%
# open all valves

port.open_valve(slave_address=slave_address_289)      
open_msg_1=port.client.receive(10)
print(open_msg_1, open_msg_1.hex())

port.open_valve(slave_address=slave_address_294)
open_msg_2=port.client.receive(10)
print(open_msg_2, open_msg_2.hex())


#%%
# set all valves to middle position 

port.middle_valve(slave_address=slave_address_289)      
mid_msg_1=port.client.receive(10)
print(mid_msg_1, mid_msg_1.hex())


port.middle_valve(slave_address=slave_address_290)
mid_msg_2=port.client.receive(10)
print(mid_msg_2, mid_msg_2.hex())

mid_msg_1.hex()[:-2] == mid_msg_2.hex()[:-2]


# n= b'\x00\x01\x00\x02Y\xcb'
    
# # set/set information
# x = port.client.read_holding_registers(1, count=1, unit=slave_address_289)
# xx = client.read_input_registers(0, count=1, unit=slave_address_289)

# t = port.client.read_holding_registers(4, count=1, unit=slave_address_289)

# response = port.client.read_holding_registers(1, 1, unit=slave_address_289)

# response = port.client.read_input_registers(1, 1, unit=slave_address_289)


# response.registers


# port.client.readwrite_registers(1)


        # :param read_address: The address to start reading from
        # :param read_count: The number of registers to read from address
        # :param write_address: The address to start writing to
        # :param write_registers: The registers to write to the specified address
        # :param unit: The sla




# # disconnect device
# client.close()


# # Send the open command to the actuator
# builder = BinaryPayloadBuilder(Endian.Big)

# builder.add_bits([0])
# payload = builder.to_coils()
# client.write_coils(OPEN_REGISTER_ADDRESS, payload, unit=MODBUS_ADDRESS)

# address = 0x00
# count = len(payload)
# result = client.read_holding_registers(address, count,  unit=MODBUS_ADDRESS)
# print("-" * 60)
# print("Registers")
# print("-" * 60)
# print(result)
# print("\n")

# # Wait for the actuator to open (you may need to adjust this depending on the actuator's response time)
# time.sleep(10)

# # Send the close command to the actuator
# builder = BinaryPayloadBuilder(byteorder=Endian.Big)
# builder.add_bits([1])
# payload = builder.to_coils()
# client.write_coils(CLOSE_REGISTER_ADDRESS, payload, unit=MODBUS_ADDRESS)

# # Wait for the actuator to close (you may need to adjust this depending on the actuator's response time)
# time.sleep(1)

# # Disconnect from the actuator
# client.close()