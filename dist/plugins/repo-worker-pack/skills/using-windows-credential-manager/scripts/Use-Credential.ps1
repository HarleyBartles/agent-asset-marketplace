#Requires -Version 5.1
<#
.SYNOPSIS
Use a Windows Credential Manager secret without exposing it.

.DESCRIPTION
Retrieves a generic credential and marshals it inside this process directly
into the consumer: a scoped environment variable on a spawned child process,
the child's stdin, or an in-memory PSCredential for PowerShell-native use.
The secret is never printed, logged, written to a file, or passed as a
command-line argument. Exit code is the child's exit code; 3 when the target
is missing; 2 on usage or retrieval errors.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    [Parameter(Mandatory = $false)]
    [string]$AsEnvVar,

    [Parameter(Mandatory = $false)]
    [switch]$AsStdin,

    [Parameter(Mandatory = $false)]
    [switch]$AsPSCredential,

    [Parameter(Mandatory = $false)]
    [string]$Command,

    [Parameter(Mandatory = $false)]
    [string]$Arguments
)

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

# --- validate mode selection ---
$modeCount = 0
if ($AsEnvVar) { $modeCount++ }
if ($AsStdin) { $modeCount++ }
if ($AsPSCredential) { $modeCount++ }
if ($modeCount -ne 1) {
    [Console]::Error.WriteLine("exactly one of -AsEnvVar, -AsStdin, -AsPSCredential is required")
    exit 2
}
if (-not $AsPSCredential -and -not $Command) {
    [Console]::Error.WriteLine("-Command is required for -AsEnvVar and -AsStdin modes")
    exit 2
}
if ($AsPSCredential -and $Command) {
    [Console]::Error.WriteLine("-Command is not valid with -AsPSCredential")
    exit 2
}

# --- retrieve ---
$ptr = [IntPtr]::Zero
$blobBytes = $null
$chars = $null
$userName = $null
$ok = [WcmCredApi]::CredRead($Target, $CRED_TYPE_GENERIC, 0, [ref]$ptr)
if (-not $ok) {
    $err = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
    if ($err -eq $ERROR_NOT_FOUND) {
        [Console]::Error.WriteLine("credential target not found: $Target")
        exit 3
    }
    [Console]::Error.WriteLine("CredRead failed for target $Target with Win32 error $err")
    exit 2
}

try {
    $cred = [WcmCredApi]::MarshalCredential($ptr)
    $userName = $cred.UserName
    $blobBytes = New-Object byte[] $cred.CredentialBlobSize
    [System.Runtime.InteropServices.Marshal]::Copy($cred.CredentialBlob, $blobBytes, 0, $cred.CredentialBlobSize)
}
finally {
    if ($ptr -ne [IntPtr]::Zero) {
        [WcmCredApi]::CredFree($ptr)
    }
}

try {
    if ($AsPSCredential) {
        $chars = [System.Text.Encoding]::Unicode.GetChars($blobBytes)
        $secure = New-Object System.Security.SecureString
        foreach ($c in $chars) {
            $secure.AppendChar($c)
        }
        $secure.MakeReadOnly()
        $psCred = New-Object System.Management.Automation.PSCredential($userName, $secure)
        Write-Output $psCred
        exit 0
    }

    $secret = [System.Text.Encoding]::Unicode.GetString($blobBytes)

    # --- spawn consumer ---
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $Command
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true

    if ($Arguments) {
        $psi.Arguments = $Arguments
    }

    if ($AsEnvVar) {
        $psi.EnvironmentVariables[$AsEnvVar] = $secret
    }
    if ($AsStdin) {
        $psi.RedirectStandardInput = $true
        # BOM-less UTF-8: the child stdin StreamWriter derives its encoding
        # from Console.InputEncoding and emits the encoding preamble ahead of
        # the first write; a preamble-free instance keeps delivery byte-exact.
        [Console]::InputEncoding = New-Object System.Text.UTF8Encoding($false)
    }

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()

    if ($AsStdin) {
        $proc.StandardInput.Write($secret)
        $proc.StandardInput.Close()
    }

    $outTask = $proc.StandardOutput.ReadToEndAsync()
    $errTask = $proc.StandardError.ReadToEndAsync()
    $proc.WaitForExit()

    [Console]::Out.Write($outTask.Result)
    [Console]::Error.Write($errTask.Result)
    exit $proc.ExitCode
}
finally {
    if ($null -ne $blobBytes) {
        [Array]::Clear($blobBytes, 0, $blobBytes.Length)
    }
    if ($null -ne $chars) {
        [Array]::Clear($chars, 0, $chars.Length)
    }
}
