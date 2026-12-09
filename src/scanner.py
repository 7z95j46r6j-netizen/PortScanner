# src/scanner.py
import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Tuple, List, Iterator
import threading

DEFAULT_TIMEOUT = 1.0  # seconds

def scan_port(host: str, port: int, timeout: float = DEFAULT_TIMEOUT) -> Tuple[int, str, float]:
    """
    Try to connect to (host, port).
    Returns (port, status, latency_seconds).
    status: "open", "closed", "error-host", or "error"
    latency_seconds: measured connect time (or -1.0 on error)
    """
    start = time.time()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        latency = time.time() - start
        try:
            s.close()
        except Exception:
            pass
        return port, "open", latency
    except (socket.timeout, ConnectionRefusedError):
        latency = time.time() - start
        return port, "closed", latency
    except socket.gaierror:
        # DNS error / invalid host
        return port, "error-host", -1.0
    except Exception:
        return port, "error", -1.0
    finally:
        try:
            s.close()
        except Exception:
            pass

def parse_port_range(range_str: str) -> List[int]:
    """
    Parse port range string like "22,80,443,1000-1010" into a sorted list of ints.
    """
    out = set()
    parts = [p.strip() for p in range_str.split(',') if p.strip()]
    for part in parts:
        if '-' in part:
            a, b = part.split('-', 1)
            a, b = int(a), int(b)
            if a > b:
                a, b = b, a
            out.update(range(a, b + 1))
        else:
            out.add(int(part))
    return sorted(out)

def scan_ports_stream(host: str, ports: List[int], workers: int = 100, timeout: float = DEFAULT_TIMEOUT,
                      stop_event: threading.Event = None) -> Iterator[Tuple[int, str, float]]:
    """
    Scan a list of ports concurrently and yield results as they complete.
    If stop_event is provided and set(), scanning will stop early.
    Yields tuples: (port, status, latency)
    """
    if stop_event is None:
        stop_event = threading.Event()

    with ThreadPoolExecutor(max_workers=workers) as ex:
        future_to_port = {ex.submit(scan_port, host, p, timeout): p for p in ports}
        try:
            for fut in as_completed(future_to_port):
                if stop_event.is_set():
                    # Best-effort cancel
                    for f in future_to_port:
                        try:
                            f.cancel()
                        except Exception:
                            pass
                    break
                try:
                    res = fut.result()
                except Exception:
                    p = future_to_port.get(fut, None)
                    yield (p if p is not None else -1, "error", -1.0)
                else:
                    yield res
        finally:
            pass


if __name__ == "__main__":
    # Simple CLI test: python src/scanner.py host ports workers
    import sys
    if len(sys.argv) < 2:
        print("Usage: python src/scanner.py <host> [ports] [workers]")
        print("Example: python src/scanner.py 127.0.0.1 22,80,443,8000-8010 100")
        sys.exit(1)

    host = sys.argv[1]
    ports_arg = sys.argv[2] if len(sys.argv) >= 3 else "1-1024"
    workers = int(sys.argv[3]) if len(sys.argv) >= 4 else 100

    ports = parse_port_range(ports_arg)
    print(f"Scanning {host} ports: {len(ports)} ports, workers={workers}")
    start_all = time.time()
    results = []
    for r in scan_ports_stream(host, ports, workers=workers):
        results.append(r)
    elapsed = time.time() - start_all

    open_ports = [r for r in results if r[1] == "open"]
    if open_ports:
        print("Open ports:")
        for p, status, latency in open_ports:
            print(f"  {p}\t{status}\t{latency:.3f}s")
    else:
        print("No open ports found (or filtered).")

    print(f"Scan finished in {elapsed:.2f} seconds.")
