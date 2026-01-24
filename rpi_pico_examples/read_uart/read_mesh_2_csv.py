import time
import sys
from datetime import datetime
from pubsub import pub
from meshtastic.serial_interface import SerialInterface
from meshtastic import portnums_pb2
import json
import os

# Change me to the proper port!
serial_port = '/dev/ttyACM0'

def get_node_info(serial_port):
    print("Initializing SerialInterface to get node info...")
    local = SerialInterface(serial_port)
    node_info = local.nodes
    local.close()
    print("Node info retrieved.")
    return node_info

def parse_node_info(node_info):
    print("Parsing node info...")
    nodes = []
    for node_id, node in node_info.items():
        nodes.append({
            'num': node_id,
            'user': {
                'shortName': node.get('user', {}).get('shortName', 'Unknown')
            }
        })
    print("Node info parsed.")
    return nodes

def on_receive(packet, interface, node_list):
    try:
        if packet['decoded']['portnum'] == 'TEXT_MESSAGE_APP':
            raw_message = packet['decoded']['payload'].decode('utf-8')
            fromnum = packet['fromId']

            shortname = next(
                (node['user']['shortName'] for node in node_list if node['num'] == fromnum),
                'Unknown'
            )

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            print(f"[{timestamp}] <{shortname}>: {raw_message}")

            # Try parsing JSON
            try:
                data = json.loads(raw_message)
            except json.JSONDecodeError:
                return  # Not JSON, ignore or handle elsewhere

            # CSV setup
            filename = f"../grafana/data/in/{shortname}.csv"
            headers = ["time", "PPV", "VPV", "I", "IL", "V", "CS"]

            file_exists = os.path.exists(filename)

            with open(filename, "a", encoding="utf-8") as f:
                # Write header ONLY if file does not exist
                if not file_exists:
                    f.write(",".join(headers) + "\n")

                # Build CSV row (empty if key missing)
                row = [
                    timestamp,
                    str(data.get("PPV", "")),
                    str(data.get("VPV", "")),
                    str(data.get("I", "")),
                    str(data.get("V", "")),
                    str(data.get("CS", "")),
                ]

                f.write(",".join(row) + "\n")

    except (KeyError, UnicodeDecodeError):
        pass

def main():
    print(f"Using serial port: {serial_port}")

    # Retrieve and parse node information
    node_info = get_node_info(serial_port)
    node_list = parse_node_info(node_info)

    # Print node list for debugging
    print("Node List:")
    for node in node_list:
        print(node)

    # Subscribe the callback function to message reception
    def on_receive_wrapper(packet, interface):
        on_receive(packet, interface, node_list)

    pub.subscribe(on_receive_wrapper, "meshtastic.receive")
    print("Subscribed to meshtastic.receive")

    # Set up the SerialInterface for message listening
    local = SerialInterface(serial_port)
    print("SerialInterface setup for listening.")

    # Keep the script running to listen for messages
    try:
        while True:
            sys.stdout.flush()
            time.sleep(0.5)  # Sleep to reduce CPU usage
    except KeyboardInterrupt:
        print("Script terminated by user")
        local.close()

if __name__ == "__main__":
    main()
