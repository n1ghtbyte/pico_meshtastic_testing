from machine import UART, Pin
import time
import json


REMOVE_KEYS = {"Checksum", "SER#", "PID", "FW", "H20", "H21", "H22", "H23", "HSDS"}


b = 115200
led = Pin(25, Pin.OUT)

uart0 = UART(1, baudrate=115200, tx=Pin(8), rx=Pin(9))

def log_to_file(filename, text):
    try:
        with open(filename, "a") as f:
            f.write(text + "\n")
    except Exception as e:
        print("File write error:", e)

# UART configuration
uart = UART(0, baudrate=19200, tx=Pin(0), rx=Pin(1))
print(f'[+] INITIALIZED {uart}')
time.sleep(1)


def normalize_value(v):
    if isinstance(v, (bytes, bytearray)):
        v = v.decode()

    if isinstance(v, str) and v.startswith("0x"):
        return int(v, 16)

    if isinstance(v, str) and v.isdigit():
        return int(v)

    return v

def parse_uart_data(initial_line):
    """
    Reads from UART and parses key-value pairs into a dictionary.
    Stops reading when 'Checksum' is encountered.
    """
    parsed_info = {}
    data = initial_line.decode().strip().split()
    if len(data) == 2:
        parsed_info[data[0]] = data[1]

    while True:
        if uart.any() > 0:
            line = uart.readline()
            if not line:
                continue

            if line.startswith(b'Checksum'):
                parsed_info['Checksum'] = line.strip()[9:]
                break

            if len(line) > 2:
                decoded_line = line.decode().strip().split()
                if len(decoded_line) == 2:
                    parsed_info[decoded_line[0]] = decoded_line[1]
        time.sleep(0.05)

    return parsed_info

def listen_for_pid():
    """
    Continuously listens for UART lines starting with 'PID' and parses the data.
    """
    while True:
        if uart.any() > 0:
            print('started parsing')
            line = uart.readline()
            if line and line.startswith(b'PID'):
                parsed_info = parse_uart_data(line)
                normalized = {k: normalize_value(v) for k, v in parsed_info.items()}
                filtered = {k: v for k, v in normalized.items() if k not in REMOVE_KEYS}
                json_str = json.dumps(filtered)
                print(json_str)
                log_to_file("uart_log.txt", json_str)
                uart0.write(json_str + "\n")
                print('enviar')
                for _ in range(5):
                    led.on()
                    time.sleep(0.2)   # 100 milliseconds ON
                    led.off()
                    time.sleep(0.2)   # 100 milliseconds OFF

                # for t in parsed_info:
                #     uart0.write(t + '=')
                #     uart0.write(parsed_info[t] + '\n')
                print('waiting some seconds')
                time.sleep(10)

# Start listening
listen_for_pid()
