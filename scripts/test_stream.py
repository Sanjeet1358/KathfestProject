import serial
import sys

SERIAL_PORT = '/dev/ttyUSB0'  # Change to /dev/ttyUSB1 if needed
BAUD_RATE = 115200

print(f"--- Opening {SERIAL_PORT} at {BAUD_RATE} baud ---")

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print("Connected! Showing raw output from ESP32 (Press Ctrl+C to stop):\n")
    
    while True:
        if ser.in_waiting > 0:
            raw_line = ser.readline()
            # Decode bytes to text, ignoring any partial/corrupted startup characters
            text = raw_line.decode('utf-8', errors='ignore').strip()
            print(text)
            sys.stdout.flush()

except KeyboardInterrupt:
    print("\nStopping stream test.")
    if 'ser' in locals() and ser.is_open:
        ser.close()
except Exception as e:
    print(f"\nError connecting: {e}")
