#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jun 13 13:00:25 2023

@author: aascontrol
"""
import json
import csv
import paho.mqtt.client as mqtt

# MQTT broker settings
broker_address = "10.20.20.30" #"10.20.106.166" #"10.20.20.0" # Replace with your MQTT broker address
broker_port = 1883  # Replace with your MQTT broker port
topic = "device/ALP002/21040059/metrics/inst"  #"elabs  # Replace with the topic you want to subscribe to

# MQTT event callbacks
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with result code " + str(rc))
    client.subscribe(topic)

def on_message(client, userdata, msg):
    print("Received message: " + str(msg.payload.decode("utf-8")))
    
    payload = msg.payload.decode("utf-8")
    topic = msg.topic

    # Create a dictionary with the message data
    message_data = {
        "topic": topic,
        "payload": payload
    }

    # Convert the dictionary to JSON
    json_data = json.dumps(message_data)
    
    

    # Save the JSON data to a file
    with open("mqtt_messages.json", "a") as file:
        file.write(json_data + "\n")  # Append the JSON data to the file

    

def on_disconnect(client, userdata, rc):
    print("Disconnected from MQTT broker with result code " + str(rc))

# Create an MQTT client instance
client = mqtt.Client()


# Set the connection timeout (in seconds)
client.connect_timeout = 20  # Adjust the value as needed

# Set the event callbacks
client.on_connect = on_connect
client.on_message = on_message
client.on_disconnect = on_disconnect

# Connect to the MQTT broker
client.connect(broker_address, broker_port)

# Start the MQTT client loop (this will run forever)
client.loop_forever()