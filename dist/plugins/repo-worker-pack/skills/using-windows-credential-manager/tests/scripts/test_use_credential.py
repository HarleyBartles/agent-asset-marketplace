import os
import subprocess

from conftest import run_ps1

# NOTE: -Arguments is a single raw argument string passed verbatim onto the
# consumer's command line; the caller owns quoting. This avoids the fragile
# array-parameter binding of powershell.exe -File invocation.

HEXDUMP_CHILD = (
    '-NoProfile -Command "$b = [Console]::OpenStandardInput(); '
    "$ms = New-Object System.IO.MemoryStream; $b.CopyTo($ms); "
    "[BitConverter]::ToString($ms.ToArray()) -replace '-',''\""
)


def test_env_var_scoped_to_child(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-envsecret")
    r = run_ps1(
        "Use-Credential.ps1",
        "-Target",
        wcm_target,
        "-AsEnvVar",
        "PROBE_TOKEN",
        "-Command",
        "powershell.exe",
        "-Arguments",
        "-NoProfile -Command \"if ($env:PROBE_TOKEN) { 'present' } else { 'absent' }\"",
    )
    assert "present" in r.stdout


def test_env_var_not_persisted_beyond_child(store_test_credential, wcm_target):
    # A fresh process spawned after the wrapper exits must not carry the var:
    # catches user/machine-scope persistence, which process-inheritance cannot.
    store_test_credential(wcm_target, "alice", "wcm-test-envscope")
    run_ps1(
        "Use-Credential.ps1",
        "-Target",
        wcm_target,
        "-AsEnvVar",
        "PROBE_SCOPE",
        "-Command",
        "cmd.exe",
        "-Arguments",
        "/c exit 0",
    )
    # Read the user/machine-scoped stores directly: process-inherited env can
    # never carry a persistence leak because children copy the parent block.
    probe = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-Command",
            "$u = [Environment]::GetEnvironmentVariable('PROBE_SCOPE', 'User'); "
            "$m = [Environment]::GetEnvironmentVariable('PROBE_SCOPE', 'Machine'); "
            "if ($u -or $m) { 'leak' } else { 'clean' }",
        ],
        capture_output=True,
        text=True,
    )
    assert "clean" in probe.stdout
    assert "PROBE_SCOPE" not in os.environ


def test_stdin_delivery_byte_exact(store_test_credential, wcm_target):
    secret = "wcm-test-stdinsecret"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1(
        "Use-Credential.ps1",
        "-Target",
        wcm_target,
        "-AsStdin",
        "-Command",
        "powershell.exe",
        "-Arguments",
        HEXDUMP_CHILD,
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip().lower() == secret.encode("utf-8").hex()


def test_stdin_delivery_unicode_byte_exact(store_test_credential, wcm_target):
    secret = "wcm-test-\u00fc\u00e9\u4e2d\u6587pipe"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1(
        "Use-Credential.ps1",
        "-Target",
        wcm_target,
        "-AsStdin",
        "-Command",
        "powershell.exe",
        "-Arguments",
        HEXDUMP_CHILD,
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip().lower() == secret.encode("utf-8").hex()


def test_child_failure_no_leak(store_test_credential, wcm_target):
    secret = "wcm-test-failsecret"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1(
        "Use-Credential.ps1",
        "-Target",
        wcm_target,
        "-AsEnvVar",
        "PROBE_FAIL",
        "-Command",
        "powershell.exe",
        "-Arguments",
        "-NoProfile -Command \"Write-Error 'child boom'; exit 7\"",
    )
    assert r.returncode == 7
    assert secret not in r.stdout and secret not in r.stderr


def test_missing_target_clean_error(wcm_target):
    r = run_ps1(
        "Use-Credential.ps1", "-Target", wcm_target, "-AsEnvVar", "X", "-Command", "cmd.exe", "-Arguments", "/c exit 0"
    )
    assert r.returncode == 3
    assert wcm_target in r.stderr or wcm_target in r.stdout
