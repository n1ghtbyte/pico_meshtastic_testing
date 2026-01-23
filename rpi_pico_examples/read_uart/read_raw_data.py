from machine import UART, Pin

VE_BAUD = 19200
OUT_BAUD = 9600

uart_ve = UART(0, baudrate=VE_BAUD, tx=Pin(0), rx=Pin(1))
uart_out = UART(1, baudrate=OUT_BAUD, tx=Pin(8), rx=Pin(9))


while True:
    print('ola')
