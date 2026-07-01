"""
Simple utility that checks server status using ping.
Contains a Command Injection vulnerability.
"""

import subprocess
import sys

def ping_host(host: str) -> str:
    """
    Pings the specified host and returns the output.
    VULNERABLE: Direct string interpolation into shell=True.
    """
    if not host:
        return "No host provided."
    
    # Vulnerable command construction
    cmd = f"ping -c 1 {host}"
    try:
        # shell=True allows command injection via characters like ';', '&', '|'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error executing ping: {e.stderr if e.stderr else e.output}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python app.py <host>")
        sys.exit(1)
    
    host_to_ping = sys.argv[1]
    print(ping_host(host_to_ping))
