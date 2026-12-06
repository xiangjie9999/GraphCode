<#
.SYNOPSIS
  Sets up the Kimodo motion generator for GraphCode Move: checks the machine, records the two licence answers
  (PREFLIGHT READY), then installs it into one folder and ends with READY. -PreflightOnly stops after the licences.

  Exit codes: 0 READY (or PREFLIGHT READY with -PreflightOnly, or -CheckOnly all OK); 2 STOP (a line says what to do);
  3 WAITING FOR ACCESS (the Hugging Face access to the text encoder is not granted yet; run this again once it is).

  The install, each step timed, each skipped when it finished before (markers in <Folder>\setup-state):
    1 source      Kimodo's pinned commit as GitHub's zip, unpacked into <Folder>\kimodo (no git needed)
    2 python      uv makes <Folder>\venv (Python 3.11, kept in <Folder>\python); PyTorch for CUDA 12.8; Kimodo.
                  Kimodo's C++ foot clean-up (MotionCorrection) is built only when a C++ compiler (MSVC Build Tools
                  or MinGW g++) and git are both found, with cmake pip-installed into the venv; otherwise it installs
                  with SKIP_MOTION_CORRECTION_IN_SETUP=1 and says so in one line.
    3 access      Hugging Face, every call with HF_HOME=<Folder>\hf and HF_HUB_DISABLE_XET=1 (plain downloads; xet hung
                  here): when not signed in, it opens the model's access page and runs "hf auth login" in this window,
                  which shows a code for the person to type at hf.co/oauth/device and approve. This script never
                  reads, stores or prints a token. Then it checks access with the encoder's config.json: a refusal
                  from Hugging Face (gated, 401/403, awaiting review) is WAITING FOR ACCESS; no answer from
                  huggingface.co, or any other failure, is a STOP saying which.
    4 models      the motion model into the Hugging Face cache; the Llama 3 text encoder (without its duplicate
                  original/ weights) and the two LLM2Vec adapters each into <Folder>\text-encoders\<repo id> (no
                  symlinks). Sizes printed first; resumable. A download that grows by nothing for -StallSeconds is
                  stopped and started again, which resumes. Then the leftover *.incomplete pieces of its own
                  downloads (under <Folder>\hf and <Folder>\text-encoders) are removed.
    5 adapter     GraphCode's adapter files copied into <Folder>
    6 encoder     TEXT_ENCODER_DEVICE=cpu when the GPU has under 20 GB
    7 smoke       the adapter started on a free port, one 2-second walk, both files checked, the adapter stopped.
                  Kimodo's own text-encoder service is never started (TEXT_ENCODER_MODE=local).
    8 register    <Folder>\generator.json written (contract 1). When <Folder> is not directly in -RegisterIn (the
                  folder the editor finds generators in), the same file, every path in it absolute, is written to
                  <RegisterIn>\Kimodo\generator.json too, so the editor finds it with no setting; never over another
                  install there (it says so). READY
  Every cache and download stays inside <Folder>: deleting the folder removes everything this script made, with
  <RegisterIn>\Kimodo when step 8 wrote there (the final lines name both).

.DESCRIPTION
  Each check prints one line, "OK: ..." or "STOP: <what to do>":
    gpu      an NVIDIA GPU and its memory (nvidia-smi)
    driver   the driver supports CUDA 12.8 or newer
    memory   system memory of at least 24 GB (the text encoder on the CPU needs about 16 GB)
    disk     at least 30 GB free on the folder's drive
    uv       uv present; if not, it offers "winget install --id astral-sh.uv" after a typed yes
             (where winget is missing, it gives the link to uv's installer page)
    port     the port free on 127.0.0.1 (or already answering as a GraphCode generator)
  Then the licences: it prints the two links and asks for a typed yes to each, writing the date of each yes into
  <Folder>\accepted.txt. No yes, no download. Answers already in accepted.txt are not asked again.

  This script never reads, stores, prints or asks for a Hugging Face token, needs no administrator rights, installs
  nothing without a typed yes, and deletes nothing but the leftover *.incomplete pieces of its own downloads inside
  <Folder>. Windows PowerShell 5.1 or PowerShell 7.

  -CheckOnly prints the checks as JSON on ONE line (ASCII; anything else escaped as \uXXXX), asks nothing, creates
  nothing, and exits 0 when every check is OK, else 2. The line is:

    {"setup":"kimodo","check":1,"ok":<bool>,"folder":"<full path>",
     "checks":[{"id":"gpu|driver|memory|disk|uv|port","ok":<bool>,"line":"OK: ...|STOP: ...",
                "have":"<what this machine has>","need":"<what is needed>"}, ...],
     "machine":{"gpu":"<name or null>","gpu_memory_gb":<num or null>,"driver":"<version or null>",
                "cuda":"<max CUDA the driver supports, or null>","memory_gb":<num>,"drive":"<root>",
                "free_gb":<num or null>,"uv":"<version or null>","winget":<bool>,"port":<int>,
                "port_free":<bool>,"port_generator":"<name of a GraphCode generator answering there, or null>"}}

  Sizes are GB of 2^30 bytes, rounded to 0.1.

.PARAMETER Folder
  Where Kimodo goes. Default %LOCALAPPDATA%\GraphCode\Generators\Kimodo.
.PARAMETER RegisterIn
  The folder the editor finds generators in: its gc.Move.GeneratorUserFolder, by default
  %LOCALAPPDATA%\GraphCode\Generators. An install elsewhere is registered there too (step 8). Tests name a scratch folder.
.PARAMETER CheckOnly
  Print the checks as one JSON line and exit 0 (all OK) or 2.
.PARAMETER Port
  The port the generator will listen on, on 127.0.0.1. Default 47860.
.PARAMETER NeedGB
  Free space needed on the folder's drive, GB. Default 30.
.PARAMETER NeedRamGB
  System memory needed, GB. Default 24.
.PARAMETER NeedGpuGB
  GPU memory needed, GB. Default 8 (to be confirmed by the measured install).
.PARAMETER GpuTool
  The NVIDIA tool to ask. Default nvidia-smi (tests name a missing one).
.PARAMETER UvTool
  The uv command. Default uv (tests name a missing one).
.PARAMETER PreflightOnly
  Stop after the checks and the licences, with PREFLIGHT READY.
.PARAMETER SourceZip
  A local zip of Kimodo's pinned commit to use instead of downloading it (tests, or a machine without the network).
.PARAMETER PythonTool
  The venv's Python. Default <Folder>\venv\Scripts\python.exe (tests name another).
.PARAMETER HfTool
  The Hugging Face command. Default <Folder>\venv\Scripts\hf.exe (tests name a stand-in).
.PARAMETER CxxTool
  The MinGW C++ compiler looked for. Default g++.
.PARAMETER VsWhere
  Visual Studio's locator, used to find the MSVC C++ tools. Default its standard place.
.PARAMETER GitTool
  The git command (the MotionCorrection build fetches pybind11 with it). Default git.
.PARAMETER AdapterSource
  The folder holding gc_generator_kimodo.py, gc_generator_server.py, gc_take_writer.py and gc_keys.py. Default:
  beside this script and in ..\Common, as shipped.
.PARAMETER NoBrowser
  Print the model's Hugging Face access page instead of opening it.
.PARAMETER SmokeTimeoutSec
  How long the smoke test may take to load and make its walk. Default 900.
.PARAMETER StallSeconds
  A model download whose files grow by nothing for this long is stopped and started again (it resumes). Default 180.
.PARAMETER StallTries
  How many times one download is started before the setup stops and asks for a later run. Default 3.
#>
[CmdletBinding()]
param(
    [string]$Folder = (Join-Path $env:LOCALAPPDATA 'GraphCode\Generators\Kimodo'),
    [string]$RegisterIn = (Join-Path $env:LOCALAPPDATA 'GraphCode\Generators'),
    [switch]$CheckOnly,
    [int]$Port = 47860,
    [double]$NeedGB = 30,
    [double]$NeedRamGB = 24,
    [double]$NeedGpuGB = 8,
    [string]$GpuTool = 'nvidia-smi',
    [string]$UvTool = 'uv',
    [switch]$PreflightOnly,
    [string]$SourceZip = '',
    [string]$PythonTool = '',
    [string]$HfTool = '',
    [string]$CxxTool = 'g++',
    [string]$VsWhere = (Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'),
    [string]$GitTool = 'git',
    [string]$AdapterSource = '',
    [switch]$NoBrowser,
    [int]$SmokeTimeoutSec = 900,
    [double]$StallSeconds = 180,
    [int]$StallTries = 3
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$NeedCudaMajor = 12
$NeedCudaMinor = 8
$NeedDriverWindows = [version]'570.65'     # first Windows driver for CUDA 12.8 (NVIDIA CUDA release notes)
$UvInstallPage = 'https://docs.astral.sh/uv/getting-started/installation/'
$Licences = @(
    @{ id = 'nvidia-open-model-license'; title = 'NVIDIA Open Model License (the Kimodo motion model)';
       url = 'https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/' },
    @{ id = 'meta-llama-3-license'; title = 'Meta Llama 3 Community License (the text encoder)';
       url = 'https://www.llama.com/llama3/license/' }
)
$GiB = [double](1024 * 1024 * 1024)

function Get-Gb([double]$bytes) { return [Math]::Round($bytes / $GiB, 1) }

function Find-Tool([string]$name) {
    $cmd = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    return $null
}

function Find-Uv {
    $found = Find-Tool $UvTool
    if ($found) { return $found }
    if ($UvTool -ne 'uv') { return $null }
    # Where uv's own installer and winget put it, in case this window's PATH is older than the install.
    $candidates = @(
        (Join-Path $env:USERPROFILE '.local\bin\uv.exe'),
        (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links\uv.exe'),
        (Join-Path $env:USERPROFILE '.cargo\bin\uv.exe')
    )
    foreach ($c in $candidates) { if (Test-Path -LiteralPath $c -PathType Leaf) { return $c } }
    return $null
}

function New-Check([string]$id, [bool]$ok, [string]$text, [string]$have, [string]$need) {
    $prefix = 'STOP: '
    if ($ok) { $prefix = 'OK: ' }
    return [ordered]@{ id = $id; ok = $ok; line = ($prefix + $text); have = $have; need = $need }
}

function Test-Gpu($machine) {
    $tool = Find-Tool $GpuTool
    $need = ('an NVIDIA GPU with {0} GB' -f $NeedGpuGB)
    if (-not $tool) {
        return New-Check 'gpu' $false ('no NVIDIA GPU tool (' + $GpuTool + ') found: Kimodo needs an NVIDIA GPU with its driver installed; install the driver from https://www.nvidia.com/Download/index.aspx and run this again') 'no nvidia-smi' $need
    }
    $rows = @()
    try {
        $rows = @(& $tool '--query-gpu=name,memory.total,driver_version' '--format=csv,noheader,nounits' 2>$null)
    } catch { $rows = @() }
    $best = $null
    foreach ($row in $rows) {
        $parts = ([string]$row).Split(',')
        if ($parts.Count -lt 3) { continue }
        $mib = 0.0
        if (-not [double]::TryParse($parts[1].Trim(), [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$mib)) { continue }
        if ($null -eq $best -or $mib -gt $best.mib) {
            $best = @{ name = $parts[0].Trim(); mib = $mib; driver = $parts[2].Trim() }
        }
    }
    if ($null -eq $best) {
        return New-Check 'gpu' $false ('nvidia-smi found no NVIDIA GPU: Kimodo needs one; check the card and its driver, then run this again') 'none' $need
    }
    $gb = [Math]::Round($best.mib / 1024.0, 1)
    $machine.gpu = $best.name
    $machine.gpu_memory_gb = $gb
    $machine.driver = $best.driver
    $have = ('{0}, {1} GB' -f $best.name, $gb)
    if ($gb -lt $NeedGpuGB) {
        return New-Check 'gpu' $false ('the GPU ' + $have + ' has less than ' + $NeedGpuGB + ' GB: Kimodo needs a larger NVIDIA GPU') $have $need
    }
    return New-Check 'gpu' $true ('NVIDIA GPU ' + $have) $have $need
}

function Test-Driver($machine) {
    $need = ('a driver for CUDA {0}.{1} or newer' -f $NeedCudaMajor, $NeedCudaMinor)
    if (-not $machine.driver) {
        return New-Check 'driver' $false 'no NVIDIA driver version could be read: install the current NVIDIA driver from https://www.nvidia.com/Download/index.aspx' 'unknown' $need
    }
    $tool = Find-Tool $GpuTool
    $cuda = $null
    try {
        $text = (& $tool 2>$null) -join "`n"
        # "CUDA Version: 12.8" on older drivers, "CUDA UMD Version: 13.4" on newer ones.
        $m = [regex]::Match($text, 'CUDA(?:\s+UMD)?\s+Version:\s*([0-9]+)\.([0-9]+)')
        if ($m.Success) { $cuda = $m.Groups[1].Value + '.' + $m.Groups[2].Value }
    } catch { $cuda = $null }
    $machine.cuda = $cuda
    $ok = $false
    if ($cuda) {
        $major = [int]$cuda.Split('.')[0]
        $minor = [int]$cuda.Split('.')[1]
        $ok = ($major -gt $NeedCudaMajor) -or ($major -eq $NeedCudaMajor -and $minor -ge $NeedCudaMinor)
        $have = ('driver {0}, CUDA {1}' -f $machine.driver, $cuda)
    } else {
        $v = $null
        if ([version]::TryParse($machine.driver, [ref]$v)) { $ok = ($v -ge $NeedDriverWindows) }
        $have = ('driver {0}' -f $machine.driver)
    }
    if ($ok) { return New-Check 'driver' $true ($have + ' (CUDA 12.8 or newer needed)') $have $need }
    return New-Check 'driver' $false ($have + ' is too old for CUDA 12.8: update the NVIDIA driver from https://www.nvidia.com/Download/index.aspx (version 570.65 or newer)') $have $need
}

function Test-Memory($machine) {
    $bytes = [double](Get-CimInstance -ClassName Win32_ComputerSystem).TotalPhysicalMemory
    $gb = Get-Gb $bytes
    $machine.memory_gb = $gb
    $need = ('{0} GB of memory' -f $NeedRamGB)
    $have = ('{0} GB' -f $gb)
    # A machine sold as N GB reports a little under N GiB; allow one GB for that.
    if ($gb -ge ($NeedRamGB - 1)) { return New-Check 'memory' $true ('memory ' + $have + ' (' + $NeedRamGB + ' GB needed)') $have $need }
    return New-Check 'memory' $false ('memory ' + $have + ' is under ' + $NeedRamGB + ' GB: the text encoder runs on the CPU and needs about 16 GB of it; use a machine with more memory') $have $need
}

function Test-Disk($machine, [string]$full) {
    $root = [System.IO.Path]::GetPathRoot($full)
    $machine.drive = $root
    $need = ('{0} GB free' -f $NeedGB)
    $free = $null
    try {
        $info = New-Object System.IO.DriveInfo($root)
        if ($info.IsReady) { $free = Get-Gb ([double]$info.AvailableFreeSpace) }
    } catch { $free = $null }
    $machine.free_gb = $free
    if ($null -eq $free) {
        return New-Check 'disk' $false ('the drive ' + $root + ' cannot be read: choose a folder on a local drive with -Folder') 'unknown' $need
    }
    $have = ('{0} GB free on {1}' -f $free, $root)
    if ($free -ge $NeedGB) { return New-Check 'disk' $true ('free space on ' + $root + ' ' + $free + ' GB (' + $NeedGB + ' GB needed)') $have $need }
    return New-Check 'disk' $false ('only ' + $free + ' GB free on ' + $root + ', ' + $NeedGB + ' GB needed: free space there or choose a folder on another drive with -Folder') $have $need
}

function Get-UvVersion([string]$path) {
    try {
        $out = (& $path --version 2>$null) -join ' '
        $m = [regex]::Match($out, '([0-9]+\.[0-9]+\.[0-9]+)')
        if ($m.Success) { return $m.Groups[1].Value }
    } catch { }
    return $null
}

function Read-Answer([string]$question) {
    Write-Host $question -NoNewline
    if ([Console]::IsInputRedirected) {
        $line = [Console]::In.ReadLine()
        if ($null -eq $line) { $line = '' }
        Write-Host ''
        return $line.Trim()
    }
    return ([string](Read-Host)).Trim()
}

function Update-PathFromRegistry {
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = ($machinePath + ';' + $userPath)
}

function Test-Uv($machine, [bool]$mayAsk) {
    $machine.winget = [bool](Find-Tool 'winget')
    $need = 'uv (makes the Python environment)'
    $uv = Find-Uv
    if (-not $uv -and $mayAsk -and $machine.winget) {
        Write-Host 'uv is needed to make the Python environment. It can be installed now with:'
        Write-Host '  winget install --id astral-sh.uv --accept-source-agreements --accept-package-agreements'
        $answer = Read-Answer 'Install uv now? Type yes to install: '
        if ($answer -eq 'yes') {
            & winget install --id astral-sh.uv -e --accept-source-agreements --accept-package-agreements
            Update-PathFromRegistry
            $uv = Find-Uv
        }
    }
    if (-not $uv) {
        if ($machine.winget) {
            $text = 'uv is not installed: run this script again and type yes to install it, or run "winget install --id astral-sh.uv" yourself'
        } else {
            $text = 'uv is not installed and winget is missing: install uv from ' + $UvInstallPage + ', then run this again'
        }
        return New-Check 'uv' $false $text 'not installed' $need
    }
    $version = Get-UvVersion $uv
    $machine.uv = $version
    if (-not $version) { $version = 'unknown version' }
    return New-Check 'uv' $true ('uv ' + $version) ('uv ' + $version) $need
}

function Get-GeneratorAt([int]$p) {
    try {
        $req = [System.Net.HttpWebRequest]::Create(('http://127.0.0.1:{0}/v1/status' -f $p))
        $req.Timeout = 2000
        $req.ReadWriteTimeout = 2000
        $req.Proxy = $null
        $res = $req.GetResponse()
        try {
            $reader = New-Object System.IO.StreamReader($res.GetResponseStream())
            $body = $reader.ReadToEnd() | ConvertFrom-Json
        } finally { $res.Close() }
        if ($body.protocol -and $body.generator) { return [string]$body.generator }
    } catch { }
    return $null
}

function Test-Port($machine) {
    $machine.port = $Port
    $need = ('port {0} free on 127.0.0.1' -f $Port)
    $inUse = $false
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $wait = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if ($wait.AsyncWaitHandle.WaitOne(500) -and $client.Connected) { $inUse = $true }
    } catch { } finally { $client.Close() }
    if (-not $inUse) {
        $listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Loopback, $Port)
        try { $listener.Start() } catch { $inUse = $true } finally { try { $listener.Stop() } catch { } }
    }
    $machine.port_free = (-not $inUse)
    if (-not $inUse) { return New-Check 'port' $true ('port ' + $Port + ' is free') ('port ' + $Port + ' free') $need }
    $name = Get-GeneratorAt $Port
    $machine.port_generator = $name
    if ($name) {
        return New-Check 'port' $true ('port ' + $Port + ' already answers as a GraphCode generator (' + $name + ')') ('port ' + $Port + ': generator ' + $name) $need
    }
    return New-Check 'port' $false ('port ' + $Port + ' is in use by another program: close it, or run this again with -Port and a free port such as ' + ($Port + 1)) ('port ' + $Port + ' in use') $need
}

function ConvertTo-AsciiJson($value) {
    $json = ConvertTo-Json -InputObject $value -Compress -Depth 6
    return [regex]::Replace($json, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
}

function Read-Accepted([string]$path) {
    $seen = @{}
    if (Test-Path -LiteralPath $path -PathType Leaf) {
        foreach ($line in [System.IO.File]::ReadAllLines($path)) {
            $parts = $line.Split(' ')
            if ($parts.Count -ge 3 -and $parts[1] -eq 'accepted') { $seen[$parts[0]] = $parts[2] }
        }
    }
    return $seen
}

# ---------------------------------------------------------------------------------------------------------------------
$full = [System.IO.Path]::GetFullPath($Folder)
$machine = [ordered]@{ gpu = $null; gpu_memory_gb = $null; driver = $null; cuda = $null; memory_gb = $null;
                       drive = $null; free_gb = $null; uv = $null; winget = $false; port = $Port; port_free = $false;
                       port_generator = $null }
$checks = @()
$checks += Test-Gpu $machine
$checks += Test-Driver $machine
$checks += Test-Memory $machine
$checks += Test-Disk $machine $full
$checks += Test-Uv $machine (-not $CheckOnly)
$checks += Test-Port $machine
$allOk = $true
foreach ($c in $checks) { if (-not $c.ok) { $allOk = $false } }

if ($CheckOnly) {
    $result = [ordered]@{ setup = 'kimodo'; check = 1; ok = $allOk; folder = $full; checks = $checks; machine = $machine }
    [Console]::Out.WriteLine((ConvertTo-AsciiJson $result))
    if ($allOk) { exit 0 } else { exit 2 }
}

Write-Host ('Kimodo setup for GraphCode Move, folder ' + $full)
foreach ($c in $checks) { Write-Host $c.line }
if (-not $allOk) {
    Write-Host 'STOP: fix the lines marked STOP above, then run this again. Nothing was installed or downloaded.'
    exit 2
}

# The licences: a typed yes to each, dated in accepted.txt. No yes, no download.
$acceptedPath = Join-Path $full 'accepted.txt'
$seen = Read-Accepted $acceptedPath
foreach ($l in $Licences) {
    if ($seen.ContainsKey($l.id)) {
        Write-Host ('OK: ' + $l.title + ' accepted on ' + $seen[$l.id])
        continue
    }
    Write-Host ''
    Write-Host ('Licence: ' + $l.title)
    Write-Host ('  Read it here: ' + $l.url)
    $answer = Read-Answer 'Do you accept this licence? Type yes to accept: '
    if ($answer -ne 'yes') {
        Write-Host ('STOP: the ' + $l.title + ' was not accepted, so nothing is downloaded. Run this again to accept it.')
        exit 2
    }
    if (-not (Test-Path -LiteralPath $full -PathType Container)) { New-Item -ItemType Directory -Path $full | Out-Null }
    $stamp = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture)
    $line = ($l.id + ' accepted ' + $stamp + ' ' + $l.url + "`r`n")
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::AppendAllText($acceptedPath, $line, $utf8)
    Write-Host ('OK: ' + $l.title + ' accepted on ' + $stamp)
}

Write-Host ''
Write-Host 'PREFLIGHT READY'
if ($PreflightOnly) { exit 0 }

# =====================================================================================================================
# The install half (S2). Each step is timed; a step whose marker is in setup-state is skipped.
# =====================================================================================================================
$Commit = '0c967d388652f7c70ed26ee4bbedc674e378d522'      # tag v1.2, measured here (Docs/Research/kimodo-installed-here.md)
$RepoUrl = 'https://github.com/nv-tlabs/kimodo'
$Model = 'Kimodo-SOMA-RP-v1.2'
$TorchIndex = 'https://download.pytorch.org/whl/cu128'
$TorchSpec = 'torch==2.11.0'
$NoCompilerLine = "No C++ compiler: Kimodo's foot clean-up is off; Move plants the feet itself."
$EncoderRepo = 'meta-llama/Meta-Llama-3-8B-Instruct'
$hfHome = Join-Path $full 'hf'
$encodersDir = Join-Path $full 'text-encoders'
function Get-EncoderDir([string]$repo) { return (Join-Path $encodersDir ($repo -replace '/', '\')) }
# The motion model goes to the Hugging Face cache (Kimodo reads it there); each text encoder repo to its own folder
# under text-encoders (TEXT_ENCODERS_DIR), downloaded with --local-dir: real files, no symlinks.
$Downloads = @(
    @{ repo = 'nvidia/Kimodo-SOMA-RP-v1.2'; size = 'about 1.1 GB'; extra = @(); marker = 'model-nvidia--Kimodo-SOMA-RP-v1.2';
       watch = (Join-Path $hfHome 'hub\models--nvidia--Kimodo-SOMA-RP-v1.2') },
    @{ repo = $EncoderRepo; size = 'about 16 GB'; extra = @('--exclude', 'original/*', '--local-dir', (Get-EncoderDir $EncoderRepo));
       marker = 'encoder-meta-llama--Meta-Llama-3-8B-Instruct'; watch = (Get-EncoderDir $EncoderRepo) },
    @{ repo = 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp'; size = 'small (adapter)';
       extra = @('--local-dir', (Get-EncoderDir 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp'));
       marker = 'encoder-McGill-NLP--LLM2Vec-Meta-Llama-3-8B-Instruct-mntp';
       watch = (Get-EncoderDir 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp') },
    @{ repo = 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised'; size = 'small (adapter)';
       extra = @('--local-dir', (Get-EncoderDir 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised'));
       marker = 'encoder-McGill-NLP--LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised';
       watch = (Get-EncoderDir 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised') }
)

$venv = Join-Path $full 'venv'
$VenvPython = $PythonTool
if (-not $VenvPython) { $VenvPython = Join-Path $venv 'Scripts\python.exe' }
$Hf = $HfTool
if (-not $Hf) { $Hf = Join-Path $venv 'Scripts\hf.exe' }
$Uv = Find-Uv
$state = Join-Path $full 'setup-state'
$takesDir = Join-Path $full 'takes'
$logs = Join-Path $full 'logs'
foreach ($d in @($full, $state, $hfHome, $logs)) {
    if (-not (Test-Path -LiteralPath $d -PathType Container)) { New-Item -ItemType Directory -Path $d | Out-Null }
}
# Every cache inside the folder, so nothing large lands elsewhere and deleting the folder removes it all.
$CacheEnv = @{ UV_CACHE_DIR = (Join-Path $full 'uvcache'); UV_PYTHON_INSTALL_DIR = (Join-Path $full 'python');
               PIP_CACHE_DIR = (Join-Path $full 'pipcache'); TORCH_HOME = (Join-Path $full 'torch');
               HF_HOME = $hfHome; HF_HUB_DISABLE_SYMLINKS_WARNING = '1';
               HF_HUB_DISABLE_XET = '1' }      # plain HTTP downloads: hf 1.33's xet hung at 1.4 GB here, plain ran
$timings = New-Object System.Collections.ArrayList

function Stop-Setup([string]$text) {
    Write-Host ('STOP: ' + $text)
    exit 2
}

function Test-Done([string]$name) { return (Test-Path -LiteralPath (Join-Path $state ($name + '.done')) -PathType Leaf) }

function Set-Done([string]$name, [string]$note) {
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText((Join-Path $state ($name + '.done')), $note, $utf8)
}

function Get-DoneNote([string]$name) { return [System.IO.File]::ReadAllText((Join-Path $state ($name + '.done'))) }

# Sets CacheEnv plus extra variables in this process (a started program inherits them); returns what to restore.
function Set-ToolEnv([hashtable]$extraEnv) {
    $saved = @{}
    $all = @{}
    foreach ($k in $CacheEnv.Keys) { $all[$k] = $CacheEnv[$k] }
    if ($extraEnv) { foreach ($k in $extraEnv.Keys) { $all[$k] = $extraEnv[$k] } }
    foreach ($k in $all.Keys) {
        $saved[$k] = [Environment]::GetEnvironmentVariable($k, 'Process')
        [Environment]::SetEnvironmentVariable($k, [string]$all[$k], 'Process')
    }
    return $saved
}

function Restore-ToolEnv([hashtable]$saved) {
    foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k], 'Process') }
}

# Runs a program with extra environment variables (restored after); its output goes to this window. Returns the exit code.
function Invoke-Tool([string]$exe, [string[]]$argv, [hashtable]$extraEnv) {
    $saved = Set-ToolEnv $extraEnv
    $oldPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & $exe @argv | Out-Host
        return $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $oldPreference
        Restore-ToolEnv $saved
    }
}

# Invoke-Tool, also returning what the program printed on both streams (to read why it failed): @{ code; text }.
function Invoke-ToolRead([string]$exe, [string[]]$argv, [hashtable]$extraEnv) {
    $saved = Set-ToolEnv $extraEnv
    $oldPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $lines = @(& $exe @argv 2>&1 | ForEach-Object { [string]$_ })
        $code = $LASTEXITCODE
        $lines | Out-Host
        return @{ code = $code; text = ($lines -join "`n") }
    } finally {
        $ErrorActionPreference = $oldPreference
        Restore-ToolEnv $saved
    }
}

function Get-TreeBytes([string]$dir) {
    $sum = [int64]0
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { return $sum }
    foreach ($f in @(Get-ChildItem -LiteralPath $dir -Recurse -Force -File -ErrorAction SilentlyContinue)) {
        $sum += [int64]$f.Length
    }
    return $sum
}

# One hf download, watched: when the files under $watchDir grow by nothing for $StallSeconds, the download is
# stopped (with the processes it started) and started again, which resumes. Returns the exit code of the run that
# ended by itself; STOPs after $StallTries stalled runs.
function Invoke-Download([string]$repo, [string[]]$argv, [string]$watchDir) {
    $pollMs = [int][Math]::Max(250, [Math]::Min(10000, $StallSeconds * 1000 / 6))
    $quoted = ($argv | ForEach-Object { '"' + $_ + '"' }) -join ' '
    for ($try = 1; $try -le $StallTries; $try++) {
        $saved = Set-ToolEnv $null
        try {
            $proc = Start-Process -FilePath $Hf -ArgumentList $quoted -NoNewWindow -PassThru
            $null = $proc.Handle          # keeps the exit code readable after the process ends
        } finally {
            Restore-ToolEnv $saved
        }
        $last = Get-TreeBytes $watchDir
        $still = [Diagnostics.Stopwatch]::StartNew()
        $stalled = $false
        while (-not $proc.WaitForExit($pollMs)) {
            $now = Get-TreeBytes $watchDir
            if ($now -ne $last) {
                $last = $now
                $still.Restart()
            } elseif ($still.Elapsed.TotalSeconds -ge $StallSeconds) {
                $stalled = $true
                & (Join-Path $env:SystemRoot 'System32\taskkill.exe') /T /F /PID $proc.Id 2>&1 | Out-Null
                $proc.WaitForExit(15000) | Out-Null
                break
            }
        }
        if (-not $stalled) {
            $proc.WaitForExit()
            return $proc.ExitCode
        }
        Write-Host ('  ' + $repo + ' made no progress for ' + $StallSeconds + ' s, so it was stopped (try ' + $try + ' of ' + $StallTries + ').')
        if ($try -lt $StallTries) { Write-Host '  Starting it again; it resumes where it stopped.' }
    }
    Stop-Setup ('the download of ' + $repo + ' keeps stalling; check the network, then run this again and it resumes where it stopped')
}

function Start-Step([int]$n, [string]$name) {
    Write-Host ''
    Write-Host ('STEP {0}/8 {1}' -f $n, $name)
    return [Diagnostics.Stopwatch]::StartNew()
}

function Complete-Step([int]$n, [string]$name, $watch, [string]$how) {
    $seconds = [Math]::Round($watch.Elapsed.TotalSeconds, 1)
    [void]$timings.Add(('{0} {1}: {2} ({3} s)' -f $n, $name, $how, $seconds))
    Write-Host ('  {0} in {1} s' -f $how, $seconds)
}

function Find-Compiler {
    if ($VsWhere -and (Test-Path -LiteralPath $VsWhere -PathType Leaf)) {
        try {
            $vs = @(& $VsWhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath 2>$null)
            if ($vs.Count -gt 0 -and ([string]$vs[0]).Trim()) { return ('MSVC (' + ([string]$vs[0]).Trim() + ')') }
        } catch { }
    }
    $gxx = Find-Tool $CxxTool
    if ($gxx) { return ('MinGW g++ (' + $gxx + ')') }
    return $null
}

# Not Get-FileHash: run from PowerShell 7, Windows PowerShell finds 7's utility module first and loses that cmdlet.
function Test-SameFile([string]$a, [string]$b) {
    if (-not (Test-Path -LiteralPath $b -PathType Leaf)) { return $false }
    $x = [System.IO.File]::ReadAllBytes($a)
    $y = [System.IO.File]::ReadAllBytes($b)
    if ($x.Length -ne $y.Length) { return $false }
    for ($i = 0; $i -lt $x.Length; $i++) { if ($x[$i] -ne $y[$i]) { return $false } }
    return $true
}

function Test-LfsPointers([string]$root) {
    $assets = Join-Path $root 'kimodo\assets'
    if (-not (Test-Path -LiteralPath $assets -PathType Container)) { return $null }
    foreach ($f in (Get-ChildItem -LiteralPath $assets -Recurse -File | Where-Object { $_.Length -lt 1024 })) {
        $head = [System.IO.File]::ReadAllText($f.FullName)
        if ($head.StartsWith('version https://git-lfs')) { return $f.FullName }
    }
    return $null
}

function Invoke-Local([string]$method, [string]$url, [string]$body, [int]$timeoutMs) {
    $req = [System.Net.HttpWebRequest]::Create($url)
    $req.Method = $method
    $req.Proxy = $null
    $req.Timeout = $timeoutMs
    $req.ReadWriteTimeout = $timeoutMs
    if ($body) {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
        $req.ContentType = 'application/json'
        $req.ContentLength = $bytes.Length
        $stream = $req.GetRequestStream()
        $stream.Write($bytes, 0, $bytes.Length)
        $stream.Close()
    }
    $res = $null
    try { $res = $req.GetResponse() } catch [System.Net.WebException] {
        $res = $_.Exception.Response
        if ($null -eq $res) { throw }
    }
    try {
        $reader = New-Object System.IO.StreamReader($res.GetResponseStream(), [System.Text.Encoding]::UTF8)
        $text = $reader.ReadToEnd()
        return @{ code = [int]$res.StatusCode; body = ($text | ConvertFrom-Json) }
    } finally { $res.Close() }
}

function ConvertTo-JsonString([string]$s) {
    $out = New-Object System.Text.StringBuilder
    [void]$out.Append('"')
    foreach ($ch in $s.ToCharArray()) {
        $c = [int]$ch
        if ($ch -eq '"') { [void]$out.Append('\"') }
        elseif ($ch -eq '\') { [void]$out.Append('\\') }
        elseif ($c -lt 32) { [void]$out.Append(('\u{0:x4}' -f $c)) }
        else { [void]$out.Append($ch) }
    }
    [void]$out.Append('"')
    return $out.ToString()
}

# The request's id (contract 4.4): the first 16 hex of SHA-256 over the canonical JSON, sorted keys, no spaces.
function Get-RequestId([string]$generator, [string]$model, [int]$fps, [string]$prompt, [int]$frames, [int]$seed, [int]$samples) {
    $canonical = '{"fps":' + $fps + ',"frames":' + $frames + ',"generator":' + (ConvertTo-JsonString $generator) +
                 ',"model":' + (ConvertTo-JsonString $model) + ',"prompt":' + (ConvertTo-JsonString $prompt) +
                 ',"samples":' + $samples + ',"seed":' + $seed + '}'
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $hash = $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($canonical))
    return (-join ($hash | ForEach-Object { $_.ToString('x2') })).Substring(0, 16)
}

if (-not $Uv) { Stop-Setup 'uv is not installed: run this script again and type yes to install it' }

# ---- 1 source ------------------------------------------------------------------------------------------------------
$kimodoDir = Join-Path $full 'kimodo'
$w = Start-Step 1 'source: Kimodo at its pinned commit'
if ((Test-Done 'source') -and (Test-Path -LiteralPath (Join-Path $kimodoDir 'setup.py') -PathType Leaf)) {
    Complete-Step 1 'source' $w 'skipped (done before)'
} else {
    $downloadDir = Join-Path $full 'downloads'
    if (-not (Test-Path -LiteralPath $downloadDir)) { New-Item -ItemType Directory -Path $downloadDir | Out-Null }
    $zip = $SourceZip
    if (-not $zip) {
        $zip = Join-Path $downloadDir ('kimodo-' + $Commit + '.zip')
        $url = $RepoUrl + '/archive/' + $Commit + '.zip'
        Write-Host ('  downloading ' + $url)
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        $oldProgress = $ProgressPreference
        $ProgressPreference = 'SilentlyContinue'
        try { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip } catch {
            Stop-Setup ('the download of Kimodo from GitHub failed (' + $_.Exception.Message + '): check the network and run this again')
        } finally { $ProgressPreference = $oldProgress }
    }
    if (-not (Test-Path -LiteralPath $zip -PathType Leaf)) { Stop-Setup ('the source zip ' + $zip + ' is missing') }
    $unpack = Join-Path $downloadDir ('unpack-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
    # Not Expand-Archive: run from PowerShell 7, Windows PowerShell loads 7's archive module, which fails on .NET Framework.
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $unpack)
    $top = @(Get-ChildItem -LiteralPath $unpack -Directory)
    if ($top.Count -ne 1 -or -not (Test-Path -LiteralPath (Join-Path $top[0].FullName 'setup.py') -PathType Leaf)) {
        Stop-Setup ('the zip ' + $zip + ' does not hold one Kimodo folder with setup.py')
    }
    $pointer = Test-LfsPointers $top[0].FullName
    if ($pointer) {
        Stop-Setup ('the zip holds a Git LFS pointer instead of the file (' + $pointer + '): Kimodo must be fetched with its LFS files; tell GraphCode support')
    }
    if (Test-Path -LiteralPath $kimodoDir) {
        Write-Host ('  removing an unfinished earlier copy at ' + $kimodoDir)
        Remove-Item -LiteralPath $kimodoDir -Recurse -Force
    }
    Move-Item -LiteralPath $top[0].FullName -Destination $kimodoDir
    Remove-Item -LiteralPath $unpack -Recurse -Force
    if (-not $SourceZip) { Remove-Item -LiteralPath $zip -Force }
    Set-Done 'source' $Commit
    Complete-Step 1 'source' $w 'unpacked'
}

# ---- 2 python ------------------------------------------------------------------------------------------------------
$w = Start-Step 2 'python: the environment, PyTorch and Kimodo'
$did = @()
if ((Test-Done 'venv') -and (Test-Path -LiteralPath $VenvPython -PathType Leaf)) { $did += 'venv skipped' } else {
    $code = Invoke-Tool $Uv @('venv', '--python', '3.11', $venv) $null
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $VenvPython -PathType Leaf)) { Stop-Setup 'uv could not make the Python 3.11 environment; run this again, and if it fails again check the network' }
    Set-Done 'venv' 'python 3.11'
    $did += 'venv made'
}
if (Test-Done 'torch') { $did += 'PyTorch skipped' } else {
    Write-Host ('  PyTorch for CUDA 12.8 (about 2.6 GB) from ' + $TorchIndex)
    $code = Invoke-Tool $Uv @('pip', 'install', '--python', $VenvPython, $TorchSpec, 'torchvision', '--index-url', $TorchIndex) $null
    if ($code -ne 0) { Stop-Setup 'PyTorch did not install; run this again (the download resumes from the cache)' }
    Set-Done 'torch' $TorchSpec
    $did += 'PyTorch installed'
}
if (Test-Done 'kimodo') { $did += ('Kimodo skipped (' + (Get-DoneNote 'kimodo') + ')') } else {
    $compiler = Find-Compiler
    $git = Find-Tool $GitTool
    $build = [bool]($compiler -and $git)
    $kimodoEnv = @{ PATH = ((Split-Path -Parent $VenvPython) + ';' + $env:PATH) }
    if ($build) {
        Write-Host ('  C++ compiler found, ' + $compiler + ': Kimodo''s foot clean-up (MotionCorrection) is built.')
        $code = Invoke-Tool $Uv @('pip', 'install', '--python', $VenvPython, 'cmake') $null
        if ($code -ne 0) { Stop-Setup 'cmake did not install into the environment; run this again' }
    } else {
        if ($compiler) {
            Write-Host "No git: Kimodo's foot clean-up is off (its build fetches pybind11 with git); Move plants the feet itself."
        } else {
            Write-Host $NoCompilerLine
        }
        $kimodoEnv['SKIP_MOTION_CORRECTION_IN_SETUP'] = '1'
    }
    $code = Invoke-Tool $Uv @('pip', 'install', '--python', $VenvPython, '-e', $kimodoDir) $kimodoEnv
    if ($code -ne 0) { Stop-Setup 'Kimodo did not install into the environment; run this again, and if it fails again send logs to GraphCode support' }
    if (-not (Test-Path -LiteralPath $Hf -PathType Leaf)) {
        # Kimodo brings huggingface_hub; its "hf" command is there from version 0.34. Install it if it is not.
        $code = Invoke-Tool $Uv @('pip', 'install', '--python', $VenvPython, '--upgrade', 'huggingface_hub') $null
        if ($code -ne 0 -or -not (Test-Path -LiteralPath $Hf -PathType Leaf)) { Stop-Setup ('the Hugging Face tool did not install at ' + $Hf + '; run this again') }
    }
    $route = 'foot clean-up off'
    if ($build) { $route = 'foot clean-up built' }
    Set-Done 'kimodo' $route
    $did += ('Kimodo installed, ' + $route)
}
Complete-Step 2 'python' $w ($did -join '; ')

# ---- 3 access ------------------------------------------------------------------------------------------------------
$w = Start-Step 3 'access: Hugging Face (the text encoder is gated)'
$allDownloaded = $true
foreach ($d in $Downloads) { if (-not (Test-Done $d.marker)) { $allDownloaded = $false } }
if ($allDownloaded) {
    Complete-Step 3 'access' $w 'skipped (every model is downloaded)'
} else {
    if (-not (Test-Path -LiteralPath $Hf)) { Stop-Setup ('the Hugging Face tool is missing at ' + $Hf + ': run this again') }
    $code = Invoke-Tool $Hf @('auth', 'whoami') $null
    if ($code -eq 0) {
        Write-Host '  already signed in to Hugging Face'
    } else {
        $accessPage = 'https://huggingface.co/' + $EncoderRepo
        Write-Host ''
        Write-Host '  Steps only you can do, in your own Hugging Face account:'
        Write-Host ('  1. On ' + $accessPage + ' accept Meta''s Llama 3 licence and ask for access (Meta approves it by hand).')
        Write-Host '  2. Below, hf shows a code and the page hf.co/oauth/device: open that page and type the code shown.'
        Write-Host '  3. Approve the sign-in there, then come back to this window. This script never sees a password or a token.'
        if ($NoBrowser) {
            Write-Host ('  Page: ' + $accessPage)
        } else {
            Start-Process $accessPage
        }
        $code = Invoke-Tool $Hf @('auth', 'login', '--no-add-to-git-credential') $null
        if ($code -ne 0) { Stop-Setup 'the Hugging Face sign-in did not finish; run this again to sign in' }
    }
    $access = Invoke-ToolRead $Hf @('download', $EncoderRepo, 'config.json', '--local-dir', (Get-EncoderDir $EncoderRepo)) $null
    if ($access.code -ne 0) {
        $accessPage = 'https://huggingface.co/' + $EncoderRepo
        # Hugging Face's own refusal (huggingface_hub's GatedRepoError and its HTTP 401/403) is the only WAITING:
        # the hub's client turns a connection it could not make into a local-cache miss, which is no answer at all.
        if ($access.text -match '(?i)gated|\b40[13]\b|restricted|authorized list|awaiting a review|ask for access') {
            Write-Host ''
            Write-Host ('WAITING FOR ACCESS: Hugging Face has not granted your account access to ' + $EncoderRepo + ' yet.')
            Write-Host ('  Meta approves requests by hand. When ' + $accessPage + ' says you have access, run this script again;')
            Write-Host '  everything finished so far is kept and skipped.'
            exit 3
        }
        if ($access.text -match '(?i)connect|timed? ?out|getaddrinfo|name resolution|max retries|LocalEntryNotFound|local cache|internet connection|ssl|proxy') {
            Stop-Setup ('huggingface.co did not answer (the lines above say why): check this machine''s internet connection (and its proxy, if it uses one), then run this again; everything finished so far is kept')
        }
        Stop-Setup ('the access check on ' + $EncoderRepo + ' failed (the lines above say why). If ' + $accessPage + ' says you have access, check the connection to huggingface.co and run this again')
    }
    Complete-Step 3 'access' $w 'access granted'
}

# ---- 4 models ------------------------------------------------------------------------------------------------------
$w = Start-Step 4 'models: the motion model and the text encoder'
foreach ($d in $Downloads) { Write-Host ('  ' + $d.repo + ': ' + $d.size) }
$got = @()
foreach ($d in $Downloads) {
    if (Test-Done $d.marker) { continue }
    $argv = @('download', $d.repo) + $d.extra
    $code = Invoke-Download $d.repo $argv $d.watch
    if ($code -ne 0) { Stop-Setup ('the download of ' + $d.repo + ' stopped; run this again and it resumes where it stopped') }
    Set-Done $d.marker $d.repo
    $got += $d.repo
}
# Every download is complete: the *.incomplete pieces left in its own folders (by a stopped or stalled run) go.
$leftover = @()
foreach ($root in @($hfHome, $encodersDir)) {
    if (Test-Path -LiteralPath $root -PathType Container) {
        $leftover += @(Get-ChildItem -LiteralPath $root -Recurse -Force -File -Filter '*.incomplete' -ErrorAction SilentlyContinue)
    }
}
foreach ($f in $leftover) { Remove-Item -LiteralPath $f.FullName -Force }
$how = 'skipped (downloaded before)'
if ($got.Count -gt 0) { $how = 'downloaded ' + ($got -join ', ') }
if ($leftover.Count -gt 0) { $how += ('; removed ' + $leftover.Count + ' leftover .incomplete piece(s)') }
Complete-Step 4 'models' $w $how

# ---- 5 adapter -----------------------------------------------------------------------------------------------------
$w = Start-Step 5 'adapter: GraphCode''s files'
$sources = @()
if ($AdapterSource) {
    foreach ($n in @('gc_generator_kimodo.py', 'gc_generator_server.py', 'gc_take_writer.py', 'gc_keys.py')) { $sources += (Join-Path $AdapterSource $n) }
} else {
    $sources = @((Join-Path $PSScriptRoot 'gc_generator_kimodo.py'),
                 (Join-Path $PSScriptRoot '..\Common\gc_generator_server.py'),
                 (Join-Path $PSScriptRoot '..\Common\gc_take_writer.py'),
                 (Join-Path $PSScriptRoot '..\Common\gc_keys.py'))
}
$copied = 0
foreach ($src in $sources) {
    if (-not (Test-Path -LiteralPath $src -PathType Leaf)) { Stop-Setup ('GraphCode''s adapter file ' + $src + ' is missing: reinstall GraphCode Move') }
    $dst = Join-Path $full (Split-Path -Leaf $src)
    $same = Test-SameFile $src $dst
    if (-not $same) { Copy-Item -LiteralPath $src -Destination $dst -Force; $copied += 1 }
}
if ($copied -eq 0) { Complete-Step 5 'adapter' $w 'skipped (up to date)' } else { Complete-Step 5 'adapter' $w ('copied ' + $copied + ' file(s)') }

# ---- 6 encoder -----------------------------------------------------------------------------------------------------
$w = Start-Step 6 'encoder: where the text encoder runs'
$runEnv = [ordered]@{ HF_HOME = $hfHome; HF_HUB_OFFLINE = '1'; TEXT_ENCODER_MODE = 'local';
                      TEXT_ENCODERS_DIR = $encodersDir }
if ($null -eq $machine.gpu_memory_gb -or $machine.gpu_memory_gb -lt 20) {
    $runEnv['TEXT_ENCODER_DEVICE'] = 'cpu'
    Complete-Step 6 'encoder' $w ('on the CPU (the GPU has ' + $machine.gpu_memory_gb + ' GB, under 20)')
} else {
    Complete-Step 6 'encoder' $w ('on the GPU (' + $machine.gpu_memory_gb + ' GB)')
}

# ---- 7 smoke -------------------------------------------------------------------------------------------------------
$w = Start-Step 7 'smoke: one 2-second walk'
$probe = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Loopback, 0)
$probe.Start()
$smokePort = $probe.LocalEndpoint.Port
$probe.Stop()
$adapter = Join-Path $full 'gc_generator_kimodo.py'
$argList = @($adapter, '--port', [string]$smokePort, '--model', $Model, '--takes-dir', $takesDir,
             '--parent-pid', [string]$PID, '--idle-minutes', '10')
$quoted = ($argList | ForEach-Object { '"' + $_ + '"' }) -join ' '
$saved = @{}
foreach ($k in $runEnv.Keys) {
    $saved[$k] = [Environment]::GetEnvironmentVariable($k, 'Process')
    [Environment]::SetEnvironmentVariable($k, [string]$runEnv[$k], 'Process')
}
$errLog = Join-Path $logs 'smoke.err.txt'
try {
    $proc = Start-Process -FilePath $VenvPython -ArgumentList $quoted -WorkingDirectory $full -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $logs 'smoke.out.txt') -RedirectStandardError $errLog
} finally {
    foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k], 'Process') }
}
$base = 'http://127.0.0.1:' + $smokePort
$deadline = (Get-Date).AddSeconds($SmokeTimeoutSec)
$status = $null
try {
    while ($true) {
        if ($proc.HasExited) { Stop-Setup ('the Kimodo adapter stopped while starting; its messages are in ' + $errLog) }
        if ((Get-Date) -gt $deadline) { Stop-Setup ('the Kimodo adapter was not ready within ' + $SmokeTimeoutSec + ' s; its messages are in ' + $errLog) }
        try { $status = (Invoke-Local 'GET' ($base + '/v1/status') '' 2000).body } catch { $status = $null }
        if ($status -and $status.state -eq 'ready') { break }
        if ($status -and $status.state -eq 'failed') { Stop-Setup ('Kimodo failed to load: ' + $status.error) }
        Start-Sleep -Milliseconds 1000
    }
    $prompt = 'A person walks forward.'
    if ($status.PSObject.Properties.Name -contains 'text' -and $status.text -eq $false) {
        $prompt = ''
        Write-Host '  the text encoder did not load, so the smoke test uses an empty prompt'
    }
    $fps = [int]$status.fps
    $frames = 2 * $fps + 1
    $id = Get-RequestId ([string]$status.generator) ([string]$status.model) $fps $prompt $frames 1 1
    $body = '{"id":"' + $id + '","prompt":' + (ConvertTo-JsonString $prompt) + ',"frames":' + $frames + ',"seed":1,"samples":1}'
    $answer = Invoke-Local 'POST' ($base + '/v1/generate') $body ($SmokeTimeoutSec * 1000)
    if ($answer.code -ne 200) { Stop-Setup ('the smoke test walk failed: ' + $answer.body.error) }
    foreach ($t in $answer.body.takes) {
        if (-not (Test-Path -LiteralPath $t.glb -PathType Leaf) -or -not (Test-Path -LiteralPath $t.json -PathType Leaf)) {
            Stop-Setup ('the smoke test did not write its take files under ' + $takesDir)
        }
    }
    $smokeNote = ('2 s walk made in ' + $answer.body.seconds_taken + ' s, ' + $answer.body.takes.Count + ' take, id ' + $id)
} finally {
    if (-not $proc.HasExited) { $proc.Kill(); $proc.WaitForExit(10000) | Out-Null }
}
Complete-Step 7 'smoke' $w $smokeNote

# ---- 8 register ----------------------------------------------------------------------------------------------------
$w = Start-Step 8 'register: generator.json'
$generator = [ordered]@{
    contract = 1
    name = 'kimodo'
    title = 'Kimodo (NVIDIA)'
    port = $Port
    start = [ordered]@{
        exe = $VenvPython
        args = @($adapter, '--port', [string]$Port, '--model', $Model, '--takes-dir', $takesDir)
        cwd = $full
        env = $runEnv
    }
    takes_dir = $takesDir
    installed = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture)
    source = [ordered]@{ repo = $RepoUrl; commit = $Commit }
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $full 'generator.json'), (ConvertTo-AsciiJson $generator), $utf8)
$registerNote = 'wrote ' + (Join-Path $full 'generator.json')
# The editor looks in -RegisterIn and in its folders one deep, naming each generator by its folder. An install anywhere
# else (another drive) is written there as well, as Kimodo, its paths all absolute, so it is found with no setting.
$removeToo = ''
if ($RegisterIn) {
    $registerRoot = [System.IO.Path]::GetFullPath($RegisterIn).TrimEnd('\')
    $installDir = $full.TrimEnd('\')
    $parent = [System.IO.Path]::GetDirectoryName($installDir)
    $inRoot = [string]::Equals($parent, $registerRoot, [StringComparison]::OrdinalIgnoreCase) -or
              [string]::Equals($installDir, $registerRoot, [StringComparison]::OrdinalIgnoreCase)
    if (-not $inRoot) {
        $there = Join-Path $registerRoot 'Kimodo'
        if (Test-Path -LiteralPath (Join-Path $there 'setup-state') -PathType Container) {
            Write-Host ('  NOTE: ' + $there + ' holds another Kimodo install, and the editor uses that one. To use this one,')
            Write-Host ('  delete that folder (everything in it was made by its setup) and run this again.')
            $registerNote += '; not registered in ' + $registerRoot + ' (another install is there)'
        } else {
            New-Item -ItemType Directory -Force -Path $there | Out-Null
            [System.IO.File]::WriteAllText((Join-Path $there 'generator.json'), (ConvertTo-AsciiJson $generator), $utf8)
            $registerNote += ' and ' + (Join-Path $there 'generator.json') + ' (where the editor finds it)'
            $removeToo = $there
        }
    }
}
Complete-Step 8 'register' $w $registerNote

Write-Host ''
foreach ($t in $timings) { Write-Host ('  ' + $t) }
if ($removeToo) { Write-Host ('  To remove it later: delete ' + $full + ' and ' + $removeToo + '.') }
else { Write-Host ('  To remove it later: delete ' + $full + '.') }
Write-Host 'READY'
exit 0
