"""
AI Server Implementation for Anomaly Detection and Decision Making

Three independent AI servers using PyTorch neural networks:
- AI Server 1: Autoencoder (Unsupervised Anomaly Detection)
- AI Server 2: Deep Autoencoder (Unsupervised Anomaly Detection)
- AI Server 3: Feedforward Classifier (Supervised Learning)
"""

import os
import numpy as np
import torch
import torch.nn as nn
from typing import Dict, Tuple
from config import AI_CONFIG, DECISION_NORMAL, DECISION_REROUTE, DECISION_BLOCK, DECISION_THROTTLE, BASE_DIR
from logger import delta_logger


# ============================================================================
# PyTorch Model Definitions
# ============================================================================

class Autoencoder(nn.Module):
    """Simple Autoencoder for anomaly detection (AI Server 1)"""
    
    def __init__(self, input_dim: int, latent_dim: int = 16):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 32),
            nn.ReLU(),
            nn.Linear(32, latent_dim),
            nn.ReLU()
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 32),
            nn.ReLU(),
            nn.Linear(32, input_dim)
        )
    
    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded


class DeepAutoencoder(nn.Module):
    """Deeper Autoencoder for anomaly detection (AI Server 2)"""
    
    def __init__(self, input_dim: int, latent_dim: int = 8):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 48),
            nn.LeakyReLU(0.1),
            nn.Dropout(0.1),
            nn.Linear(48, 24),
            nn.LeakyReLU(0.1),
            nn.Linear(24, latent_dim)
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 24),
            nn.LeakyReLU(0.1),
            nn.Linear(24, 48),
            nn.LeakyReLU(0.1),
            nn.Linear(48, input_dim)
        )
    
    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)
        return decoded


class NeuralClassifier(nn.Module):
    """Feedforward neural network for classification (AI Server 3)"""
    
    def __init__(self, input_dim: int, num_classes: int = 2):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_dim, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, num_classes)
        )
    
    def forward(self, x):
        return self.network(x)


# ============================================================================
# AI Server Base Class
# ============================================================================

class AIServerBase:
    """Base class for PyTorch-based AI servers"""
    
    def __init__(self, server_name: str, input_dim: int = 64):
        self.server_name = server_name
        self.input_dim = input_dim
        self.is_trained = False
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_path = BASE_DIR / "src" / "models" / f"{server_name.lower().replace(' ', '_').replace('-', '_')}.pt"
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        delta_logger.info(f"{self.server_name} initialized (device: {self.device})")
    
    def save_model(self):
        """Save trained model to disk"""
        if self.model and self.is_trained:
            try:
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'input_dim': self.input_dim,
                    'is_trained': self.is_trained
                }, self.model_path)
                delta_logger.info(f"Saved {self.server_name} model to {self.model_path}")
            except Exception as e:
                delta_logger.error(f"Failed to save model: {e}")

    def load_model(self) -> bool:
        """Load model from disk if exists"""
        if os.path.exists(self.model_path):
            try:
                checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
                self.input_dim = checkpoint.get('input_dim', self.input_dim)
                self._init_model()
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.to(self.device)
                self.model.eval()
                self.is_trained = True
                delta_logger.info(f"Loaded {self.server_name} model from {self.model_path}")
                return True
            except Exception as e:
                delta_logger.error(f"Failed to load model: {e}")
        return False
    
    def _init_model(self):
        """Initialize the model architecture (override in subclasses)"""
        raise NotImplementedError
    
    def train(self, X: np.ndarray, y: np.ndarray = None):
        """Train the model (override in subclasses)"""
        raise NotImplementedError
    
    def predict(self, features: np.ndarray) -> Tuple[str, float]:
        """Make a prediction (override in subclasses)"""
        raise NotImplementedError

    def propose_decision(self, metrics: Dict) -> Dict:
        """Analyze metrics and propose a decision"""
        if "features" in metrics:
            features = np.array(metrics["features"]).reshape(1, -1)
        else:
            features = self._extract_features_fallback(metrics)
            
        decision, score = self.predict(features)
        
        return {
            "decision": decision,
            "metadata": {
                "server": self.server_name,
                "score": float(score),
                "target": metrics.get("target", "network")
            }
        }
    
    def _extract_features_fallback(self, metrics: Dict) -> np.ndarray:
        """Create a dummy feature vector for simulation compatibility"""
        vec = np.zeros((1, self.input_dim))
        vec[0, 0] = metrics.get("latency", 0)
        vec[0, 1] = metrics.get("bandwidth", 0)
        vec[0, 2] = metrics.get("packet_loss", 0)
        return vec


# ============================================================================
# AI Server Implementations
# ============================================================================

class AIServer1(AIServerBase):
    """AI Server 1: Autoencoder (Unsupervised Anomaly Detection)"""
    
    def __init__(self, input_dim: int = 64):
        super().__init__(AI_CONFIG["server1"]["name"], input_dim)
        self.threshold = None  # Learned during training
        self._init_model()
    
    def _init_model(self):
        self.model = Autoencoder(self.input_dim, latent_dim=16)
        self.model.to(self.device)
    
    def train(self, X: np.ndarray, y: np.ndarray = None, epochs: int = 50, lr: float = 0.001):
        """Train autoencoder on normal data for anomaly detection"""
        delta_logger.info(f"Training {self.server_name} on {X.shape} samples for {epochs} epochs...")
        
        self._init_model()
        self.model.train()
        
        X_tensor = torch.FloatTensor(X).to(self.device)
        dataset = torch.utils.data.TensorDataset(X_tensor)
        loader = torch.utils.data.DataLoader(dataset, batch_size=64, shuffle=True)
        
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        
        for epoch in range(epochs):
            total_loss = 0
            for batch in loader:
                x = batch[0]
                optimizer.zero_grad()
                output = self.model(x)
                loss = criterion(output, x)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
            
            if (epoch + 1) % 10 == 0:
                delta_logger.debug(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(loader):.4f}")
        
        # Calculate threshold as mean + 2*std of reconstruction errors
        self.model.eval()
        with torch.no_grad():
            recon = self.model(X_tensor)
            errors = torch.mean((X_tensor - recon) ** 2, dim=1).cpu().numpy()
            self.threshold = np.mean(errors) + 2 * np.std(errors)
        
        self.is_trained = True
        self.save_model()
    
    def save_model(self):
        if self.model and self.is_trained:
            try:
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'input_dim': self.input_dim,
                    'threshold': self.threshold,
                    'is_trained': self.is_trained
                }, self.model_path)
                delta_logger.info(f"Saved {self.server_name} model to {self.model_path}")
            except Exception as e:
                delta_logger.error(f"Failed to save model: {e}")

    def load_model(self) -> bool:
        if os.path.exists(self.model_path):
            try:
                checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
                self.input_dim = checkpoint.get('input_dim', self.input_dim)
                self.threshold = checkpoint.get('threshold', 0.5)
                self._init_model()
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.to(self.device)
                self.model.eval()
                self.is_trained = True
                delta_logger.info(f"Loaded {self.server_name} model from {self.model_path}")
                return True
            except Exception as e:
                delta_logger.error(f"Failed to load model: {e}")
        return False
    
    def predict(self, features: np.ndarray) -> Tuple[str, float]:
        if not self.is_trained:
            if not self.load_model():
                return DECISION_NORMAL, 0.0
        
        self.model.eval()
        with torch.no_grad():
            x = torch.FloatTensor(features).to(self.device)
            recon = self.model(x)
            error = torch.mean((x - recon) ** 2).item()
        
        # Normalize score
        score = error / (self.threshold if self.threshold else 1.0)
        
        if error > self.threshold:
            if score > 1.5:
                return DECISION_BLOCK, min(score, 1.0)
            return DECISION_REROUTE, min(score, 1.0)
        
        return DECISION_NORMAL, min(score, 1.0)


class AIServer2(AIServerBase):
    """AI Server 2: Deep Autoencoder (Unsupervised Anomaly Detection)"""
    
    def __init__(self, input_dim: int = 64):
        super().__init__(AI_CONFIG["server2"]["name"], input_dim)
        self.threshold = None
        self._init_model()
    
    def _init_model(self):
        self.model = DeepAutoencoder(self.input_dim, latent_dim=8)
        self.model.to(self.device)
    
    def train(self, X: np.ndarray, y: np.ndarray = None, epochs: int = 50, lr: float = 0.001):
        """Train deep autoencoder on normal data"""
        delta_logger.info(f"Training {self.server_name} on {X.shape} samples for {epochs} epochs...")
        
        self._init_model()
        self.model.train()
        
        X_tensor = torch.FloatTensor(X).to(self.device)
        dataset = torch.utils.data.TensorDataset(X_tensor)
        loader = torch.utils.data.DataLoader(dataset, batch_size=64, shuffle=True)
        
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        
        for epoch in range(epochs):
            total_loss = 0
            for batch in loader:
                x = batch[0]
                optimizer.zero_grad()
                output = self.model(x)
                loss = criterion(output, x)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
        
        # Calculate threshold
        self.model.eval()
        with torch.no_grad():
            recon = self.model(X_tensor)
            errors = torch.mean((X_tensor - recon) ** 2, dim=1).cpu().numpy()
            self.threshold = np.mean(errors) + 2 * np.std(errors)
        
        self.is_trained = True
        self.save_model()
    
    def save_model(self):
        if self.model and self.is_trained:
            try:
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'input_dim': self.input_dim,
                    'threshold': self.threshold,
                    'is_trained': self.is_trained
                }, self.model_path)
                delta_logger.info(f"Saved {self.server_name} model to {self.model_path}")
            except Exception as e:
                delta_logger.error(f"Failed to save model: {e}")

    def load_model(self) -> bool:
        if os.path.exists(self.model_path):
            try:
                checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
                self.input_dim = checkpoint.get('input_dim', self.input_dim)
                self.threshold = checkpoint.get('threshold', 0.5)
                self._init_model()
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.to(self.device)
                self.model.eval()
                self.is_trained = True
                delta_logger.info(f"Loaded {self.server_name} model from {self.model_path}")
                return True
            except Exception as e:
                delta_logger.error(f"Failed to load model: {e}")
        return False
    
    def predict(self, features: np.ndarray) -> Tuple[str, float]:
        if not self.is_trained:
            if not self.load_model():
                return DECISION_NORMAL, 0.0
        
        self.model.eval()
        with torch.no_grad():
            x = torch.FloatTensor(features).to(self.device)
            recon = self.model(x)
            error = torch.mean((x - recon) ** 2).item()
        
        score = error / (self.threshold if self.threshold else 1.0)
        
        if error > self.threshold:
            return DECISION_THROTTLE, min(score, 1.0)
        
        return DECISION_NORMAL, min(score, 1.0)


class AIServer3(AIServerBase):
    """AI Server 3: Neural Classifier (Supervised Learning)"""
    
    def __init__(self, input_dim: int = 64, num_classes: int = 2):
        super().__init__(AI_CONFIG["server3"]["name"], input_dim)
        self.num_classes = num_classes
        self._init_model()
    
    def _init_model(self):
        self.model = NeuralClassifier(self.input_dim, self.num_classes)
        self.model.to(self.device)
    
    def train(self, X: np.ndarray, y: np.ndarray, epochs: int = 30, lr: float = 0.001):
        """Train neural classifier on labeled data"""
        if y is None:
            delta_logger.warning(f"{self.server_name} requires labels for training!")
            return
        
        # Determine number of classes
        self.num_classes = len(np.unique(y))
        self._init_model()
        
        delta_logger.info(f"Training {self.server_name} on {X.shape} samples ({self.num_classes} classes) for {epochs} epochs...")
        
        self.model.train()
        
        X_tensor = torch.FloatTensor(X).to(self.device)
        y_tensor = torch.LongTensor(y.astype(int)).to(self.device)
        dataset = torch.utils.data.TensorDataset(X_tensor, y_tensor)
        loader = torch.utils.data.DataLoader(dataset, batch_size=64, shuffle=True)
        
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.CrossEntropyLoss()
        
        for epoch in range(epochs):
            total_loss = 0
            correct = 0
            total = 0
            for x, labels in loader:
                optimizer.zero_grad()
                output = self.model(x)
                loss = criterion(output, labels)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
                
                _, predicted = torch.max(output, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
            
            if (epoch + 1) % 10 == 0:
                acc = 100 * correct / total
                delta_logger.debug(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(loader):.4f}, Acc: {acc:.2f}%")
        
        self.is_trained = True
        self.save_model()
    
    def save_model(self):
        if self.model and self.is_trained:
            try:
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'input_dim': self.input_dim,
                    'num_classes': self.num_classes,
                    'is_trained': self.is_trained
                }, self.model_path)
                delta_logger.info(f"Saved {self.server_name} model to {self.model_path}")
            except Exception as e:
                delta_logger.error(f"Failed to save model: {e}")

    def load_model(self) -> bool:
        if os.path.exists(self.model_path):
            try:
                checkpoint = torch.load(self.model_path, map_location=self.device, weights_only=False)
                self.input_dim = checkpoint.get('input_dim', self.input_dim)
                self.num_classes = checkpoint.get('num_classes', 2)
                self._init_model()
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.model.to(self.device)
                self.model.eval()
                self.is_trained = True
                delta_logger.info(f"Loaded {self.server_name} model from {self.model_path}")
                return True
            except Exception as e:
                delta_logger.error(f"Failed to load model: {e}")
        return False
    
    def predict(self, features: np.ndarray) -> Tuple[str, float]:
        if not self.is_trained:
            if not self.load_model():
                return DECISION_NORMAL, 0.0
        
        self.model.eval()
        with torch.no_grad():
            x = torch.FloatTensor(features).to(self.device)
            output = self.model(x)
            probs = torch.softmax(output, dim=1)
            pred_class = torch.argmax(probs, dim=1).item()
            confidence = probs[0, pred_class].item()
        
        # Class 0 = BENIGN/Normal
        if pred_class == 0:
            return DECISION_NORMAL, confidence
        
        # Attack classes
        if confidence > 0.8:
            return DECISION_BLOCK, confidence
        elif confidence > 0.6:
            return DECISION_REROUTE, confidence
        else:
            return DECISION_THROTTLE, confidence
