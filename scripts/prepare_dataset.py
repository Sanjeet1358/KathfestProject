import os
import pandas as pd
import numpy as np

FILTERED_DATA_DIR = '../data/filtered/'
MODELS_DIR = '../models/'
WINDOW_SIZE = 30
STRIDE = 1

def segment_dataset():
    X_list = []
    y_list = []
    
    if not os.path.exists(FILTERED_DATA_DIR):
        print("Filtered data directory not found! Run filter_csi.py first.")
        return
        
    files = [f for f in os.listdir(FILTERED_DATA_DIR) if f.endswith('.csv')]
    if not files:
        print("No filtered CSV files found inside ../data/filtered/")
        return

    print("--- Segmenting Filtered CSI Data into 30-Frame Windows ---")
    
    for file_name in files:
        if 'empty' in file_name.lower() or 'home' in file_name.lower():
            label = 0  
        elif 'o&m' in file_name.lower():
            label = 1  
        elif 'rf' in file_name.lower():
            label = 2  
        else:
            label = 3  
            
        file_path = os.path.join(FILTERED_DATA_DIR, file_name)
        print(f"Segmenting {file_name} as Class Label {label}...")
        
        try:
            df = pd.read_csv(file_path)
            subcarrier_cols = [c for c in df.columns if c.isdigit() or 'subcarrier' in c.lower()]
            data_matrix = df[subcarrier_cols].to_numpy()
            
            # --- NEW: Z-Score Standardization Per Subcarrier Stream ---
            # This scales the features so mean=0 and standard deviation=1
            mean = np.mean(data_matrix, axis=0)
            std = np.std(data_matrix, axis=0)
            # Prevent divide-by-zero errors if a subcarrier is completely dead/static
            std[std == 0] = 1.0  
            normalized_matrix = (data_matrix - mean) / std
            
            total_rows = normalized_matrix.shape[0]
            if total_rows < WINDOW_SIZE:
                print(f"  Skipping {file_name}: execution duration too short.")
                continue
                
            count = 0
            for start_idx in range(0, total_rows - WINDOW_SIZE + 1, STRIDE):
                end_idx = start_idx + WINDOW_SIZE
                window = normalized_matrix[start_idx:end_idx, :]
                
                X_list.append(window)
                y_list.append(label)
                count += 1
                
            print(f"  Generated {count} scaled windows from this file.")
            
        except Exception as e:
            print(f"  Error parsing {file_name}: {e}")

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)
    
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        
    np.save(os.path.join(MODELS_DIR, 'X_train.npy'), X)
    np.save(os.path.join(MODELS_DIR, 'y_train.npy'), y)
    
    print("\n=== Dataset Array Construction Complete ===")
    print(f"Final Input Matrix Shape (X): {X.shape}")
    print(f"Final Target Label Shape (y): {y.shape}")

if __name__ == '__main__':
    segment_dataset()
