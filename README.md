# Network Scanner Pro

A modern network scanning tool built with Python and CustomTkinter.

## Features
- **Interface Selection**: Automatically detects and lets you choose network interfaces.
- **Host Discovery**: Scans the network segment for active devices.
- **OS Detection**: Identifies Windows, Linux/Android, or Network devices based on TTL heuristics.
- **Port Scanning**: Checks for common open ports (21, 22, 80, 443, etc.).
- **Modern UI**: Dark mode interface with a clean results table.

## Requirements
- Python 3.x
- Npcap (required for Scapy on Windows) - Install with "WinPcap API-compatible Mode" if not already installed.

## Installation
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
Run the application:
```bash
python gui.py
```
1. Select your network interface from the dropdown.
2. Click **Start Scan**.
3. Wait for the progress bar to complete.
