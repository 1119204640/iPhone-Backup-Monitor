[**English**](README.md) | [**简体中文**](README_zh.md)

---

# iPhone Backup Progress Monitor

A lightweight Python utility designed for macOS to monitor the real-time progress and writing speed of iPhone backups.  
![alt text](example.png)

## Why This Script?
Calculating the size of an iPhone backup directory using standard Python libraries (like `os.path.getsize`) can be extremely slow and resource-intensive due to the massive number of fragmented files. This script solves that issue by directly invoking the native macOS `du -sk` command, ensuring instantaneous size calculations and accurate real-time speed metrics.

## Features
* **Real-Time Speed Tracking:** Calculates and displays the current disk write speed in MB/s.
* **Capacity Monitoring:** Shows the total backup size accumulated in GB.
* **Clean Terminal UI:** Utilizes inline refreshing (carriage return) for a clean, non-scrolling terminal experience.
* **Low Overhead:** Leverages native OS system commands for maximum performance and stability.

## Prerequisites
* **macOS** (The script strictly relies on the Unix `du` command).
* **Python 3.x** installed on your system.

## Quick Start

1.  **Configure the Path:**
    Open `monitor.py` in your preferred editor and update the `BACKUP_DIR` variable to point to your target backup destination. 
    *(Note: There is no need to escape spaces with backslashes in Python strings).*
    ```python
    BACKUP_DIR = "/Volumes/T7/iPhoneBackup" 
    ```

2.  **Run the Monitor:**
    Open your terminal and execute the script:
    ```bash
    python3 monitor.py
    ```

3.  **Stop the Monitor:**
    Simply press `Control + C` in the terminal at any time to safely terminate the monitoring loop.

## How It Works
The script operates on a continuous loop, querying the target directory size every second. It compares the current size and timestamp against the previous iteration to calculate the exact data throughput, displaying the calculated results dynamically on a single, constantly updating terminal line.