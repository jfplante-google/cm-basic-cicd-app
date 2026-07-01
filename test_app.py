"""
Unit tests for app.py to verify its normal functionality.
"""

import unittest
from unittest.mock import patch, MagicMock
import subprocess
from app import ping_host

class TestApp(unittest.TestCase):
    
    @patch('subprocess.run')
    def test_ping_host_success(self, mock_run):
        # Configure mock to simulate a successful ping response
        mock_result = MagicMock()
        mock_result.stdout = "64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.031 ms"
        mock_run.return_value = mock_result
        
        response = ping_host("127.0.0.1")
        
        # Verify that mock subprocess.run was called
        mock_run.assert_called_once()
        self.assertIn("64 bytes from 127.0.0.1", response)

    @patch('subprocess.run')
    def test_ping_host_failure(self, mock_run):
        # Configure mock to simulate command failure (e.g. host not found)
        mock_run.side_effect = subprocess.CalledProcessError(
            returncode=2,
            cmd="ping -c 1 invalid_host",
            stderr="ping: invalid_host: Name or service not known"
        )
        
        response = ping_host("invalid_host")
        
        self.assertIn("Error executing ping", response)
        self.assertIn("Name or service not known", response)

    def test_ping_host_empty(self):
        response = ping_host("")
        self.assertEqual(response, "No host provided.")

if __name__ == '__main__':
    unittest.main()
