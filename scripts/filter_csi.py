import os
import pandas as pd
import numpy as np
from scipy.signal import butter, filtfilt

# Path Configurations
RAW_DATA_DIR = '../data/'
FILTERED_DATA_DIR = os.path.join(RAW_DATA_DIR, 'filtered')

# Sampling parameters
FS = 40.0  
LOWCUT = 0.5   
HIGHCUT = 10.0 

def butter_bandpass(lowcut, highcut, fs, order=4):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return b, a

def clean_socket_noise(df, cols):
    initial_rows = len(df)
    df = df.loc[(df[cols] != 0).any(axis=1)]
    df = df.loc[df[cols].std(axis=1) > 1e-5]
    dropped_rows = initial_rows - len(df)
    if dropped_rows > 0:
        print(f"   [Socket Shield] Cleaned out {dropped_rows} corrupted power dropout packets.")
    return df

def apply_filter(dataframe, b, a):
    cols_to_filter = [col for col in dataframe.columns if 'subcarrier' in col.lower() or col.isdigit()]
    if not cols_to_filter:
        cols_to_filter = list(dataframe.select_dtypes(include=[np.number]).columns)
        for label in ['label', 'state', 'timestamp', 'id']:
            if label in cols_to_filter:
                cols_to_filter.remove(label)

    dataframe = clean_socket_noise(dataframe, cols_to_filter)
    filtered_df = dataframe.copy()
    
    for col in cols_to_filter:
        filtered_df[col] = filtfilt(b, a, dataframe[col].values)
        
    return filtered_df

def main():
    if not os.path.exists(FILTERED_DATA_DIR):
        os.makedirs(FILTERED_DATA_DIR)

    # Get list of raw files
    raw_files = sorted([f for f in os.listdir(RAW_DATA_DIR) if f.endswith('.csv')])
    
    if not raw_files:
        print("No raw CSV datasets found in data/ to process.")
        return

    print("\n=== Available Raw Datasets ===")
    for idx, file_name in enumerate(raw_files):
        print(f"[{idx}] {file_name}")
    print(f"[{len(raw_files)}] * FILTER ALL FILES *")
    
    # User Input Selection Loop
    try:
        choice = int(input(f"\nEnter the file number to process (0 to {len(raw_files)}): "))
        if choice < 0 or choice > len(raw_files):
            print("Invalid selection. Exiting.")
            return
    except ValueError:
        print("Please enter a valid integer number. Exiting.")
        return

    # Determine targeted files
    files_to_process = []
    if choice == len(raw_files):
        files_to_process = raw_files
        print("\n--- Starting Full Dataset Refiltration Pipeline ---")
    else:
        files_to_process = [raw_files[choice]]
        print(f"\n--- Starting Targeted Filtration for: {raw_files[choice]} ---")

    b, a = butter_bandpass(LOWCUT, HIGHCUT, FS, order=4)
    
    for file_name in files_to_process:
        raw_path = os.path.join(RAW_DATA_DIR, file_name)
        filtered_path = os.path.join(FILTERED_DATA_DIR, file_name)
        
        print(f"Processing: {file_name}...")
        try:
            df = pd.read_csv(raw_path)
            processed_df = apply_filter(df, b, a)
            processed_df.to_csv(filtered_path, index=False)
            print(f"Successfully saved to: {filtered_path}\n")
        except Exception as e:
            print(f"Failed to process {file_name}. Error: {e}\n")
            
    print("Execution complete.")

if __name__ == '__main__':
    main()
