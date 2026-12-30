import os

from conftest import run_ps1

# NOTE: -Arguments is a single raw argument string passed verbatim onto the
# consumer's command line; the caller owns quoting. This avoids the fragile
# array-parameter binding of powershell.exe -File invocation.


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


def test_env_var_not_in_calling_shell(store_test_credential, wcm_target):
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
    assert "PROBE_SCOPE" not in os.environ


def test_stdin_delivery(store_test_credential, wcm_target):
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
        "-NoProfile -Command \"$line = [Console]::In.ReadLine(); if ($line.Length -gt 0) { 'got-stdin' }\"",
    )
    assert "got-stdin" in r.stdout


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
