from google.cloud import pubsub_v1      # pip install google-cloud-pubsub  ##to install
import glob                             # for searching for json file 
import json
import os 
import random
import numpy as np                      
import time
import csv

# Search the current directory for the JSON file (including the service account key) 
# to set the GOOGLE_APPLICATION_CREDENTIALS environment variable.
# Get the folder where the current script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
print("Looking in folder:", script_dir)

# Search for JSON files recursively
files = glob.glob(os.path.join(script_dir, "**", "*.json"), recursive=True)

if not files:
    raise FileNotFoundError("No JSON files found in the script directory or its subfolders.")

# Pick the first JSON file
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = files[0]
print(f"Using credentials file: {files[0]}")

# Set the project_id with your project ID
project_id="project-8a893975-b0cb-4ab9-992";
topic_name = "csvReadingsDb";   # change it for your topic name if needed

# create a publisher and get the topic path for the publisher
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_name)
print(f"Published messages with ordering keys to {topic_path}.")

#Read the csv file
csv_file_path = os.path.join(script_dir,"Labels.csv")
with open(csv_file_path, newline="", encoding="utf-8") as csvfile:
    csv_reader = csv.DictReader(csvfile) #reads csv row by row 
    for row in csv_reader:
        
        # Convert each csv field into one that is acceptable by the database
          temperature = float(row['temperature']) if row.get('temperature') else None
          humidity = float(row['humidity']) if row.get('humidity') else None
          pressure = float(row['pressure']) if row.get('pressure') else None
          
          msg = {
            "time": int(time.time()),  
            "profile_name": row.get('profileName', ''),  
            "temperature": temperature,
            "humidity": humidity,
            "pressure": pressure
        }
          
          #Serialize the message 
          record_value = json.dumps(msg).encode("utf-8")
          #publish it
          future = publisher.publish(topic_path, record_value)
          #message sent confirmation in terminal
          print(f"Published message ID: {future.result()}, message has been published succesfully")
          time.sleep(.5)   # wait for .5 second
        
      