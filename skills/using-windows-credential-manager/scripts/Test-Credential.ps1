#Requires -Version 5.1
<#
.SYNOPSIS
Metadata-only existence check for a Windows Credential Manager generic credential.
Reports existence, username, and whether the secret is non-zero length.
Never reads, copies, or emits secret material.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Target
)

$ErrorActionPreference = 'Stop'

$credApiSource = @'
using System;
using System.Runtime.InteropServices;

public static class WcmCredApi
{
    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool CredRead(string target, int type, int flags, out IntPtr credential);

    [DllImport("advapi32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool CredWrite(ref CREDENTIAL credential, int flags);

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

    public static CREDENTIAL MarshalCredential(IntPtr ptr)
    {
        return (CREDENTIAL)Marshal.PtrToStructure(ptr, typeof(CREDENTIAL));
    }
}
'@

if (-not ('WcmCredApi' -as [type])) {
    Add-Type -TypeDefinition $credApiSource
}

$CRED_TYPE_GENERIC = 1
$ERROR_NOT_FOUND = 1168

$ptr = [IntPtr]::Zero
$ok = [WcmCredApi]::CredRead($Target, $CRED_TYPE_GENERIC, 0, [ref]$ptr)

if (-not $ok) {
    $err = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
    if ($err -eq $ERROR_NOT_FOUND) {
        @{ target = $Target; exists = $false } | ConvertTo-Json -Compress
        exit 1
    }
    Write-Error "CredRead failed for target with Win32 error $err"
    exit 2
}

try {
    $cred = [WcmCredApi]::MarshalCredential($ptr)
    $result = @{
        target        = $Target
        exists        = $true
        userName      = $cred.UserName
        secretNonZero = ($cred.CredentialBlobSize -gt 0)
    }
    $result | ConvertTo-Json -Compress
    exit 0
}
finally {
    if ($ptr -ne [IntPtr]::Zero) {
        [WcmCredApi]::CredFree($ptr)
    }
}
