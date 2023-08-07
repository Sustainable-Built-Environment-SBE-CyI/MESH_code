#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Jul 21 09:51:31 2023

@author: aascontrol

CAO met data

"""

import mysql.connector
#import matplotlib.pyplot as plt
#import numpy as np
import pandas as pd
import datetime
#from datetime import datetime, timedelta, timezone



def check_for_conversion(d,field_names):
    for i in range(1,d.shape[1]): 
        
        print("Name: ",d[field_names[i]].name, "Type: ", str(d[field_names[i]].dtype))

def csv2dataset(data, TimeFormat, field_names, echo):
    n  = datetime.datetime.now()
    #convert into pandas dataframe
    #d = pd.DataFrame(data, columns = field_names)
    d = pd.DataFrame(columns = field_names)
    d.loc[0] = data
    
    d.index = pd.to_datetime(d.TimeStamp)
    d = d.rename(columns={'TimeStamp': 'time'})
    
    

    skipped = []
    #from object to numeric 
    for item in field_names[1:]:
        d[item] =  pd.to_numeric(d[item], errors='coerce')
        # try: 
        #     d[item] =  pd.to_numeric(d[item])
        # except ValueError:             
        #     print("*\t\t-Warning! Skipped {:5.10s}, as not convertible to numeric!".format(item))
        #     skipped.append(item)

    ds = d.to_xarray()
    ds = ds.drop_vars('time')
    ds = ds.rename({'TimeStamp': 'time'})    


    if echo: 
        print("")
        print("First timestep : ", ds.time[0].values)
        print("Last timestep  : ", ds.time[-1].values)
        print("")

        print(ds)

        print("\n\n*Converted to xarray in ", datetime.datetime.now() - n, "H:MM:ss")
    #spit out result:
    return ds, skipped


def fetchData(_user, _password, sensor, db, echo):
    
    n  = datetime.datetime.now()

    mydb = mysql.connector.connect(
      host="cao.cyi.ac.cy",
      user=_user,#"mmiani",
      password= _password,#"m@rk0m1@n1",
      database="{}".format(db))
    
    mycursor = mydb.cursor()
    sql = 'SELECT * FROM {} ORDER BY RECORD DESC LIMIT 1'.format(sensor) 
    
    mycursor.execute(sql)
    #data = mycursor.fetchall()
    data = mycursor.fetchone()

    field_names = [i[0] for i in mycursor.description]
    
    #Echo on screen
    if echo: 
        print("Database: {}".format(sensor))
        print("Fetched data from ",sensor,' in ', datetime.datetime.now() - n, "H:MM:ss")
    
    return data, field_names



def find_constant(ds, varname, tol=0.01, min_dist=3):
    val=ds[varname].values
    print(val)
    
    return val


def fetch(_user,_password,sensor,db, echo):
   data , field_names  = fetchData(_user, _password, sensor,db, echo)
   ds , skipped        = csv2dataset(data,TimeFormat, field_names, echo) 
   
   return ds


def get_cao_met_data():
    
    echo                = True
    TimeFormat          = '%Y-%m-%d %H:%M:%S'
    _user, _password    = 'ppapadop', 'pp@p@d0p'
    #_user, _password    = 'caouser', 'amster46'
    
    db                  = 'cyi'
    #db = 'other'
    sensor              = 'PICARRO_CH4'
    sensor              = 'CampellMeteo'
    #sensor              = 'TEOM1405'
    #station_name        = 'AE33VI_074_L0'
    #station_name        = 'AE33PM1_562_L0'
    #station_name        = 'AE33PM1_538_L0'
    #station_name        = 'ACSM'
    #sensor        = 'DoM_AllStAPI'
    #station_name = 'dli_ineia'
    
    #------------------------------------------------------------------------------
    
    
    
    #_user, _password    = 'caouser', 'amster46'
    #db = 'other'
    #sensor = 'DoM_AllStAPI'
    
    sensor              = 'CampellMeteo'
    
    
    data , field_names  = fetchData(_user, _password, sensor,db, echo)
    ds1 , skipped        = csv2dataset(data,TimeFormat, field_names, echo)

    return ds1

#%%


# plt.close('all')
# fig = plt.figure(figsize=(18,10))

# ax1= plt.subplot(311)
# ds1.AirTC_Avg.plot(ax=ax1, lw=2)

# ax2= plt.subplot(312)
# ds1.RH.plot(ax=ax2,lw=2)

# ax3= plt.subplot(313)
# ds1.WS_ms_Avg.plot(ax=ax3,lw=2)

# ax1.tick_params(labelbottom=False)  
# ax2.tick_params(labelbottom=False)  
# ax1.set_xlabel("")
# ax2.set_xlabel("")


# ax1.grid(True)
# ax2.grid(True)
# ax3.grid(True)
# #plt.tight_layout()
# #plt.savefig('Carlucci.png', dpi=200)
# plt.show()

# ax1.set_title("Station {} - last {} samples - from top to bottom: Air Temp, Relative Humidity, Wind Speed".format(sensor, L ),fontsize=18)


# fig1 = plt.figure(figsize=(18,10))
# ds.AirTC_Avg.plot(lw=2)
# plt.savefig("none", 
#             dpi=400,
#             facecolor='w',
#             edgecolor='w',
#             orientation='portrait',
#             format=None,
#             transparent=False,
#             bbox_inches=None, 
#             pad_inches=0.1,
#             metadata=None)
# plt.show()


# # import sys
# # sys.exit(0)





# #print( d[field_names[-1]][j-10:j] )

# plt.close('all')
# if sensor == 'TEOM1405':
#     fig = plt.figure()
#     ax1 = plt.subplot(211)
#     ds.Ambient_Temperature.plot(ax=ax1)
#     ax2 = plt.subplot(212)
#     ds.Operating_Mode.plot(ax=ax2)
#     plt.show()
    
#     fig2 = plt.figure()
#     Lim = 4
#     ds_clean  = ds.Ambient_Temperature.where((ds.Operating_Mode>=Lim) & (ds.Ambient_Temperature > 0)  )
#     ds_clean.plot(label='cleaned', marker='.')
#     ds_clean.rolling(time=8, center=True).mean().plot(color='k',label = 'rolling mean')
#     #ds_clean.rolling(time=6*24, center=True).max().plot(label = 'rolling max')
#     #ds_clean.rolling(time=6*24, center=True).min().plot(label = 'rolling min')
    
   
    
#     plt.title("Using internal flags to clean up data: plot where Lim>={}".format(Lim))
#     ds.Ambient_Temperature.plot(color='gray',alpha = .5, label='not cleaned')
    
    
#     plt.plot()
#     plt.show()





# if sensor == 'PICARRO_CH4':
#     plt.figure(figsize=(18,8))
#     ds.ch4.plot(color='k',label ='ch4 from sensor {}'.format(sensor) )
#     for kind,marker in zip(['N','U'],['s','+']):
#         #plt.scatter(ds.Flag.where(ds.Flag==kind).time , np.ones(ds.Flag.where(ds.Flag=='N').time.values.shape) +2010,s=20,label=kind)
#         plt.scatter(ds.Flag.where(ds.Flag==kind).time , ds.ch4.values +100,s=20,marker = marker,label="Flag: {}".format(kind))
#     plt.legend(fontsize=17)    
#     plt.xlabel('time', fontsize=17)
#     plt.ylabel('ch4 [unkown units]', fontsize=17)
#     plt.title('Using Flag variables to detect spikes or missing data', fontsize=17)
    
#     plt.xlim(pd.Timestamp('25-07-2021'),pd.Timestamp('29-07-2021'))
#     plt.ylim(1900, 2300)
    
#     #plt.grid(True)
#     plt.tight_layout()
#     plt.show()
    
#     plt.savefig('USeFlag_Picarro_ch4.png', dpi= 300)
    
    
    
# if sensor=='CampellMeteo':
#     plt.close('all')
#     plt.figure();
#     ax1= plt.subplot(111) 
#     ds.WS_ms_Avg.plot(ax=ax1)
#     ax1.set_ylim(0, 20)
#     ax2=ax1.twinx()
    
#     ds.WindDir.plot(ax=ax2,color='orange',alpha=.13)    
#     w_Av = ds.WindDir.rolling(time=24*12,center=True).mean('time')
#     w_Av.plot(ax=ax2,color='red')
#     ax2.set_ylim(-200, 460)
    
#     w_Av = w_Av.resample(time="6H").nearest()
#     t = w_Av.time.values
#     u = np.cos(np.deg2rad(w_Av.values))
#     v = np.sin(np.deg2rad(w_Av.values))
#     y0 = 50
#     #ax2.quiver(t,(u*0)+y0, u, v, scale = 20)
    
#     plt.show()
    
        