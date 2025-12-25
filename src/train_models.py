"""
PyTorch Model Training Pipeline - Production Ready

Trains 3 AI servers on the CIC-IDS2017 dataset using PyTorch.
Includes:
- Data loading and preprocessing
- Feature normalization with StandardScaler
- Model training with progress logging
- Model persistence for inference
"""

import os
import sys
import glob
import argparse
import pandas as pd
import numpy as np
import torch
from pathlib import Path
from typing import Tuple, Optional
from sklearn.preprocessing import StandardScaler
import joblib
import warnings

# Add src to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from ai_server import AIServer1, AIServer2, AIServer3
from config import BASE_DIR, MODELS_DIR
from logger import delta_logger

# Suppress warnings
warnings.filterwarnings('ignore')


def load_data(
    dataset_path: Optional[Path] = None,
    limit_per_file: int = 50000
) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
    """
    Load and concatenate training data from all dataset folders.
    
    Args:
        dataset_path: Base path to dataset folder (default: BASE_DIR/ml/dataset)
        limit_per_file: Maximum rows to load per file (for memory management)
    
    Returns:
        Tuple of (X, y) numpy arrays, or (None, None) if loading fails
    """
    dataset_base = dataset_path or (BASE_DIR / "ml" / "dataset")
    x_files = sorted(glob.glob(str(dataset_base / "*" / "X_train.csv")))
    y_files = sorted(glob.glob(str(dataset_base / "*" / "y_train.csv")))
    
    if not x_files:
        delta_logger.error(f"No dataset files found in {dataset_base}")
        return None, None
    
    delta_logger.info(f"Found {len(x_files)} dataset partitions.")
    
    X_list = []
    y_list = []
    
    for x_path, y_path in zip(x_files, y_files):
        folder_name = os.path.basename(os.path.dirname(x_path))
        delta_logger.info(f"Loading {folder_name}...")
        try:
            X_df = pd.read_csv(x_path, header=None, nrows=limit_per_file)
            y_df = pd.read_csv(y_path, header=None, nrows=limit_per_file)
            X_list.append(X_df)
            y_list.append(y_df)
        except Exception as e:
            delta_logger.error(f"Error reading {x_path}: {e}")
    
    if not X_list:
        delta_logger.error("No data loaded!")
        return None, None
    
    X_combined = pd.concat(X_list, ignore_index=True)
    y_combined = pd.concat(y_list, ignore_index=True)
    
    # Clean data: handle NaNs, Infs, and non-numeric values
    delta_logger.info("Cleaning data (NaNs/Infs/Strings)...")
    X_combined = X_combined.apply(pd.to_numeric, errors='coerce')
    X_combined.replace([np.inf, -np.inf], np.nan, inplace=True)
    
    valid_mask = X_combined.notna().all(axis=1)
    if not valid_mask.all():
        dropped_count = (~valid_mask).sum()
        delta_logger.warning(f"Dropping {dropped_count} rows containing NaN/Inf/Header")
        X_combined = X_combined[valid_mask]
        y_combined = y_combined[valid_mask]
    
    delta_logger.info(f"Total training data shape: {X_combined.shape}")
    
    return X_combined.values, y_combined.values.ravel()


def preprocess_labels(y: np.ndarray) -> np.ndarray:
    """
    Convert string labels to integers.
    
    Maps 'BENIGN' to 0, other labels to sequential integers.
    
    Args:
        y: Array of labels (strings or integers)
    
    Returns:
        Integer-encoded labels
    """
    if len(y) == 0:
        return y
    
    if isinstance(y[0], str):
        delta_logger.info("Encoding labels...")
        unique_labels = np.unique(y)
        delta_logger.info(f"Found labels: {unique_labels}")
        
        if 'BENIGN' in unique_labels:
            label_map = {'BENIGN': 0}
            other_idx = 1
            for label in unique_labels:
                if label != 'BENIGN':
                    label_map[label] = other_idx
                    other_idx += 1
            y_encoded = np.array([label_map[label] for label in y])
            delta_logger.info(f"Mapped {len(label_map)} classes (BENIGN=0)")
        else:
            delta_logger.warning("No 'BENIGN' label found! Assuming 0 is normal.")
            try:
                y_encoded = y.astype(int)
            except ValueError:
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                y_encoded = le.fit_transform(y)
        return y_encoded
    
    return y.astype(int)


def train_all(
    epochs_ae: int = 50,
    epochs_classifier: int = 30,
    limit_per_file: int = 50000
):
    """
    Main training function for all AI servers.
    
    Args:
        epochs_ae: Training epochs for autoencoders (AI Server 1 & 2)
        epochs_classifier: Training epochs for classifier (AI Server 3)
        limit_per_file: Max rows per dataset file
    """
    delta_logger.info("=" * 60)
    delta_logger.info("Starting PyTorch Model Training Pipeline")
    delta_logger.info("=" * 60)
    
    # Check GPU availability
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    delta_logger.info(f"Training device: {device}")
    if device.type == "cuda":
        delta_logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
    
    # 1. Load Data
    X, y = load_data(limit_per_file=limit_per_file)
    if X is None:
        delta_logger.error("Failed to load data. Exiting.")
        return
    
    # 2. Preprocess Labels
    y = preprocess_labels(y)
    
    # 3. Normalize features
    delta_logger.info("Normalizing features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Save scaler for inference
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    scaler_path = MODELS_DIR / "scaler.pkl"
    joblib.dump(scaler, scaler_path)
    delta_logger.info(f"Saved scaler to {scaler_path}")
    
    # 4. Split data for unsupervised vs supervised training
    X_normal = X_scaled[y == 0]
    delta_logger.info(f"Benign samples for unsupervised training: {len(X_normal)}")
    
    input_dim = X_scaled.shape[1]
    num_classes = len(np.unique(y))
    
    delta_logger.info("-" * 60)
    
    # 5. Train AI Server 1 (Autoencoder)
    delta_logger.info("Training AI Server 1 (Autoencoder)...")
    server1 = AIServer1(input_dim=input_dim)
    server1.train(X_normal, epochs=epochs_ae)
    
    delta_logger.info("-" * 60)
    
    # 6. Train AI Server 2 (Deep Autoencoder)
    delta_logger.info("Training AI Server 2 (Deep Autoencoder)...")
    server2 = AIServer2(input_dim=input_dim)
    server2.train(X_normal, epochs=epochs_ae)
    
    delta_logger.info("-" * 60)
    
    # 7. Train AI Server 3 (Neural Classifier)
    delta_logger.info(f"Training AI Server 3 (Neural Classifier, {num_classes} classes)...")
    server3 = AIServer3(input_dim=input_dim, num_classes=num_classes)
    server3.train(X_scaled, y, epochs=epochs_classifier)
    
    delta_logger.info("=" * 60)
    delta_logger.info("PyTorch Training Pipeline Complete!")
    delta_logger.info("=" * 60)


def main():
    """Entry point with command-line argument parsing"""
    parser = argparse.ArgumentParser(description="Train Delta Project AI Models")
    parser.add_argument("--epochs-ae", type=int, default=50,
                        help="Epochs for autoencoder training (default: 50)")
    parser.add_argument("--epochs-classifier", type=int, default=30,
                        help="Epochs for classifier training (default: 30)")
    parser.add_argument("--limit", type=int, default=50000,
                        help="Max rows per dataset file (default: 50000)")
    
    args = parser.parse_args()
    
    train_all(
        epochs_ae=args.epochs_ae,
        epochs_classifier=args.epochs_classifier,
        limit_per_file=args.limit
    )


if __name__ == "__main__":
    main()
