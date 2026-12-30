"""Shared fixtures for using-windows-credential-manager script tests.

Tests use disposable Credential Manager targets named wcm-test:<random>
and skip entirely off Windows or when powershell.exe is unavailable.
"""

import os
import secrets
import shutil
import subprocess
import sys

import pytest

pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or shutil.which("powershell.exe") is None,
    reason="windows-credential-manager scripts require Windows with powershell.exe",
)

SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "scripts")


def run_ps1(script, *args, stdin=None):
    """Run a skill script under Windows PowerShell and capture the result.

    Arguments after the script path are passed through verbatim. Never pass
    a real secret here; disposable wcm-test secrets only.
    """
    cmd = [
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        os.path.abspath(os.path.join(SCRIPTS_DIR, script)),
        *[str(a) for a in args],
    ]
    proc = subprocess.run(
        cmd,
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    class Result:
        pass

    r = Result()
    r.returncode = proc.returncode
    r.stdout = proc.stdout
    r.stderr = proc.stderr
    return r


@pytest.fixture
def wcm_target():
    """A unique disposable credential target name, cleaned up after the test."""
    target = "wcm-test:" + secrets.token_hex(4)
    yield target
    subprocess.run(
        ["cmdkey", "/delete:" + target],
        capture_output=True,
    )


@pytest.fixture
def store_test_credential():
    """Write a disposable credential via cmdkey (acceptable for test secrets)."""

    def _store(target, username, secret):
        proc = subprocess.run(
            ["cmdkey", "/generic:" + target, "/user:" + username, "/pass:" + secret],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr

    return _store
