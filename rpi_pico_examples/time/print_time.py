import time
from ds3231 import *
from machine import I2C, Pin

i2c = I2C(0, scl=Pin(5), sda=Pin(4))
rtc = DS3231(i2c)

print( "Date={}/{}/{};Time={}:{}:{}" .format(rtc.get_time()[1], rtc.get_time()[2],rtc.get_time()[0], rtc.get_time()[3], rtc.get_time()[4],rtc.get_time()[5]) )
