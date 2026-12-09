# PortScanner

## Why this project matters to me
I wanted to understand how a computer determines whether a network service is reachable, rather than treating a port scanner as a black box. Our project brings that idea into a Python desktop application where the results are visible as the checks finish.

## How I explain the implementation
The scanner uses an IPv4 TCP socket to attempt a connection. A successful connection is reported as open. The code groups timeouts and connection refusals under closed, although those outcomes do not necessarily mean the same thing. The elapsed time is connection-attempt duration, not a general network latency measurement.

The port parser turns individual entries and ranges into a sorted list without duplicates. The scanning engine uses ThreadPoolExecutor to overlap waiting on network connections. The GUI uses a separate QThread and signals to deliver results to the table without doing the scanning directly in the interface event loop. A threading event requests cancellation, but already running work may still need to finish.

## What I take away from the project
The main concepts I can discuss are TCP connectivity, exception handling, concurrency and the separation of interface code from network logic. A useful future improvement would be stricter input validation and clearer distinctions between refused connections and timeouts.

## My contribution and development process
I worked on this project as the leader of a two-member team. We spent approximately 15 days on each project, working around 1.5 hours a day and making changes as needed. My teammate contributed online research, ideas and code modifications. ChatGPT generated code and assisted our development; this was a collaborative, AI-assisted project, not an independently authored implementation.

## Technical reference

A Python TCP connectivity assessment application with a PyQt6 desktop interface and a command-line entry point.

## Development context

September–October 2025 (file modification evidence)

Two-member team; approximately 15 days at 1.5 hours per day per project (self-reported estimate). Team leader coordinated development and iterative changes; teammate contributed research, ideas and code modifications. ChatGPT assisted with programming. Individual implementation and testing contributions have not been independently verified.

## Architecture

The GUI collects host, port selection, worker count and timeout. A background Qt thread delegates work to the scanner module and emits results to the table. The CLI calls the same engine.

## src/scanner.py

scan_port attempts a TCP connection and returns port, state and elapsed seconds. parse_port_range converts comma-separated entries and ranges into sorted unique integers. scan_ports_stream coordinates concurrent tasks and yields completed results; cancellation is best effort. The main guard provides a CLI summary.

## src/gui.py

ScannerThread.__init__ stores parameters and creates a stop event; run emits start, result and completion signals; stop sets the event. MainWindow.__init__ constructs controls and results table; start_scan parses inputs and starts the thread; stop_scan requests cancellation; handle_result adds rows and highlights open ports; scan_finished restores controls. main starts Qt.

## src/__init__.py

Empty package marker.

## Dependencies and launch

Python 3 and PyQt6; socket, time, threading and concurrent.futures are standard library modules. From the project root, with PyQt6 installed in a virtual environment and a graphical session available, launch python3 src/gui.py.

## Limitations

Timeouts and refused connections are both labelled closed; filtering cannot be reliably distinguished. Port bounds and positive timeout are not comprehensively validated. Cancellation may wait for running tasks. No database, UDP scanning or vulnerability verification is implemented.

## Responsible use

Educational use on systems you own or have explicit authorization to assess. No claim of production readiness. Source reviewed statically; runtime verification remains pending.

## Publication status

Documentation draft; screenshots and teammate permission pending. No license has been selected.
