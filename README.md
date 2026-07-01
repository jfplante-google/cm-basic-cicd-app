# Dummy App for CodeMender (Command Injection Vulnerability)

This is a dummy Python application designed to demonstrate and verify CodeMender's security scanning (`cm find`) and automated patch generation (`cm fix`) capabilities.

## Project Structure

- `app.py`: Simple utility to ping servers. Contains a severe Command Injection vulnerability via shell interpolation in `subprocess.run(..., shell=True)`.
- `test_app.py`: Unit test suite testing safe and failure flows using mocked `subprocess.run`.
- `.codemender/config.yaml`: CodeMender configuration file detailing VCS, build test command, and project paths.
- `.github/workflows/codemender-ci.yml`: CI/CD pipeline workflow simulating CodeMender checks in isolated runners.

## Normal Functionality Test

To run the safe flow unit tests:
```bash
python3 -m unittest test_app.py
```

## Security Vulnerability

The vulnerability in `app.py` is inside `ping_host(host)`:
```python
cmd = f"ping -c 1 {host}"
result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
```
Passing input like `127.0.0.1; cat /etc/passwd` allows arbitrary shell command execution.
