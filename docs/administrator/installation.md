# Installation Guide

This guide provides comprehensive instructions for installing Excel Power Query Extractor in various environments. It covers system requirements, installation methods, and post-installation verification.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Platform-Specific Installation](#platform-specific-installation)
4. [Post-Installation Verification](#post-installation-verification)
5. [Upgrade Procedures](#upgrade-procedures)
6. [Uninstallation](#uninstallation)

## System Requirements

### Minimum Requirements

- **Operating System**: 
  - Windows 10/11
  - macOS 10.15+ (Catalina or later)
  - Linux (Ubuntu 20.04+, CentOS 8+, Debian 11+)
- **Processor**: 2 GHz dual-core or better
- **Memory**: 4 GB RAM (8 GB recommended)
- **Disk Space**: 2 GB free space
- **Python**: 3.9 or higher

### Recommended Requirements

- **Operating System**: Latest stable versions
- **Processor**: Multi-core processor
- **Memory**: 8 GB RAM or more
- **Disk Space**: 5 GB free space (SSD recommended)
- **Python**: 3.11 or higher

### Optional Dependencies

For enhanced functionality:
- **GUI Interface**: CustomTkinter (for GUI support)
- **API Interface**: FastAPI, Uvicorn (for API support)
- **Visualization**: Plotly (for advanced visualizations)
- **Windows Integration**: xlwings, pythonnet (for advanced Excel integration)

## Installation Methods

### Method 1: Using pip (Recommended)

#### Basic Installation

```bash
# Install from PyPI
pip install excel-pq-extractor

# Verify installation
excel-pq-extractor --version
```

#### Installation with Optional Features

```bash
# Install with GUI support
pip install excel-pq-extractor[gui]

# Install with API support
pip install excel-pq-extractor[api]

# Install with visualization support
pip install excel-pq-extractor[visualization]

# Install with Windows-specific features
pip install excel-pq-extractor[windows]

# Install everything
pip install excel-pq-extractor[all]
```

### Method 2: Using Poetry (Development)

```bash
# Clone repository
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Verify installation
excel-pq-extractor --version
```

### Method 3: From Source

```bash
# Clone repository
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor

# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements-dev.txt
```

## Platform-Specific Installation

### Windows Installation

#### Prerequisites

1. Install Python 3.9+ from [python.org](https://python.org)
2. Ensure Python is added to PATH during installation

#### Installation Steps

```bash
# Open Command Prompt as Administrator
# Navigate to desired directory
cd C:\path\to\installation

# Install using pip
pip install excel-pq-extractor[windows]

# For development installation
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor
pip install -e .[windows]
```

#### Windows-Specific Considerations

- For advanced Excel integration, install with `[windows]` extra
- Some features require Microsoft Excel to be installed
- Windows Defender may flag unknown executables; add exceptions if needed

### macOS Installation

#### Prerequisites

1. Install Homebrew (if not already installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. Install Python:
   ```bash
   brew install python
   ```

#### Installation Steps

```bash
# Install using pip
pip3 install excel-pq-extractor

# For GUI support
pip3 install excel-pq-extractor[gui]

# For development installation
git clone https://github.com/excel-pq-extractor/excel-pq-extractor.git
cd excel-pq-extractor
pip3 install -e .
```

#### macOS-Specific Considerations

- Gatekeeper may block unsigned applications; use `--no-quarantine` if needed
- Some GUI features may require additional permissions
- Consider using a virtual environment to avoid conflicts

### Linux Installation

#### Ubuntu/Debian

```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install python3 python3-pip

# Install Excel Power Query Extractor
pip3 install excel-pq-extractor

# For GUI support
pip3 install excel-pq-extractor[gui]
```

#### CentOS/RHEL/Fedora

```bash
# Install Python and pip (Fedora)
sudo dnf install python3 python3-pip

# Install Python and pip (CentOS/RHEL)
sudo yum install python3 python3-pip

# Install Excel Power Query Extractor
pip3 install excel-pq-extractor
```

#### Linux-Specific Considerations

- Install system dependencies for GUI support:
  ```bash
  # Ubuntu/Debian
  sudo apt install libgtk-3-0 libgdk-pixbuf2.0-0 libcairo-gobject2
  
  # CentOS/RHEL/Fedora
  sudo dnf install gtk3 gdk-pixbuf2 cairo-gobject
  ```

- For headless servers, install without GUI dependencies

## Post-Installation Verification

### Verify Installation

```bash
# Check version
excel-pq-extractor --version

# Check help
excel-pq-extractor --help

# Run basic test
excel-pq-extractor --help
```

### Test Core Functionality

Create a test script:

```python
# test_installation.py
import asyncio
from excel_pq_extractor import ConfigurationManager, OrchestrationManager

async def test_installation():
    """Test core installation."""
    try:
        # Initialize configuration
        config = ConfigurationManager()
        await config.initialize()
        
        # Initialize orchestrator
        orchestrator = OrchestrationManager(config)
        await orchestrator.initialize()
        
        print("✓ Installation verified successfully")
        print("✓ Core components loaded")
        
        # Cleanup
        await orchestrator.cleanup()
        return True
        
    except Exception as e:
        print(f"✗ Installation verification failed: {e}")
        return False

# Run test
if __name__ == "__main__":
    asyncio.run(test_installation())
```

Run the test:
```bash
python test_installation.py
```

### Verify Optional Components

#### GUI Components

```bash
# Test GUI import
python -c "import customtkinter; print('GUI components available')"
```

#### API Components

```bash
# Test API import
python -c "import fastapi, uvicorn; print('API components available')"
```

#### Visualization Components

```bash
# Test visualization import
python -c "import plotly; print('Visualization components available')"
```

## Upgrade Procedures

### Upgrading with pip

```bash
# Upgrade to latest version
pip install --upgrade excel-pq-extractor

# Upgrade with optional components
pip install --upgrade excel-pq-extractor[all]
```

### Upgrading with Poetry

```bash
# Navigate to project directory
cd /path/to/excel-pq-extractor

# Update dependencies
poetry update

# Or update specific package
poetry update excel-pq-extractor
```

### Checking Current Version

```bash
# Check installed version
pip show excel-pq-extractor

# Check version via CLI
excel-pq-extractor --version

# Check version in Python
python -c "import excel_pq_extractor; print(excel_pq_extractor.__version__)"
```

### Backup Before Upgrade

```bash
# Backup configuration
cp -r config/ config.backup.$(date +%Y%m%d)

# Backup custom templates
cp -r templates/ templates.backup.$(date +%Y%m%d)

# Export current configuration
excel-pq-extractor config show --all > config.backup.$(date +%Y%m%d).yaml
```

## Uninstallation

### Uninstalling with pip

```bash
# Uninstall package
pip uninstall excel-pq-extractor

# Remove configuration and data
rm -rf ~/.excel_pq_extractor/
rm -rf ./output/
rm -rf ./logs/
```

### Uninstalling with Poetry

```bash
# Navigate to project directory
cd /path/to/excel-pq-extractor

# Remove virtual environment
poetry env remove python

# Or completely remove project
rm -rf /path/to/excel-pq-extractor
```

### Cleaning Up Residual Files

```bash
# Remove cache files
rm -rf ~/.cache/excel_pq_extractor/

# Remove log files
rm -rf ./logs/

# Remove output files
rm -rf ./output/

# Remove configuration files
rm -rf ~/.excel_pq_extractor/
```

## Troubleshooting Installation Issues

### Common Installation Errors

#### Permission Errors

```bash
# Install with user flag
pip install --user excel-pq-extractor

# Or use virtual environment
python -m venv excel_pq_env
source excel_pq_env/bin/activate  # On Windows: excel_pq_env\Scripts\activate
pip install excel-pq-extractor
```

#### Dependency Conflicts

```bash
# Create clean virtual environment
python -m venv clean_env
source clean_env/bin/activate
pip install excel-pq-extractor
```

#### Python Version Issues

```bash
# Check Python version
python --version

# Use specific Python version
python3.11 -m pip install excel-pq-extractor
```

#### Network Issues

```bash
# Use alternative index URL
pip install --index-url https://pypi.org/simple/ excel-pq-extractor

# Or use offline installation
pip install --find-links ./offline-packages excel-pq-extractor
```

## Enterprise Installation

### Silent Installation

For enterprise deployment:

```bash
# Silent installation with no user interaction
pip install --quiet excel-pq-extractor[all]

# Install from internal package repository
pip install --index-url https://internal-pypi.company.com excel-pq-extractor[all]
```

### Configuration Management

Deploy configuration files:

```bash
# Create configuration directory
mkdir -p /etc/excel-pq-extractor/

# Deploy configuration files
cp config/default.yaml /etc/excel-pq-extractor/
cp config/production.yaml /etc/excel-pq-extractor/

# Set appropriate permissions
chmod 644 /etc/excel-pq-extractor/*.yaml
chown root:root /etc/excel-pq-extractor/*.yaml
```

### Service Installation

For API service deployment:

```bash
# Create systemd service file
cat > /etc/systemd/system/excel-pq-extractor.service << EOF
[Unit]
Description=Excel Power Query Extractor API
After=network.target

[Service]
Type=simple
User=excel-pq
WorkingDirectory=/opt/excel-pq-extractor
ExecStart=/opt/excel-pq-extractor/venv/bin/excel-pq-extractor --interface api
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
systemctl daemon-reload
systemctl enable excel-pq-extractor
systemctl start excel-pq-extractor
```

## Conclusion

This installation guide covers all aspects of installing Excel Power Query Extractor across different platforms and environments. Following these instructions should result in a fully functional installation ready for production use.

For configuration details, see the [Configuration Guide](configuration.md). For security considerations, see the [Security Guide](security.md).