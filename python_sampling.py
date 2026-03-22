import csv
import numpy as np
import wave
import time
import struct
import serial
import serial.tools.list_ports
import math


def extract_adc_value(text_line):
    try:
        parts = text_line.split("=")

        if len(parts) == 2:
            adc_raw = int(parts[1].strip())
            return adc_raw
        else:
            return None

    except ValueError:
        return None
    

def adc_to_ml(adc_value):

    v_amp = adc_value * (3.3 / 4095.0)

    v_in = (v_amp + 4.127) / 4.433

    v_sig = v_in * 2.0

    ml = (v_sig - 3.2158) / -0.0188

    if ml < 0:
        ml = 0.0

    predicted_ml = ml
    if ml > 30:
        predicted_ml = 5.392 * math.exp(0.0581 * ml)   
        print(f"actual ml: {ml}")

    return min(predicted_ml,60)


def main():

    devices = serial.tools.list_ports.comports()

    for device in devices:
        device_split = str(device).split()
        if(device_split[2] == "STMicroelectronics"):
            STM32_serial_port = device_split[0]
            print("STM Detected on port:", STM32_serial_port)

    baud_rate = 115200
    ser = serial.Serial(STM32_serial_port, baud_rate, timeout=1)

    SAMPLE_RATE = 8500

    volumes = []   # store the 40 volume readings

    try:
        print("\Reading volume from 40 samples:")
        for i in range(40):

            raw_data = ser.readline()

            if raw_data:

                adc_string = raw_data.decode('utf-8').strip()

                adc_value = extract_adc_value(adc_string)

                if adc_value is not None:

                    volume = adc_to_ml(adc_value)
                    
                    print(f"reading {i+1}")
                    print(f"{adc_string} | Calculated Volume: {volume:.1f} ml")

                    volumes.append(volume)   # save value

        # Calculate average after collecting 40 samples
        if len(volumes) > 0:
            avg_volume = np.mean(volumes)
            print("\nAverage Volume from 40 samples:")
            print(f"{avg_volume:.2f} ml")

    except KeyboardInterrupt:
        print("\nExited.")
        ser.close()
    
if __name__ == "__main__":
    main()