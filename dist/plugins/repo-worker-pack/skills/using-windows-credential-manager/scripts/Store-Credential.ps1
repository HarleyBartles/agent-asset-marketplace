#Requires -Version 5.1
<#
.SYNOPSIS
Store a generic credential in Windows Credential Manager without exposing the secret.

.DESCRIPTION
Human-facing store script. Interactive mode prompts with Read-Host -AsSecureString.
When stdin is redirected, exactly one UTF-8 line is read as the secret.
The secret is never printed, logged, trimmed, or altered. Existing credentials
are overwritten. On success prints only non-secret confirmation metadata.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    [Parameter(Mandatory = $true)]
    [string]$UserName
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
$CRED_PERSIST_LOCAL_MACHINE = 2

# Acquire the secret bytes (UTF-16LE, no terminator) without ever printing them.
# Interactive path copies straight from SecureString memory; no managed plaintext.
$blobBytes = $null
$secureBstr = [IntPtr]::Zero
try {
    if ([Console]::IsInputRedirected) {
        # UTF-8 is the documented stdin contract for automation.
        [Console]::InputEncoding = [System.Text.Encoding]::UTF8
        $line = [Console]::In.ReadLine()
        if ($null -eq $line) {
            Write-Error "no secret provided on stdin for target"
            exit 2
        }
        $blobBytes = [System.Text.Encoding]::Unicode.GetBytes($line)
    }
    else {
        $secure = Read-Host -Prompt "Paste secret for $Target" -AsSecureString
        $secureBstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
        $byteLen = $secure.Length * 2
        $blobBytes = New-Object byte[] $byteLen
        [System.Runtime.InteropServices.Marshal]::Copy($secureBstr, $blobBytes, 0, $byteLen)
    }

    $blobPtr = [System.Runtime.InteropServices.Marshal]::AllocHGlobal($blobBytes.Length)
    try {
        [System.Runtime.InteropServices.Marshal]::Copy($blobBytes, 0, $blobPtr, $blobBytes.Length)

        $cred = New-Object WcmCredApi+CREDENTIAL
        $cred.Flags = 0
        $cred.Type = $CRED_TYPE_GENERIC
        $cred.TargetName = $Target
        $cred.Comment = $null
        $cred.CredentialBlobSize = $blobBytes.Length
        $cred.CredentialBlob = $blobPtr
        $cred.Persist = $CRED_PERSIST_LOCAL_MACHINE
        $cred.AttributeCount = 0
        $cred.Attributes = [IntPtr]::Zero
        $cred.TargetAlias = $null
        $cred.UserName = $UserName

        $ok = [WcmCredApi]::CredWrite([ref]$cred, 0)
        if (-not $ok) {
            $err = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
            Write-Error "CredWrite failed for target with Win32 error $err"
            exit 2
        }
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::FreeHGlobal($blobPtr)
    }

    Write-Output "stored target=$Target user=$UserName"
    exit 0
}
finally {
    if ($secureBstr -ne [IntPtr]::Zero) {
        [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($secureBstr)
    }
    if ($null -ne $blobBytes) {
        [Array]::Clear($blobBytes, 0, $blobBytes.Length)
    }
}
