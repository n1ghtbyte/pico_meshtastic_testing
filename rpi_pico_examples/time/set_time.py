from machine import I2C, Pin
from ds3231 import *
import time


i2c = I2C(0, scl=Pin(5), sda=Pin(4))
time.sleep(0.5)

ds = DS3231(i2c)

ds.set_time()
