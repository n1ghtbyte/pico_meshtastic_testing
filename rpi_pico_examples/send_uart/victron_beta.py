from machine import UART, Pin
import time
import json

# ---------------- CONFIG ----------------
VE_BAUD = 19200
OUT_BAUD = 9600

uart_ve = UART(0, baudrate=VE_BAUD, tx=Pin(0), rx=Pin(1))
uart_out = UART(1, baudrate=OUT_BAUD, tx=Pin(8), rx=Pin(9))

led = Pin(25, Pin.OUT)

REMOVE_KEYS = {
    "Checksum", "SER#", "PID", "FW", "H19",
    "H20", "H21", "H22", "H23", "HSDS", "OR", "LOAD", "MPPT", "ERR", "IL"
}

# ---------------- HELPERS ----------------
def mV(val):
    return int(val) / 1000

def mA(val):
    return int(val) / 1000

def check_checksum(frames):
    chk = 0
    for frame in frames:
        for b in frame:
            chk = (chk + b) & 0xFF
    return chk == 0

def normalize(key, value):
    """
    Match PC-side getters, but keep it minimal
    """
    if key in ("V", "VPV"):
        return mV(value)
    if key in ("I", "IL"):
        return mA(value)
    if key in ("PPV", "CS", "ERR", "MPPT"):
        return int(value)
    return value

# ---------------- VE.DIRECT FRAME READ ----------------
def read_frame():
    buffer = b""
    start = time.ticks_ms()
    in_frame = False
    frames = []

    while time.ticks_diff(time.ticks_ms(), start) < 3000:
        if uart_ve.any():
            buffer += uart_ve.read()

            while b"\r\n" in buffer:
                line, buffer = buffer.split(b"\r\n", 1)

                if not in_frame:
                    if line.startswith(b"PID"):
                        in_frame = True
                        frames = [line + b"\r\n"]
                else:
                    frames.append(line + b"\r\n")
                    if line.startswith(b"Checksum"):
                        return frames
        time.sleep(0.005)

    return None

def parse_frame(frames):
    if not check_checksum(frames):
        print("❌ Bad checksum")
        return None

    data = {}

    for line in frames:
        if b"\t" not in line:
            continue

        if line[:len('Checksum')] != b'Checksum':
            text = line.decode("ascii", "ignore")
            
            key, val = text.split("\t", 1)
            val = val.strip()  # removes the random \r\n from load

            if key in REMOVE_KEYS:
                continue

            data[key] = normalize(key, val)

    return data


# ---------------- MAIN LOOP ----------------
print("[+] VE.Direct running")

while True:
    frames = read_frame()
    if not frames:
        continue

    parsed = parse_frame(frames)
    if not parsed:
        continue

    js = json.dumps(parsed)
    print(js)
    print(len(js))
    uart_out.write(js + "\n")
    
    with open("dados_corrida_testing.txt", "a", encoding="utf-8") as f:
        f.write(js + "\n")
    led.on()
    time.sleep(0.5)
    led.off()
    led.on()
    time.sleep(0.5)
    led.off()

    
    time.sleep(10)
