#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jul 25 15:38:54 2023

@author: aascontrol
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import datetime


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

#%%

df_m = pd.read_csv('sensor_measurements.csv')
df_a = pd.read_csv('control_commands.csv')



 #%% # East - top : 19, 17, 12 


fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(9, 9))

# Step 4: Plot your data on each subplot
for i in [12, 17, 19]:
    indexPositions = np.where(installation.Position==i)[0]
    for ind in indexPositions:
    #ind = indexPositions[0]
        name = installation.Name[ind]
        if 'TEMPeratur' in name:
           df_m.plot(ax=axes[0], x='timestamp', y=name, label=name, color='blue')              
axes[0].set_title('Air Temperature')
axes[0].set_xticks([])
#axes[0].set_xlabel('Time (UTC)')
axes[0].set_ylabel('($^o$C)')
axes[0].legend()


df_a.plot(ax=axes[1], x='timestamp', y='Actuator4', label='Actuator4', color='green')
axes[1].set_title('Actuator state')
axes[1].set_xlabel('Time (UTC)')
axes[1].set_ylabel('')
axes[1].set_yticks([0, 1])
axes[1].set_yticklabels(['Closed','Open'])
axes[1].legend()

axes[0].tick_params(axis='x', labelrotation=90)
axes[1].tick_params(axis='x', labelrotation=90)

# Step 6: Display the figure
plt.title()
plt.tight_layout()  # To avoid overlapping labels
plt.show()

    

#plt.ylim([-3, 3])
#plt.yticks([-3, -2, -1, 0, 1, 2, 3])
