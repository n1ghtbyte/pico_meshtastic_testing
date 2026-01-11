import time
from machine import Pin, I2C, UART
from bme680 import BME680_I2C

i2c_bme = I2C(1, scl=Pin(27), sda=Pin(26))
bme680 = BME680_I2C(i2c=i2c_bme, debug=False)

# https://zoom.earth/maps/pressure/#view=38.614456,-9.273148,11z/model=icon
bme680.sea_level_pressure = 1029
temperature_offset = -5


print("\nTemperature: %0.1f C" % (bme680.temperature + temperature_offset))
print("Gas: %d ohm" % bme680.gas)
print("Humidity: %0.1f %%" % bme680.humidity)
print("Pressure: %0.3f hPa" % bme680.pressure)
print("Altitude = %0.2f meters" % bme680.altitude)
