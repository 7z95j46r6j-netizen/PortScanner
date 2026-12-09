# PortScanner

A multithreaded TCP port scanning application developed using Python and PyQt6 to explore network communication, concurrent programming and cybersecurity fundamentals.

## Project Overview

I developed this project to explore how network services can be identified through TCP connection attempts. My objective was to create a desktop application that presents network scanning results through a simple and interactive graphical interface.

## Key Features

- TCP port scanning
- Concurrent scanning using multithreading
- Real-time result display
- Custom port ranges
- Connection-attempt duration measurement
- Scan cancellation
- Interactive graphical user interface

## Technical Implementation

The application uses Python's socket library to establish TCP connections with specified ports on a target host.

I used ThreadPoolExecutor to perform multiple connection attempts concurrently, reducing the time required to scan a range of ports compared with sequential scanning.

The graphical interface uses PyQt6, with QThread and signals separating network operations from the main interface thread to maintain responsiveness.

## Technologies Used

- Python 3.13
- PyQt6 6.9.1
- TCP/IP
- Socket programming
- ThreadPoolExecutor
- Multithreading
- Kali Linux
- Windows Subsystem for Linux (WSL)

## Project Structure

- `src/scanner.py` — Core network scanning engine.
- `src/gui.py` — Graphical user interface and scan management.
- `src/__init__.py` — Python package initialisation.
- `requirements.txt` — Project dependencies.
- `README.md` — Project documentation.

## Installation

```bash
git clone https://github.com/7z95j46r6j-netizen/PortScanner.git
cd PortScanner
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Development Process

I led the development of this project over approximately 15 days, dedicating around 1.5 hours daily to reviewing functionality and making iterative improvements. The project involved collaborative and AI-assisted programming.

## Learning Outcomes

Through this project, I explored:

- Network communication and TCP connectivity.
- Concurrent programming in Python.
- Exception handling and connection timeouts.
- Event-driven graphical interfaces.
- Modular software architecture.
- Practical applications of network security concepts.

## Limitations

The application identifies TCP connectivity rather than confirming security vulnerabilities. Connection timeouts and refused connections are currently grouped under the same result category.

## Future Improvements

- Improved input validation.
- More detailed connection status classification.
- Enhanced cancellation handling.
- Improved result reporting.

## Responsible Use

This project is intended for educational purposes and authorised network security assessments only.

## Project Lead

**Suryansh Singh Parihar**

Bachelor of Computer Applications (BCA)

Interests: Cybersecurity, Computer Science, Network Security and Software Development.
