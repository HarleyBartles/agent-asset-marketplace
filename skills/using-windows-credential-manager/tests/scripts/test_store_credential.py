import json
import os
import subprocess
import tempfile

from conftest import run_ps1

# Test-only CredRead probe: reads the raw blob bytes of a disposable target
# so tests can prove byte-exact round trips. Never shipped with the skill.
PROBE_PS1 = r"""
param([string]$Target, [string]$OutFile)
$ErrorActionPreference = 'Stop'
$sig = @'
using System;
using System.Runtime.InteropServices;
public static class WcmProbeApi
{
    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool CredRead(string target, int type, int flags, out IntPtr credential);
    [DllImport("advapi32.dll")]
    public static extern void CredFree(IntPtr credential);
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct CREDENTIAL
    {
        public int Flags;
        public int Type;
        public string TargetName;
        public string Comment;
        public System.Runtime.InteropServices.ComTypes.FILETIME LastWritten;
        public int CredentialBlobSize;
        public IntPtr CredentialBlob;
        public int Persist;
        public int AttributeCount;
        public IntPtr Attributes;
        public string TargetAlias;
        public string UserName;
    }
}
'@
Add-Type -TypeDefinition $sig
$ptr = [IntPtr]::Zero
if (-not [WcmProbeApi]::CredRead($Target, 1, 0, [ref]$ptr)) {
    Write-Error "CredRead failed"
    exit 1
}
try {
    $cred = [System.Runtime.InteropServices.Marshal]::PtrToStructure($ptr, [type][WcmProbeApi+CREDENTIAL])
    $bytes = New-Object byte[] $cred.CredentialBlobSize
    [System.Runtime.InteropServices.Marshal]::Copy($cred.CredentialBlob, $bytes, 0, $cred.CredentialBlobSize)
    [System.IO.File]::WriteAllBytes($OutFile, $bytes)
}
finally {
    [WcmProbeApi]::CredFree($ptr)
}
"""


def read_blob_bytes(target):
    with tempfile.TemporaryDirectory() as td:
        probe = os.path.join(td, "probe.ps1")
        out = os.path.join(td, "blob.bin")
        with open(probe, "w", encoding="utf-8") as f:
            f.write(PROBE_PS1)
        proc = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                probe,
                "-Target",
                target,
                "-OutFile",
                out,
            ],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        with open(out, "rb") as f:
            return f.read()


def test_stores_credential_roundtrip(wcm_target):
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice", stdin="wcm-test-secret-rt\n")
    assert r.returncode == 0
    assert f"stored target={wcm_target} user=alice" in r.stdout
    check = run_ps1("Test-Credential.ps1", "-Target", wcm_target)
    assert json.loads(check.stdout.strip())["secretNonZero"] is True


def test_unicode_roundtrip_byte_exact(wcm_target):
    secret = "wcm-test-\u00fc\u00e9\u4e2d\u6587secret"
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice", stdin=secret + "\n")
    assert r.returncode == 0, r.stdout + r.stderr
    blob = read_blob_bytes(wcm_target)
    assert blob == secret.encode("utf-16-le")


def test_output_never_contains_secret(wcm_target):
    secret = "wcm-test-secret-storeleak"
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice", stdin=secret + "\n")
    assert secret not in r.stdout and secret not in r.stderr


def test_overwrite_replaces_existing(store_test_credential, wcm_target):
    store_test_credential(wcm_target, "alice", "wcm-test-old")
    r = run_ps1("Store-Credential.ps1", "-Target", wcm_target, "-UserName", "alice", stdin="wcm-test-new\n")
    assert r.returncode == 0
    blob = read_blob_bytes(wcm_target)
    assert blob == "wcm-test-new".encode("utf-16-le")
