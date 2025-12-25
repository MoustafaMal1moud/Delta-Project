"""
Delta Project - Pre-Flight Validation Script

Validates that the system is ready to run before starting the main server.
Checks dependencies, configuration, PyTorch availability, and optional integrations.
"""

import sys
import os
import importlib
from pathlib import Path
from typing import Tuple, Callable

# Initialize colorama for Windows color support
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    GREEN = Fore.GREEN
    RED = Fore.RED
    YELLOW = Fore.YELLOW
    CYAN = Fore.CYAN
    RESET = Style.RESET_ALL
    BOLD = Style.BRIGHT
except ImportError:
    GREEN = RED = YELLOW = CYAN = RESET = BOLD = ''

# ASCII Fallbacks for Windows compatibility (always used to be safe)
PASS_ICON = "[PASS]"
FAIL_ICON = "[FAIL]"
WARN_ICON = "[WARN]"


class PreflightValidator:
    """Validates system readiness for Delta Project"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.passed = 0
        self.failed = 0
    
    def check(self, name: str, func: Callable[[], Tuple[bool, str]]) -> bool:
        """Run a critical validation check"""
        print(f"  Checking {name}... ", end='', flush=True)
        try:
            result, message = func()
            if result:
                print(f"{GREEN}{PASS_ICON}{RESET} {message}")
                self.passed += 1
                return True
            else:
                print(f"{RED}{FAIL_ICON}{RESET}")
                self.errors.append(f"{name}: {message}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"{RED}{FAIL_ICON}{RESET}")
            self.errors.append(f"{name}: {str(e)}")
            self.failed += 1
            return False
    
    def warn(self, name: str, func: Callable[[], Tuple[bool, str]]) -> bool:
        """Run a non-critical check (warning only)"""
        print(f"  Checking {name}... ", end='', flush=True)
        try:
            result, message = func()
            if result:
                print(f"{GREEN}{PASS_ICON}{RESET} {message}")
            else:
                print(f"{YELLOW}{WARN_ICON}{RESET} {message}")
                self.warnings.append(f"{name}: {message}")
            return result
        except Exception as e:
            print(f"{YELLOW}{WARN_ICON}{RESET}")
            self.warnings.append(f"{name}: {str(e)}")
            return False
    
    def print_summary(self) -> bool:
        """Print validation summary and return success status"""
        print(f"\n{BOLD}{'='*70}{RESET}")
        print(f"{BOLD}Validation Summary{RESET}")
        print(f"{'='*70}")
        print(f"  Passed:   {GREEN}{self.passed}{RESET}")
        print(f"  Failed:   {RED}{self.failed}{RESET}")
        print(f"  Warnings: {YELLOW}{len(self.warnings)}{RESET}")
        
        if self.errors:
            print(f"\n{RED}{BOLD}ERRORS:{RESET}")
            for error in self.errors:
                print(f"  {RED}{FAIL_ICON}{RESET} {error}")
        
        if self.warnings:
            print(f"\n{YELLOW}{BOLD}WARNINGS:{RESET}")
            for warning in self.warnings:
                print(f"  {YELLOW}{WARN_ICON}{RESET} {warning}")
        
        print(f"\n{'='*70}\n")
        
        if self.failed == 0:
            print(f"{GREEN}{BOLD}{PASS_ICON} System is ready to run!{RESET}\n")
            return True
        else:
            print(f"{RED}{BOLD}{FAIL_ICON} System has {self.failed} critical error(s). Please fix before running.{RESET}\n")
            return False


# ==============================================================================
# Core System Checks
# ==============================================================================

def check_python_version() -> Tuple[bool, str]:
    """Verify Python version >= 3.10"""
    version = sys.version_info
    version_str = f"Python {version.major}.{version.minor}.{version.micro}"
    if version.major >= 3 and version.minor >= 10:
        return True, version_str
    return False, f"{version_str} < 3.10"


def check_pytorch() -> Tuple[bool, str]:
    """Check PyTorch installation"""
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        device = "CUDA" if cuda_available else "CPU"
        return True, f"PyTorch {torch.__version__} ({device})"
    except ImportError:
        return False, "PyTorch not installed (pip install torch)"


def check_required_modules() -> Tuple[bool, str]:
    """Check all required Python modules"""
    required = ['flask', 'numpy', 'sklearn', 'requests', 'pandas', 'torch', 'joblib']
    missing = []
    for module in required:
        try:
            importlib.import_module(module)
        except ImportError:
            missing.append(module)
    if not missing:
        return True, "All required modules installed"
    return False, f"Missing: {', '.join(missing)}"


def check_src_directory() -> Tuple[bool, str]:
    """Verify src directory exists"""
    src_path = Path('src')
    if src_path.exists() and src_path.is_dir():
        return True, "src/ directory found"
    return False, "src/ directory not found"


def check_config_file() -> Tuple[bool, str]:
    """Verify config.py exists"""
    config_path = Path('src/config.py')
    if config_path.exists():
        return True, "config.py found"
    return False, "config.py not found"


def check_core_modules() -> Tuple[bool, str]:
    """Verify core Python modules can be imported"""
    sys.path.insert(0, 'src')
    required = ['sra_core', 'ai_server', 'network_monitor', 'decision_executor', 'config', 'logger']
    missing = []
    for module in required:
        try:
            importlib.import_module(module)
        except ImportError as e:
            missing.append(f"{module} ({e})")
    if not missing:
        return True, "All core modules loadable"
    return False, f"Import errors: {', '.join(missing)}"


def check_logs_directory() -> Tuple[bool, str]:
    """Verify logs directory exists or can be created"""
    logs_path = Path('logs')
    if logs_path.exists() and logs_path.is_dir():
        return True, "logs/ exists"
    try:
        logs_path.mkdir(exist_ok=True)
        return True, "logs/ created"
    except Exception as e:
        return False, f"Cannot create logs/: {e}"


def check_models_directory() -> Tuple[bool, str]:
    """Check if trained models exist"""
    models_path = Path('src/models')
    if not models_path.exists():
        models_path.mkdir(parents=True, exist_ok=True)
        return True, "src/models/ created (no pre-trained models)"
    
    model_files = list(models_path.glob('*.pt'))
    if model_files:
        return True, f"{len(model_files)} PyTorch model(s) found"
    return True, "src/models/ exists (no pre-trained models)"


def check_port_availability() -> Tuple[bool, str]:
    """Check if configured port is available"""
    import socket
    try:
        from config import SERVER_CONFIG
        port = SERVER_CONFIG['port']
    except:
        port = 5000
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(('127.0.0.1', port))
            return True, f"Port {port} available"
        except OSError:
            return False, f"Port {port} in use"


# ==============================================================================
# Optional Integration Checks
# ==============================================================================

def check_gns3_integration() -> Tuple[bool, str]:
    """Check if GNS3 is configured and reachable"""
    try:
        from config import GNS3_CONFIG
        if not GNS3_CONFIG.get('enabled', False):
            return True, "Disabled (optional)"
        
        import requests
        url = GNS3_CONFIG['server_url']
        resp = requests.get(f"{url}/v2/version", timeout=2)
        if resp.status_code == 200:
            version = resp.json().get('version', 'unknown')
            return True, f"Connected (v{version})"
        return False, f"Server returned {resp.status_code}"
    except ImportError:
        return False, "gns3fy not installed"
    except Exception as e:
        return False, f"Not reachable: {e}"


def check_sdn_integration() -> Tuple[bool, str]:
    """Check if SDN controller is configured and reachable"""
    try:
        from config import SDN_CONFIG
        if not SDN_CONFIG.get('enabled', False):
            return True, "Disabled (optional)"
        
        import requests
        url = SDN_CONFIG['ryu_url']
        resp = requests.get(f"{url}/stats/switches", timeout=2)
        if resp.status_code == 200:
            switches = len(resp.json())
            return True, f"Connected ({switches} switches)"
        return False, f"Controller returned {resp.status_code}"
    except ImportError:
        return False, "os-ken not installed"
    except Exception as e:
        return False, f"Not reachable: {e}"


def check_dataset() -> Tuple[bool, str]:
    """Check if training dataset exists"""
    dataset_path = Path('ml/dataset')
    if not dataset_path.exists():
        return True, "Not found (training will fail)"
    
    x_files = list(dataset_path.glob('*/X_train.csv'))
    if x_files:
        return True, f"{len(x_files)} dataset partition(s)"
    return True, "Empty (training will fail)"


# ==============================================================================
# Main Entry Point
# ==============================================================================

def main():
    """Run pre-flight validation"""
    print(f"\n{BOLD}{'='*70}{RESET}")
    print(f"{BOLD}Delta Project - Pre-Flight Validation{RESET}")
    print(f"{'='*70}\n")
    
    validator = PreflightValidator()
    
    # Core System Checks
    print(f"{CYAN}{BOLD}Core System Checks:{RESET}")
    validator.check("Python version", check_python_version)
    validator.check("PyTorch", check_pytorch)
    validator.check("Required modules", check_required_modules)
    validator.check("Source directory", check_src_directory)
    validator.check("Configuration file", check_config_file)
    validator.check("Core modules", check_core_modules)
    validator.check("Logs directory", check_logs_directory)
    validator.check("Models directory", check_models_directory)
    validator.check("Server port", check_port_availability)
    
    # Optional Integration Checks
    print(f"\n{CYAN}{BOLD}Optional Integration Checks:{RESET}")
    validator.warn("GNS3 integration", check_gns3_integration)
    validator.warn("SDN controller", check_sdn_integration)
    validator.warn("Training dataset", check_dataset)
    
    if validator.print_summary():
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
