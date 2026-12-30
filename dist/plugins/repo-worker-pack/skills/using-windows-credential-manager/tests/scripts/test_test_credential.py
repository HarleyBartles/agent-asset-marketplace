import json

from conftest import run_ps1


def test_existing_credential_reports_metadata(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-secret-1")
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert r.returncode == 0
    data = json.loads(r.stdout.strip())
    assert data["exists"] is True
    assert data["userName"] == "alice"
    assert data["secretNonZero"] is True


def test_missing_credential_reports_absence(wcm_target):
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert r.returncode == 1
    data = json.loads(r.stdout.strip())
    assert data["exists"] is False


def test_output_never_contains_secret(store_test_credential, wcm_target):
    secret = "wcm-test-secret-neverprint"
    store_test_credential(wcm_target, "alice", secret)
    r = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert secret not in r.stdout and secret not in r.stderr
