import time
import json
from bme680 import BME680_I2C
from machine import Pin, I2C, UART
from ds3231 import *

# Builtin LED
led = Pin(25, Pin.OUT)

# RTC
i2c_rtc = I2C(0, scl=Pin(5), sda=Pin(4))
rtc = DS3231(i2c_rtc)

# ---------- BME680 ----------
i2c_bme = I2C(1, scl=Pin(27), sda=Pin(26))
bme680 = BME680_I2C(i2c=i2c_bme)

bme680.sea_level_pressure = 1029
temperature_offset = -5

# ---------- UART0 ----------
uart = UART(0, 9600, tx=Pin(0), rx=Pin(1))

# ---------- Main Loop ----------
while True:
    day, month, year = rtc.get_time()[1], rtc.get_time()[2], rtc.get_time()[0]
    hour, minute, second = rtc.get_time()[3], rtc.get_time()[4], rtc.get_time()[5]
    
    temp = bme680.temperature + temperature_offset
    gas = bme680.gas
    humidity = bme680.humidity
    pressure = bme680.pressure
    altitude = bme680.altitude
    
    data_dict = {
        "time": f"{hour}:{minute}:{second}",
        "date": f"{year}/{month}/{day}",
        "temperature": temp,
        "gas": gas,
        "humidity": humidity,
        "pressure": pressure,
        "altitude": altitude
    }
    
    data_json = json.dumps(data_dict)
    led.value(1)  # Turn LED on
    time.sleep(0.5)  # Wait 0.5 seconds
    led.value(0)  # Turn LED off
    time.sleep(0.5)  # Wait 0.5 seconds
    print(data_json.encode())
    uart.write(data_json.encode())
    time.sleep(30)
