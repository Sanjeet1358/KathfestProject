import serial
import csv
import os
import sys

SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200

# 1. Ask the user for the file name before initializing the serial stream
file_input = input("Enter the name for this session (e.g., empty_room, sitting, walking): ").strip()
if not file_input.endswith('.csv'):
    file_input += '.csv'

# Set path directly to your data directory
OUTPUT_FILE = f"../data/{file_input}"

print(f"\nTarget file configured: {OUTPUT_FILE}")
print(f"Connecting to ESP32 Receiver on {SERIAL_PORT}...")

total_captured = 0  # Counter for final summary

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print("Connected! Streaming data silently. (Press Ctrl+C to stop evaluation)\n")
    
    while True:
        if ser.in_waiting > 0:
            raw_line = ser.readline()
            try:
                line = raw_line.decode('utf-8', errors='ignore').strip()
                
                if "CSI_DATA" in line and "[" in line:
                    matrix_part = line.split('[')[1].split(']')[0]
                    csi_subcarriers = [int(x) for x in matrix_part.split(' ') if x]
                    
                    if len(csi_subcarriers) > 0:
                        file_exists = os.path.isfile(OUTPUT_FILE)
                        with open(OUTPUT_FILE, mode='a', newline='') as f:
                            writer = csv.writer(f)
                            if not file_exists:
                                writer.writerow([f"subcarrier_{i}" for i in range(len(csi_subcarriers))])
                            writer.writerow(csi_subcarriers)
                        
                        total_captured += 1
                        
                        # 2. Print status update messages only after every 100 successful captures
                        if total_captured % 100 == 0:
                            print(f"Checkpoint: Successfully recorded {total_captured} rows into {file_input}...")
                            sys.stdout.flush()
                            
            except Exception:
                continue

except KeyboardInterrupt:
    # 3. Print the absolute total number of lines saved at the end of the script execution
    print("\n" + "="*50)
    print("DATA COLLECTION HALTED")
    print(f"Successfully finalized file: {file_input}")
    print(f"Total rows logged during this session: {total_captured}")
    print("="*50 + "\n")
    
    if 'ser' in locals() and ser.is_open:
        ser.close()
except Exception as e:
    print(f"\nAn error occurred: {e}")
