import json
import csv

input_file = 'in/mppt.txt'   # Your input file with JSON lines
output_file = 'out/output.csv'  # CSV output file

# Read JSON lines from the file
with open(input_file, 'r') as f:
    lines = f.readlines()

# Parse each line as JSON
data = [json.loads(line.strip()) for line in lines if line.strip()]

# Write CSV
with open(output_file, 'w', newline='') as f:
    if data:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

print(f"CSV file '{output_file}' has been created successfully.")
