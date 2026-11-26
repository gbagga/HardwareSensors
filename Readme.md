**Sensors available on Intel i7 Mac**

1. **Thermal Sensors:** Track temperatures across CPU/GPU dies, battery, logic board, SSD, palm rest, Thunderbolt ports, and ambient intake air to drive fan curves.  
2. **Power & Voltage Sensors:** Monitor system power draw, rail voltages, battery charge/discharge current via the SMC, and CPU/GPU package wattage via Intel RAPL counters.  
3. **Ambient Light Sensor (ALS):** Measures surrounding light levels on MacBooks to auto-adjust display and keyboard brightness.  
4. **Sudden Motion Sensor** (accelerometer) to park drive heads during drops, though Apple retired this on all-SSD models.  
5. **Lid Angle / Hall-Effect Sensor:** Detects whether the MacBook lid is open or closed (and exact hinge angle on newer Intel models) to manage sleep/wake states.  
6. **Fan Tachometer Sensors:** Hall-effect sensors inside cooling fans measure exact RPMs so macOS can dynamically regulate cooling.  
   

Below table has different library packages that can be used to retrieve the sensor data.

| S.No. | Sensors | Library | Sampler/Key |
| :---- | :---- | :---- | :---- |
| 1\. | Thermal | powermetrics | smc, thermal |
|  |  | ioreg | AppleSmartBattery |
| 2 | Power | powermetrics | cpu\_power, gpu\_power, battery |
|  |  | ioreg | AppleSmartBattery |
| 3 | Ambient Light | ioreg | AppleLMUController |
| 4 | Sudden Motion Sensor | ioreg | SMCMotionSensor |
| 5\.  | Lid Sensors | ioreg | IOPMrootDomain |
| 6\. | Fan Speed | powermetrics | smc |

**Note: For this exercise, only powermetrics is explored.**  
Code has been written to handle adding new metrics or removing metrics at any time.

**The Metrics Logging code** is divided into 4 (3 python \+ 1 shell) files.

1. list\_keys.py : run this to get list of keys that are available on the system and that can be used to track.  
2. log\_metrics.py: Reads the metrics using powermetrics every 5 seconds as xml data using "plist" format. Then keys are extracted that need to be captured and saved to DB by calling  sql\_log.py methods.
3. sql\_log.py: has all the operations related to SQLlite  : Table & columns creation automatically, Insertion, retrieving data by flask api's
4. [poll.sh](http://poll.sh):  shell file that runs the log\_metrics.py, monitors it and if it crashes, it restarts the python process.

**Server code** is divided into 3 files  
The server folder has 3 files:

1. requirements.txt : contains flask as requirement  
2. api\_server.py : contains 2 routes(metrics and metricsdata), one to get list of available metrics in db and other to get the data for specified metric along with time interval passed to it.  
3. Index.html \- use [chart.js](http://chart.js) to show the metrics data.

**Prerequisites:**   
SQLlite (available default)  
Powermetrics (available default)

flask (pip3 install \-r requirements.txt)

**How to run:**

**Step1:**   
Powermetrics has different types of samplers like mentioned in table above.

*list\_keys.py*   
can take samplers as arguments, else defaults to   
DEFAULT\_SAMPLERS \= \["smc", "cpu\_power", "gpu\_power", "thermal"\]

```
python3 list_keys.py
OR
python3 list_keys.py smc,thermal
```

**Output:**  
The script outputs keys (e.g. smc.cpu\_die, thermal pressure, etc) that are available on the system for these samplers and can be used to log.

**Step2:**   
Call the shell script [poll.sh](http://poll.sh) along with the keys selected from step 1 and with time interval argument in seconds.   
```
chmod +x poll.sh
./poll.sh "thermal_pressure,smc.cpu_die,smc.fan" 5
```

This will call log\_metrics.py which in turn calls sql\_log.py to log the data in sql lite db every 5 seconds.

**Step3:**   
Start the flask web server  

```
cd server
pip3 install -r requirements.txt 
python3 api_server.py
```


Open browser(http://127.0.0.1:8000/)

Note: SQL lite runs on WAL mode
