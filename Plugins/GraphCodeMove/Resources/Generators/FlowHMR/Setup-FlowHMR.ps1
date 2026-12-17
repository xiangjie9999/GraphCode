<#
.SYNOPSIS
  Sets up the FlowHMR video-to-motion generator for GraphCode Move: checks the machine, says the steps that are yours
  alone, lists what it installs with each publisher's licence (PREFLIGHT READY), then installs it into one folder and
  ends with READY. -PreflightOnly stops after that list.

  Exit codes: 0 READY (or PREFLIGHT READY with -PreflightOnly, or -CheckOnly all OK); 2 STOP (a line says what to do);
  3 WAITING FOR YOUR FILES (the files only you can download are not found yet; run this again once they are).

  The install, each step timed, each skipped when it finished before (markers in <Folder>\setup-state):
    1 source      FlowHMR, SAM 3D Body's code and YOLOX at their pinned commits, as GitHub zips (no git needed), into
                  <Folder>\flowhmr and its third_party folder
    2 python      uv makes <Folder>\venv (Python 3.10, kept in <Folder>\python); PyTorch 2.7.1 for CUDA 12.8; FlowHMR's
                  own requirements (its CUDA 11.8 PyTorch pin left out); YOLOX; pycolmap (SimpleVO, the moving camera)
    3 weights     the public files, each checked by size and SHA-256: the FlowHMR checkpoint, the YOLOX-L person
                  detector, the SMPL joint regressor; downloads resume
    4 dinov3      DINOv3's code (SAM 3D Body's backbone loads it with torch.hub) at its pinned commit, put once where
                  torch.hub keeps it in <Folder>\torch, so the model never fetches it itself
    5 your files  the files only you can download, found in your Downloads folder (or -ImportFrom) and checked: SAM 3D
                  Body's three files by size and SHA-256; your SMPL+H archive is listed first, and only its
                  neutral\model.npz is taken out and checked (16 shape components). Each is put in place with a hard link
                  (or a copy on another drive); your downloads stay where they are. Missing: WAITING FOR YOUR FILES.
    6 adapter     GraphCode's adapter files copied into <Folder>
    7 smoke       the adapter started on a free port, one take of 30 frames from the model's own example video (fixed
                  camera), both take files checked, the adapter stopped
    8 register    <Folder>\generator.json written (contract 1); an install outside -RegisterIn is also registered there
                  as FlowHMR, so the editor finds it with no setting. READY
  Every cache and download stays inside <Folder>.

.DESCRIPTION
  Each check prints one line, "OK: ..." or "STOP: <what to do>":
    gpu      an NVIDIA GPU and its memory (nvidia-smi)
    driver   the driver supports CUDA 12.8 or newer (the installed PyTorch is built for CUDA 12.8)
    memory   system memory of at least 16 GB
    disk     at least 30 GB free on the folder's drive
    uv       uv present (it makes the Python 3.10 environment); if not, it offers "winget install --id astral-sh.uv"
             after a typed yes (where winget is missing, it gives the link to uv's installer page)
    port     the port free on 127.0.0.1 (or already answering as a GraphCode generator)

  Then YOUR STEPS, which no script can do for you (printed, never done):
    1 a Hugging Face account, and access to SAM 3D Body (the body features) requested on its page and granted
    2 SAM 3D Body's three files downloaded in your browser, signed in to your account
    3 registering at the MANO site and downloading the extended SMPL+H model (smplh.tar.xz) yourself
  This script never signs in anywhere and never reads, stores, prints or asks for a token or a password.
  Then what it installs: each model, where it comes from and a link to its publisher's licence. Nothing is asked or
  recorded: each licence is yours to read and accept on its publisher's own site.

  -CheckOnly prints the checks as JSON on ONE line (ASCII; anything else escaped as \uXXXX), asks nothing, creates
  nothing, and exits 0 when every check is OK, else 2:

    {"setup":"flowhmr","check":1,"ok":<bool>,"folder":"<full path>",
     "checks":[{"id":"gpu|driver|memory|disk|uv|port","ok":<bool>,"line":"OK: ...|STOP: ...",
                "have":"<what this machine has>","need":"<what is needed>"}, ...],
     "machine":{"gpu":..,"gpu_memory_gb":..,"driver":..,"cuda":..,"memory_gb":..,"drive":..,"free_gb":..,
                "uv":..,"winget":<bool>,"port":<int>,"port_free":<bool>,"port_generator":..},
     "your_steps":[{"id":"hf-access|sam-files|smplh","text":"...","url":"..."}, ...]}

  Sizes are GB of 2^30 bytes, rounded to 0.1. Needs no administrator rights. Windows PowerShell 5.1 or PowerShell 7.

.PARAMETER Folder
  Where FlowHMR goes. Default %LOCALAPPDATA%\GraphCode\Generators\FlowHMR.
.PARAMETER RegisterIn
  The folder the editor finds generators in: its gc.Move.GeneratorUserFolder, by default
  %LOCALAPPDATA%\GraphCode\Generators. An install elsewhere is registered there too (step 8).
.PARAMETER CheckOnly
  Print the checks as one JSON line and exit 0 (all OK) or 2.
.PARAMETER Port
  The port the generator will listen on, on 127.0.0.1. Default 47861 (the text generator's is 47860).
.PARAMETER NeedGB
  Free space needed on the folder's drive, GB. Default 30.
.PARAMETER NeedRamGB
  System memory needed, GB. Default 16.
.PARAMETER NeedGpuGB
  GPU memory needed, GB. Default 11 (the authors' figure for 300 frames with a fixed camera).
.PARAMETER GpuTool
  The NVIDIA tool to ask. Default nvidia-smi (tests name a missing one).
.PARAMETER UvTool
  The uv command. Default uv (tests name a missing one).
.PARAMETER PreflightOnly
  Stop after the checks, your steps and the list of what is installed, with PREFLIGHT READY.
.PARAMETER ImportFrom
  Where to look for the files only you can download (step 5): files or folders, several separated by ; (as in PATH).
  Default: your Downloads folder.
.PARAMETER CacheFrom
  An earlier FlowHMR folder on this machine to take every public file from instead of downloading it: the pinned code
  (as zips in its downloads folder, or archived from its git checkout), the uv cache (then uv runs offline), Python,
  the weights and DINOv3's code. Every file is checked exactly as a download is. The steps and their order are the same.
.PARAMETER NoBrowser
  Print the download pages instead of opening them.
.PARAMETER SmokeTimeoutSec
  How long the smoke test may take to load the model and make its take. Default 1200.
#>
[CmdletBinding()]
param(
    [string]$Folder = (Join-Path $env:LOCALAPPDATA 'GraphCode\Generators\FlowHMR'),
    [string]$RegisterIn = (Join-Path $env:LOCALAPPDATA 'GraphCode\Generators'),
    [switch]$CheckOnly,
    [int]$Port = 47861,
    [double]$NeedGB = 30,
    [double]$NeedRamGB = 16,
    [double]$NeedGpuGB = 11,
    [string]$GpuTool = 'nvidia-smi',
    [string]$UvTool = 'uv',
    [switch]$PreflightOnly,
    [string[]]$ImportFrom = @(),
    [string]$CacheFrom = '',
    [switch]$NoBrowser,
    [int]$SmokeTimeoutSec = 1200
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$NeedCudaMajor = 12
$NeedCudaMinor = 8
$NeedDriverWindows = [version]'570.65'     # first Windows driver for CUDA 12.8 (NVIDIA CUDA release notes)
$UvInstallPage = 'https://docs.astral.sh/uv/getting-started/installation/'
$SamRepo = 'facebook/sam-3d-body-dinov3'
$SamRevision = '11aaa346c7204874a1cbafe3d39a979080b2c55a'
$SamPage = 'https://huggingface.co/' + $SamRepo
$ManoPage = 'https://mano.is.tue.mpg.de/download.php'
# What setup puts in the folder, where each comes from and its publisher's licence. Printed, never asked: each model's
# licence is the user's to read and accept on its publisher's own site (owner ruling, 8 Dec 2026).
$Models = @(
    @{ what = 'FlowHMR code'; from = 'github.com/flowhmr/flowhmr'; licence = 'Apache-2.0, https://github.com/flowhmr/flowhmr/blob/main/LICENSE' },
    @{ what = 'FlowHMR weights'; from = 'huggingface.co/fafsaf1/flowhmr-0.46B'; licence = 'on its page, https://huggingface.co/fafsaf1/flowhmr-0.46B' },
    @{ what = 'SAM 3D Body code and weights'; from = 'github.com/facebookresearch/sam-3d-body, ' + $SamPage.Substring(8) + ' (you download the weights)';
       licence = 'SAM License, https://github.com/facebookresearch/sam-3d-body/blob/main/LICENSE' },
    @{ what = 'DINOv3 code'; from = 'github.com/facebookresearch/dinov3'; licence = 'DINOv3 License, https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md' },
    @{ what = 'YOLOX code and YOLOX-L weights'; from = 'github.com/Megvii-BaseDetection/YOLOX'; licence = 'Apache-2.0, https://github.com/Megvii-BaseDetection/YOLOX/blob/main/LICENSE' },
    @{ what = 'SMPL joint regressor'; from = 'github.com/zju3dv/GVHMR'; licence = 'its repository, https://github.com/zju3dv/GVHMR' },
    @{ what = 'SMPL+H body model'; from = 'mano.is.tue.mpg.de (you download it)'; licence = 'MANO licence, accepted when you register, https://mano.is.tue.mpg.de/' }
)
$YourSteps = @(
    [ordered]@{ id = 'hf-access';
                text = 'Make a Hugging Face account if you have none, open the SAM 3D Body page, request access and wait until it is granted. Only you can do this.';
                url = $SamPage },
    [ordered]@{ id = 'sam-files';
                text = 'Once access is granted, download SAM 3D Body''s three files in your browser, signed in: model.ckpt, model_config.yaml and assets/mhr_model.pt (the install prints each link). Leave them in your Downloads folder; the install finds them there. This script never signs in and never sees a token.';
                url = ($SamPage + '/tree/' + $SamRevision) },
    [ordered]@{ id = 'smplh';
                text = 'Register at the MANO site, accept its licence there, and download the "Extended SMPL+H model" (smplh.tar.xz) yourself into your Downloads folder. The install takes only its neutral model.npz; GraphCode never ships or copies it. The body and every take are made on this machine from your own model file, and nothing made from it is ever shipped, packed or bundled.';
                url = $ManoPage }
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
        return New-Check 'gpu' $false ('no NVIDIA GPU tool (' + $GpuTool + ') found: FlowHMR needs an NVIDIA GPU with its driver installed; install the driver from https://www.nvidia.com/Download/index.aspx and run this again') 'no nvidia-smi' $need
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
        return New-Check 'gpu' $false ('nvidia-smi found no NVIDIA GPU: FlowHMR needs one; check the card and its driver, then run this again') 'none' $need
    }
    $gb = [Math]::Round($best.mib / 1024.0, 1)
    $machine.gpu = $best.name
    $machine.gpu_memory_gb = $gb
    $machine.driver = $best.driver
    $have = ('{0}, {1} GB' -f $best.name, $gb)
    if ($gb -lt $NeedGpuGB) {
        return New-Check 'gpu' $false ('the GPU ' + $have + ' has less than ' + $NeedGpuGB + ' GB: FlowHMR needs a larger NVIDIA GPU') $have $need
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
    if ($gb -ge ($NeedRamGB - 1)) { return New-Check 'memory' $true ('memory ' + $have + ' (' + $NeedRamGB + ' GB needed)') $have $need }
    return New-Check 'memory' $false ('memory ' + $have + ' is under ' + $NeedRamGB + ' GB: use a machine with more memory') $have $need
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
    $result = [ordered]@{ setup = 'flowhmr'; check = 1; ok = $allOk; folder = $full; checks = $checks; machine = $machine;
                          your_steps = $YourSteps }
    [Console]::Out.WriteLine((ConvertTo-AsciiJson $result))
    if ($allOk) { exit 0 } else { exit 2 }
}

Write-Host ('FlowHMR (motion from a video) setup for GraphCode Move, folder ' + $full)
foreach ($c in $checks) { Write-Host $c.line }
if (-not $allOk) {
    Write-Host 'STOP: fix the lines marked STOP above, then run this again. Nothing was installed or downloaded.'
    exit 2
}

Write-Host ''
Write-Host 'YOUR STEPS (only you can do these; this script does none of them):'
$n = 0
foreach ($s in $YourSteps) {
    $n += 1
    Write-Host ('  ' + $n + '. ' + $s.text)
    Write-Host ('     ' + $s.url)
}

Write-Host ''
Write-Host 'WHAT IS INSTALLED, WHERE FROM, AND ITS LICENCE (each is its publisher''s; read it on its page):'
foreach ($m in $Models) {
    Write-Host ('  ' + $m.what + ': ' + $m.from)
    Write-Host ('     ' + $m.licence)
}

Write-Host ''
Write-Host 'PREFLIGHT READY'
if ($PreflightOnly) { exit 0 }

# =====================================================================================================================
# The install half. Each step is timed; a step whose marker is in setup-state is skipped. Measured on this route:
# Docs/Research/flowhmr-installed-here.md (Windows 11, RTX 5070 Ti, 7-8 Dec 2026).
# =====================================================================================================================
$Sources = @(
    @{ name = 'flowhmr'; url = 'https://github.com/flowhmr/flowhmr'; commit = '269e76caad020bd0c02ac6f4eec82ea7a5f3f985';
       into = ''; check = 'run_v2m_demo_generation.py' },
    @{ name = 'sam-3d-body'; url = 'https://github.com/facebookresearch/sam-3d-body'; commit = 'b5c765a0d89d789985e186d396315e7590887b94';
       into = 'third_party\sam-3d-body'; check = 'sam_3d_body' },
    @{ name = 'YOLOX'; url = 'https://github.com/Megvii-BaseDetection/YOLOX'; commit = '6ddff4824372906469a7fae2dc3206c7aa4bbaee';
       into = 'third_party\YOLOX'; check = 'setup.py' }
)
$DinoCommit = '6876159a11b4df116f30f667f8c9888617df0751'   # facebookresearch/dinov3 main on 8 Dec 2026
$TorchIndex = 'https://download.pytorch.org/whl/cu128'
$TorchPins = @('torch==2.7.1+cu128', 'torchvision==0.22.1+cu128')
$FlowRevision = 'f5d1888cfd890f1facd0d9530ff9901e619af785'
$FlowHub = 'https://huggingface.co/fafsaf1/flowhmr-0.46B/resolve/' + $FlowRevision
$PublicFiles = @(
    @{ rel = 'checkpoints\flowhmr_latest\flowhmr_latest.ckpt'; size = [int64]1841702021;
       sha = 'b7eb06b119feaf5ad7287bafdb2fff38d42dfc22ea9d256f8cdd2ada26dfc53a'; url = ($FlowHub + '/flowhmr_latest/flowhmr_latest.ckpt') },
    @{ rel = 'checkpoints\flowhmr_latest\config.yml'; size = [int64]3067;
       sha = '5deae01800c031975558bf9675819e8d1e24803414f692b8b5c2196b266c64d7'; url = ($FlowHub + '/flowhmr_latest/config.yml') },
    @{ rel = 'checkpoints\config.json'; size = [int64]25;
       sha = 'dd387080edacff4092e6d663e3d7ff04b848700711b113ad3cec9681bf11b8c1'; url = ($FlowHub + '/config.json') },
    @{ rel = 'ckpts\yolox\yolox_l.pth'; size = [int64]434357141;
       sha = '1e6b7fa6240375370b2a8a8eab9066b3cdd43fd1d0bfa8d2027fd3a51def2917';
       url = 'https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_l.pth' },
    @{ rel = 'assets\body_models\smpl_neutral_J_regressor.pt'; size = [int64]662187;
       sha = '70e3213bd30fe8d8ce37b54675282745e406f915a51511a003aeff99b6da04cf';
       url = 'https://raw.githubusercontent.com/zju3dv/GVHMR/main/hmr4d/utils/body_model/smpl_neutral_J_regressor.pt' }
)
$SamResolve = 'https://huggingface.co/' + $SamRepo + '/resolve/' + $SamRevision + '/'
$SamFiles = @(
    @{ name = 'model.ckpt'; rel = 'ckpts\sam-3d-body-dinov3\model.ckpt'; size = [int64]2109129346;
       sha = 'b5a2f9d305dd02626b967aa2e86021fba07065df66ce7a7e00ffb9664f150abf'; url = ($SamResolve + 'model.ckpt?download=true') },
    @{ name = 'model_config.yaml'; rel = 'ckpts\sam-3d-body-dinov3\model_config.yaml'; size = [int64]1488;
       sha = '1012fc3f39cb5e90e3f8fbadf7bded31604bfafdce0321d17a7c1a2d3f08b88d'; url = ($SamResolve + 'model_config.yaml?download=true') },
    @{ name = 'mhr_model.pt'; rel = 'ckpts\sam-3d-body-dinov3\assets\mhr_model.pt'; size = [int64]696110248;
       sha = '352e271a6c42729c68554ceaea0c955e866970160c31e35506d782dc0f7377bc'; url = ($SamResolve + 'assets/mhr_model.pt?download=true') }
)
$BodyRel = 'assets\body_models\smplh\neutral\model.npz'
$SmokeFrames = 30

$flowDir = Join-Path $full 'flowhmr'
$venv = Join-Path $full 'venv'
$VenvPython = Join-Path $venv 'Scripts\python.exe'
$Uv = Find-Uv
$state = Join-Path $full 'setup-state'
$takesDir = Join-Path $full 'takes'
$workDir = Join-Path $full 'work'
$logs = Join-Path $full 'logs'
$downloadDir = Join-Path $full 'downloads'
$torchHome = Join-Path $full 'torch'
$hfHome = Join-Path $full 'hf'
foreach ($d in @($full, $state, $logs, $downloadDir)) {
    if (-not (Test-Path -LiteralPath $d -PathType Container)) { New-Item -ItemType Directory -Path $d | Out-Null }
}

# An earlier install to take the public files from: its own folder names, or this script's.
$cache = $null
if ($CacheFrom) {
    $cache = [System.IO.Path]::GetFullPath($CacheFrom)
    if (-not (Test-Path -LiteralPath $cache -PathType Container)) { Write-Host ('STOP: -CacheFrom ' + $cache + ' is not a folder'); exit 2 }
}
function Find-InCache([string[]]$rels) {
    if (-not $cache) { return $null }
    foreach ($r in $rels) {
        $p = Join-Path $cache $r
        if (Test-Path -LiteralPath $p) { return $p }
    }
    return $null
}
$uvCache = Join-Path $full 'uvcache'
$UvOffline = @()
if ($cache) {
    $cachedUv = Find-InCache @('uvcache', 'cache\uv')
    if ($cachedUv) { $uvCache = $cachedUv; $UvOffline = @('--offline') }
}
# Every cache inside the folder (or the earlier install's uv cache with -CacheFrom), so nothing large lands elsewhere.
$CacheEnv = @{ UV_CACHE_DIR = $uvCache; UV_PYTHON_INSTALL_DIR = (Join-Path $full 'python');
               PIP_CACHE_DIR = (Join-Path $full 'pipcache'); TORCH_HOME = $torchHome; HF_HOME = $hfHome;
               YOLO_CONFIG_DIR = (Join-Path $full 'ultralytics'); PYTHONUTF8 = '1' }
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

# Runs a program with the cache variables (restored after); its output goes to this window. Returns the exit code.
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

# Invoke-Tool, returning what the program printed (to read it): @{ code; text }.
function Invoke-ToolRead([string]$exe, [string[]]$argv, [hashtable]$extraEnv) {
    $saved = Set-ToolEnv $extraEnv
    $oldPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $lines = @(& $exe @argv 2>&1 | ForEach-Object { [string]$_ })
        return @{ code = $LASTEXITCODE; text = ($lines -join "`n") }
    } finally {
        $ErrorActionPreference = $oldPreference
        Restore-ToolEnv $saved
    }
}

function Start-Step([int]$num, [string]$name) {
    Write-Host ''
    Write-Host ('STEP {0}/8 {1}' -f $num, $name)
    return [Diagnostics.Stopwatch]::StartNew()
}

function Complete-Step([int]$num, [string]$name, $watch, [string]$how) {
    $seconds = [Math]::Round($watch.Elapsed.TotalSeconds, 1)
    [void]$timings.Add(('{0} {1}: {2} ({3} s)' -f $num, $name, $how, $seconds))
    Write-Host ('  {0} in {1} s' -f $how, $seconds)
}

function Get-Sha256([string]$path) {
    $stream = [System.IO.File]::OpenRead($path)
    try {
        $hasher = [System.Security.Cryptography.SHA256]::Create()
        $bytes = $hasher.ComputeHash([System.IO.Stream]$stream)
    } finally { $stream.Dispose() }
    return (-join ($bytes | ForEach-Object { $_.ToString('x2') }))
}

function Test-FileIs([string]$path, [int64]$size, [string]$sha) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { return $false }
    if ((Get-Item -LiteralPath $path).Length -ne $size) { return $false }
    return ((Get-Sha256 $path) -eq $sha)
}

function Test-SameVolume([string]$a, [string]$b) {
    return [string]::Equals([System.IO.Path]::GetPathRoot($a), [System.IO.Path]::GetPathRoot($b), [StringComparison]::OrdinalIgnoreCase)
}

# Puts a checked file at its place: a hard link on the same drive (no second copy), else a copy. Returns 'linked' or 'copied'.
function Set-FileAt([string]$src, [string]$dst) {
    $dir = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    if (Test-Path -LiteralPath $dst) { Remove-Item -LiteralPath $dst -Force }
    if (Test-SameVolume $src $dst) {
        try {
            New-Item -ItemType HardLink -Path $dst -Target $src | Out-Null
            return 'linked'
        } catch { }
    }
    Copy-Item -LiteralPath $src -Destination $dst -Force
    return 'copied'
}

# One public file to its place, checked by size and SHA-256: from -CacheFrom when it has it, else downloaded with curl
# (resumes a partial download). Returns how.
function Get-PublicFile($item) {
    $dst = Join-Path $flowDir $item.rel
    if (Test-FileIs $dst $item.size $item.sha) { return 'already there' }
    $cached = Find-InCache @(('flowhmr\' + $item.rel), $item.rel)
    if ($cached) {
        if ((Get-Item -LiteralPath $cached).Length -ne $item.size) { Stop-Setup ('the cached ' + $cached + ' is not the expected size, ' + $item.size + ' bytes') }
        $how = Set-FileAt $cached $dst
        if (-not (Test-FileIs $dst $item.size $item.sha)) { Stop-Setup ('the cached ' + $cached + ' is not the expected file (SHA-256)') }
        return ($how + ' from the cache')
    }
    $curl = Join-Path $env:SystemRoot 'System32\curl.exe'
    if (-not (Test-Path -LiteralPath $curl -PathType Leaf)) { $curl = Find-Tool 'curl.exe' }
    if (-not $curl) { Stop-Setup 'curl.exe (part of Windows 10 and 11) is missing, so nothing can be downloaded' }
    $part = $dst + '.part'
    $dir = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    Write-Host ('  downloading ' + $item.url + ' (' + (Get-Gb ([double]$item.size)) + ' GB)')
    $code = Invoke-Tool $curl @('-L', '--fail', '--retry', '5', '--retry-delay', '5', '-C', '-', '-#', '-o', $part, $item.url) $null
    if ($code -ne 0) { Stop-Setup ('the download of ' + $item.url + ' stopped (curl exit ' + $code + '): check the network and run this again; it resumes') }
    if (-not (Test-FileIs $part $item.size $item.sha)) {
        Remove-Item -LiteralPath $part -Force
        Stop-Setup ('the download of ' + $item.url + ' is not the expected file (size or SHA-256); run this again to download it again')
    }
    Move-Item -LiteralPath $part -Destination $dst -Force
    return 'downloaded'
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

# Unpacks a zip entry by entry into a new folder. Not ExtractToDirectory: YOLOX holds two files whose names differ only
# in case, which one Windows folder cannot hold, so the later one overwrites the earlier, as git does on Windows. Not
# Expand-Archive: run from PowerShell 7, Windows PowerShell loads 7's archive module, which fails on .NET Framework.
function Expand-ZipTo([string]$zip, [string]$dest) {
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $root = [System.IO.Path]::GetFullPath($dest).TrimEnd('\') + '\'
    New-Item -ItemType Directory -Force -Path $root | Out-Null
    $archive = [System.IO.Compression.ZipFile]::OpenRead($zip)
    try {
        foreach ($e in $archive.Entries) {
            $target = [System.IO.Path]::GetFullPath((Join-Path $root ($e.FullName -replace '/', '\')))
            if (-not $target.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) { Stop-Setup ('the zip ' + $zip + ' holds a path outside its folder: ' + $e.FullName) }
            if ($e.FullName.EndsWith('/')) {
                New-Item -ItemType Directory -Force -Path $target | Out-Null
                continue
            }
            $parent = Split-Path -Parent $target
            if (-not (Test-Path -LiteralPath $parent -PathType Container)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($e, $target, $true)
        }
    } finally { $archive.Dispose() }
}

# The Downloads folder as Windows knows it (it can be moved), else the usual place.
function Get-DownloadsFolder {
    try {
        $v = (Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders' -ErrorAction Stop).'{374DE290-123F-4565-9164-39C4925E467B}'
        if ($v -and (Test-Path -LiteralPath $v -PathType Container)) { return $v }
    } catch { }
    return (Join-Path $env:USERPROFILE 'Downloads')
}

# The files under the import places: each named file, and each folder's files to two levels down.
function Get-ImportCandidates([string[]]$places) {
    $found = @()
    foreach ($p in $places) {
        if (-not $p) { continue }
        if (Test-Path -LiteralPath $p -PathType Leaf) { $found += Get-Item -LiteralPath $p; continue }
        if (Test-Path -LiteralPath $p -PathType Container) {
            $found += @(Get-ChildItem -LiteralPath $p -File -Force -ErrorAction SilentlyContinue)
            foreach ($sub in @(Get-ChildItem -LiteralPath $p -Directory -Force -ErrorAction SilentlyContinue)) {
                $found += @(Get-ChildItem -LiteralPath $sub.FullName -File -Force -ErrorAction SilentlyContinue)
                foreach ($sub2 in @(Get-ChildItem -LiteralPath $sub.FullName -Directory -Force -ErrorAction SilentlyContinue)) {
                    $found += @(Get-ChildItem -LiteralPath $sub2.FullName -File -Force -ErrorAction SilentlyContinue)
                }
            }
        }
    }
    return $found
}

# Reads an SMPL+H model.npz without running anything stored in it (allow_pickle=False): 'ok', or why not. The check is
# a file, not "python -c": Windows PowerShell 5.1 drops the double quotes inside a native command's arguments.
function Test-BodyModel([string]$path) {
    $check = Join-Path $state 'check_body_model.py'
    $code = 'import sys, numpy as np' + "`n" +
            'd = np.load(sys.argv[1], allow_pickle=False)' + "`n" +
            'need = ["shapedirs", "v_template", "J_regressor", "weights", "posedirs", "f", "kintree_table"]' + "`n" +
            'miss = [k for k in need if k not in d.files]' + "`n" +
            'if miss: print("it has no " + ", ".join(miss)); sys.exit(0)' + "`n" +
            's = d["shapedirs"].shape' + "`n" +
            'if s[-1] == 300: print("it is the 300-component SMPL+H (smplh_300); FlowHMR needs the 16-component Extended SMPL+H model, smplh.tar.xz"); sys.exit(0)' + "`n" +
            'if s != (6890, 3, 16) or d["v_template"].shape != (6890, 3) or d["J_regressor"].shape[0] != 52: print("it is not the Extended SMPL+H neutral model (shape components %s, joints %d)" % (s[-1], d["J_regressor"].shape[0])); sys.exit(0)' + "`n" +
            'print("ok")' + "`n"
    [System.IO.File]::WriteAllText($check, $code, (New-Object System.Text.UTF8Encoding($false)))
    $r = Invoke-ToolRead $VenvPython @('-I', $check, $path) $null
    if ($r.code -ne 0) { return ('it could not be read as a .npz') }
    $last = @($r.text.Trim() -split "`n")
    return $last[$last.Count - 1].Trim()
}

# Lists an SMPL+H archive and takes only neutral/model.npz out, into a fresh folder: @{ npz; why }.
function Expand-BodyModel([string]$archive) {
    $tar = Join-Path $env:SystemRoot 'System32\tar.exe'
    if (-not (Test-Path -LiteralPath $tar -PathType Leaf)) { return @{ npz = $null; why = 'tar.exe (part of Windows 10 and 11) is missing' } }
    $list = Invoke-ToolRead $tar @('-tvf', $archive) $null
    if ($list.code -ne 0) { return @{ npz = $null; why = 'it cannot be listed as an archive' } }
    $entry = $null
    foreach ($line in ($list.text -split "`n")) {
        $t = $line.Trim()
        if (-not $t) { continue }
        if ($t[0] -eq 'l' -or $t[0] -eq 'h') { return @{ npz = $null; why = 'it holds a link, so it is not opened' } }
        $m = [regex]::Match($t, '(\S+)$')
        $name = $m.Groups[1].Value
        if ($name.StartsWith('/') -or $name.Contains('..') -or $name.Contains(':')) { return @{ npz = $null; why = ('it holds a path outside its folder (' + $name + '), so it is not opened') } }
        if ($name -match '(^|/)neutral/model\.npz$') { $entry = $name }
    }
    if (-not $entry) { return @{ npz = $null; why = 'it has no neutral/model.npz' } }
    $tmp = Join-Path $full ('tmp\smplh-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $x = Invoke-ToolRead $tar @('-xf', $archive, '-C', $tmp, $entry) $null
    $npz = Join-Path $tmp ($entry -replace '/', '\')
    if ($x.code -ne 0 -or -not (Test-Path -LiteralPath $npz -PathType Leaf)) { return @{ npz = $null; why = 'its neutral/model.npz could not be taken out' } }
    return @{ npz = $npz; why = ''; tmp = $tmp }
}

if (-not $Uv) { Stop-Setup 'uv is not installed: run this script again and type yes to install it' }

# ---- 1 source ------------------------------------------------------------------------------------------------------
$w = Start-Step 1 'source: FlowHMR, SAM 3D Body and YOLOX at their pinned commits'
if ((Test-Done 'source') -and (Test-Path -LiteralPath (Join-Path $flowDir 'run_v2m_demo_generation.py') -PathType Leaf)) {
    Complete-Step 1 'source' $w 'skipped (done before)'
} else {
    # A run stopped part-way leaves its unpacked folders here: they are this script's own and go first.
    foreach ($old in @(Get-ChildItem -LiteralPath $downloadDir -Directory -Filter 'unpack-*' -ErrorAction SilentlyContinue)) {
        Remove-Item -LiteralPath $old.FullName -Recurse -Force
    }
    $how = @()
    foreach ($src in $Sources) {
        $zipName = $src.name + '-' + $src.commit + '.zip'
        $zip = Join-Path $downloadDir $zipName
        $cachedZip = Find-InCache @(('downloads\' + $zipName))
        if ($cachedZip) {
            Copy-Item -LiteralPath $cachedZip -Destination $zip -Force
            $how += ($src.name + ' from the cache')
        } elseif ($cache -and (Find-Tool 'git')) {
            # An earlier install's git checkout: its pinned commit archived exactly as GitHub's zip lays it out.
            $repoRel = 'flowhmr'
            if ($src.into) { $repoRel = 'flowhmr\' + $src.into }
            $repo = Find-InCache @($repoRel)
            if (-not $repo) { Stop-Setup ('-CacheFrom has neither ' + $zipName + ' nor a checkout of ' + $src.name) }
            $r = Invoke-ToolRead (Find-Tool 'git') @('-C', $repo, 'archive', '--format=zip', ('--prefix=' + $src.name + '-' + $src.commit + '/'), '-o', $zip, $src.commit) $null
            if ($r.code -ne 0) { Stop-Setup ('the checkout ' + $repo + ' has no commit ' + $src.commit + ': ' + $r.text) }
            $how += ($src.name + ' archived from the cache')
        } else {
            $url = $src.url + '/archive/' + $src.commit + '.zip'
            Write-Host ('  downloading ' + $url)
            [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
            $oldProgress = $ProgressPreference
            $ProgressPreference = 'SilentlyContinue'
            try { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip } catch {
                Stop-Setup ('the download of ' + $src.name + ' from GitHub failed (' + $_.Exception.Message + '): check the network and run this again')
            } finally { $ProgressPreference = $oldProgress }
            $how += ($src.name + ' downloaded')
        }
        $unpack = Join-Path $downloadDir ('unpack-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
        Expand-ZipTo $zip $unpack
        $top = @(Get-ChildItem -LiteralPath $unpack -Directory)
        if ($top.Count -ne 1 -or -not (Test-Path -LiteralPath (Join-Path $top[0].FullName $src.check))) {
            Stop-Setup ('the zip ' + $zip + ' does not hold one ' + $src.name + ' folder with ' + $src.check)
        }
        $dest = $flowDir
        if ($src.into) { $dest = Join-Path $flowDir $src.into }
        if (Test-Path -LiteralPath $dest) {
            if ($src.into -and @(Get-ChildItem -LiteralPath $dest -Force).Count -eq 0) {
                Remove-Item -LiteralPath $dest -Force                          # the empty submodule folder of the zip
            } elseif (-not $src.into) {
                Write-Host ('  removing an unfinished earlier copy at ' + $dest)
                Remove-Item -LiteralPath $dest -Recurse -Force
            } else {
                Remove-Item -LiteralPath $dest -Recurse -Force
            }
        }
        $destParent = Split-Path -Parent $dest
        if (-not (Test-Path -LiteralPath $destParent -PathType Container)) { New-Item -ItemType Directory -Force -Path $destParent | Out-Null }
        Move-Item -LiteralPath $top[0].FullName -Destination $dest
        Remove-Item -LiteralPath $unpack -Recurse -Force
        Remove-Item -LiteralPath $zip -Force
    }
    Set-Done 'source' (($Sources | ForEach-Object { $_.name + ' ' + $_.commit }) -join '; ')
    Complete-Step 1 'source' $w ($how -join '; ')
}

# ---- 2 python ------------------------------------------------------------------------------------------------------
$w = Start-Step 2 'python: the environment, PyTorch and FlowHMR''s requirements'
$did = @()
if ((Test-Done 'venv') -and (Test-Path -LiteralPath $VenvPython -PathType Leaf)) { $did += 'venv skipped' } else {
    if ($cache) {
        # The earlier install's Python 3.10, copied (about 60 MB), so uv makes the environment offline.
        $pyDir = Join-Path $full 'python'
        $cachedPy = Find-InCache @('python')
        if ($cachedPy) {
            foreach ($d in @(Get-ChildItem -LiteralPath $cachedPy -Directory | Where-Object { $_.Name -match '^cpython-3\.10\.\d+-windows-x86_64-none$' })) {
                $there = Join-Path $pyDir $d.Name
                if (-not (Test-Path -LiteralPath $there)) {
                    New-Item -ItemType Directory -Force -Path $pyDir | Out-Null
                    Copy-Item -LiteralPath $d.FullName -Destination $there -Recurse
                }
            }
        }
    }
    $code = Invoke-Tool $Uv (@('venv') + $UvOffline + @('--python', '3.10', $venv)) $null
    if ($code -ne 0 -or -not (Test-Path -LiteralPath $VenvPython -PathType Leaf)) { Stop-Setup 'uv could not make the Python 3.10 environment; run this again, and if it fails again check the network' }
    Set-Done 'venv' 'python 3.10'
    $did += 'venv made'
}
$pins = Join-Path $state 'constraints.txt'
[System.IO.File]::WriteAllText($pins, (($TorchPins -join "`r`n") + "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
if (Test-Done 'torch') { $did += 'PyTorch skipped' } else {
    Write-Host ('  PyTorch 2.7.1 for CUDA 12.8 (about 3.3 GB) from ' + $TorchIndex)
    $code = Invoke-Tool $Uv (@('pip', 'install') + $UvOffline + @('--python', $VenvPython) + $TorchPins + @('--index-url', $TorchIndex)) $null
    if ($code -ne 0) { Stop-Setup 'PyTorch did not install; run this again (the download resumes from the cache)' }
    Set-Done 'torch' ($TorchPins -join ' ')
    $did += 'PyTorch installed'
}
if (Test-Done 'requirements') { $did += 'requirements skipped' } else {
    # FlowHMR's two requirement files, without their CUDA 11.8 PyTorch pin and its index (this card needs CUDA 12.8).
    $lines = @()
    foreach ($rel in @('requirements.txt', 'tools\web\requirements.txt')) {
        $file = Join-Path $flowDir $rel
        if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { Stop-Setup ('FlowHMR''s ' + $rel + ' is missing: run this again') }
        foreach ($line in [System.IO.File]::ReadAllLines($file)) {
            $t = $line.Trim()
            if ($t.StartsWith('--') -or $t -match '^(torch|torchvision)\s*(==|>=|<=|~=|$)') { continue }
            $lines += $line
        }
    }
    $req = Join-Path $state 'requirements.txt'
    [System.IO.File]::WriteAllText($req, (($lines -join "`r`n") + "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
    $code = Invoke-Tool $Uv (@('pip', 'install') + $UvOffline + @('--python', $VenvPython, '-r', $req, '-c', $pins)) $null
    if ($code -ne 0) { Stop-Setup 'FlowHMR''s requirements did not install; run this again' }
    # YOLOX installs without its own requirements and without a build step; a uv environment has no setuptools of its own.
    $code = Invoke-Tool $Uv (@('pip', 'install') + $UvOffline + @('--python', $VenvPython, 'setuptools', 'wheel', '-c', $pins)) $null
    if ($code -ne 0) { Stop-Setup 'setuptools did not install; run this again' }
    $code = Invoke-Tool $Uv (@('pip', 'install') + $UvOffline + @('--python', $VenvPython, '--no-deps', '--no-build-isolation', '-e', (Join-Path $flowDir 'third_party\YOLOX'))) $null
    if ($code -ne 0) { Stop-Setup 'YOLOX did not install; run this again' }
    $code = Invoke-Tool $Uv (@('pip', 'install') + $UvOffline + @('--python', $VenvPython, 'pycolmap==3.12.6', '-c', $pins)) $null
    if ($code -ne 0) { Stop-Setup 'pycolmap (the moving camera) did not install; run this again' }
    Set-Done 'requirements' 'requirements, YOLOX, pycolmap'
    $did += 'requirements, YOLOX and pycolmap installed'
}
$probe = Invoke-ToolRead $VenvPython @('-I', '-c', "import torch, yolox, pycolmap; print('gpu' if torch.cuda.is_available() else 'nogpu', torch.__version__)") $null
if ($probe.code -ne 0) { Write-Host $probe.text; Stop-Setup 'the environment cannot import PyTorch, YOLOX or pycolmap (the lines above say why); run this again' }
$gpuSeen = [regex]::Match($probe.text, '(?m)^(gpu|nogpu) (\S+)')
if (-not $gpuSeen.Success -or $gpuSeen.Groups[1].Value -ne 'gpu') { Stop-Setup ('PyTorch cannot see the NVIDIA GPU (' + $probe.text.Trim() + '): update the NVIDIA driver to 570.65 or newer and run this again') }
$did += ('PyTorch ' + $gpuSeen.Groups[2].Value + ' sees the GPU')
Complete-Step 2 'python' $w ($did -join '; ')

# ---- 3 weights -----------------------------------------------------------------------------------------------------
$w = Start-Step 3 'weights: the FlowHMR checkpoint, the YOLOX-L detector, the joint regressor'
$total = [int64]0
foreach ($item in $PublicFiles) { $total += $item.size }
Write-Host ('  ' + $PublicFiles.Count + ' files, ' + (Get-Gb ([double]$total)) + ' GB in all, each checked by size and SHA-256')
$how = @()
foreach ($item in $PublicFiles) {
    $marker = 'file-' + ($item.rel -replace '[\\/.]', '-')
    if ((Test-Done $marker) -and (Test-Path -LiteralPath (Join-Path $flowDir $item.rel) -PathType Leaf)) { continue }
    $got = Get-PublicFile $item
    Set-Done $marker $item.sha
    $how += ((Split-Path -Leaf $item.rel) + ' ' + $got)
}
if ($how.Count -eq 0) { $how = @('skipped (done before)') }
Complete-Step 3 'weights' $w ($how -join '; ')

# ---- 4 dinov3 ------------------------------------------------------------------------------------------------------
$w = Start-Step 4 'dinov3: the backbone''s code, fetched once'
$hubDir = Join-Path $torchHome 'hub'
$dino = Join-Path $hubDir 'facebookresearch_dinov3_main'
if ((Test-Done 'dinov3') -and (Test-Path -LiteralPath (Join-Path $dino 'hubconf.py') -PathType Leaf)) {
    Complete-Step 4 'dinov3' $w 'skipped (done before)'
} else {
    # SAM 3D Body asks torch.hub for "facebookresearch/dinov3" at main, which torch.hub keeps in
    # hub\facebookresearch_dinov3_main and never fetches again once that folder is there. Setup puts the pinned commit
    # there, so every install runs the same code (the one measured: identical to the copy the model first ran with).
    New-Item -ItemType Directory -Force -Path $hubDir | Out-Null
    if (Test-Path -LiteralPath $dino) { Remove-Item -LiteralPath $dino -Recurse -Force }
    $cachedHub = Find-InCache @('torch\hub', 'cache\torch\hub')
    if ($cachedHub -and (Test-Path -LiteralPath (Join-Path $cachedHub 'facebookresearch_dinov3_main\hubconf.py') -PathType Leaf)) {
        Copy-Item -LiteralPath (Join-Path $cachedHub 'facebookresearch_dinov3_main') -Destination $dino -Recurse
        $dinoHow = 'copied from the cache'
    } else {
        $zip = Join-Path $downloadDir ('dinov3-' + $DinoCommit + '.zip')
        $url = 'https://github.com/facebookresearch/dinov3/archive/' + $DinoCommit + '.zip'
        Write-Host ('  downloading ' + $url)
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        $oldProgress = $ProgressPreference
        $ProgressPreference = 'SilentlyContinue'
        try { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $zip } catch {
            Stop-Setup ('the download of DINOv3''s code from GitHub failed (' + $_.Exception.Message + '): check the network and run this again')
        } finally { $ProgressPreference = $oldProgress }
        $unpack = Join-Path $downloadDir ('unpack-' + [Guid]::NewGuid().ToString('N').Substring(0, 8))
        Expand-ZipTo $zip $unpack
        $top = @(Get-ChildItem -LiteralPath $unpack -Directory)
        if ($top.Count -ne 1 -or -not (Test-Path -LiteralPath (Join-Path $top[0].FullName 'hubconf.py') -PathType Leaf)) {
            Stop-Setup ('the zip ' + $zip + ' does not hold DINOv3''s code')
        }
        Move-Item -LiteralPath $top[0].FullName -Destination $dino
        Remove-Item -LiteralPath $unpack -Recurse -Force
        Remove-Item -LiteralPath $zip -Force
        $dinoHow = 'downloaded at ' + $DinoCommit.Substring(0, 8)
    }
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText((Join-Path $hubDir 'trusted_list'), "facebookresearch_dinov3`n", $utf8)
    if (-not (Test-Path -LiteralPath (Join-Path $dino 'hubconf.py') -PathType Leaf)) { Stop-Setup ('DINOv3''s code is not at ' + $dino) }
    Set-Done 'dinov3' ($DinoCommit + ' ' + $dinoHow)
    Complete-Step 4 'dinov3' $w $dinoHow
}

# ---- 5 your files --------------------------------------------------------------------------------------------------
$w = Start-Step 5 'your files: SAM 3D Body and your SMPL+H model'
$places = @($ImportFrom | ForEach-Object { $_ -split ';' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })
if ($places.Count -eq 0) { $places = @(Get-DownloadsFolder) }
Write-Host ('  looking in ' + ($places -join '; '))
$candidates = @(Get-ImportCandidates $places)
$missing = @()
$how = @()
foreach ($f in $SamFiles) {
    $dst = Join-Path $flowDir $f.rel
    $marker = 'yours-' + ($f.name -replace '[.]', '-')
    if ((Test-Done $marker) -and (Test-Path -LiteralPath $dst -PathType Leaf)) { continue }
    $hit = $null
    foreach ($c in $candidates) {
        if ($c.Length -eq $f.size -and (Get-Sha256 $c.FullName) -eq $f.sha) { $hit = $c; break }
    }
    if (-not $hit) { $missing += $f; continue }
    $placed = Set-FileAt $hit.FullName $dst
    if (-not (Test-FileIs $dst $f.size $f.sha)) { Stop-Setup ('SAM 3D Body''s ' + $f.name + ' did not reach ' + $dst + ' whole; run this again') }
    Set-Done $marker $hit.FullName
    $how += ($f.name + ' ' + $placed + ' from ' + $hit.FullName)
}
$bodyDst = Join-Path $flowDir $BodyRel
$bodyMissing = $true
$bodyWhy = @()
if ((Test-Done 'yours-smplh') -and (Test-Path -LiteralPath $bodyDst -PathType Leaf)) { $bodyMissing = $false } else {
    $archives = @($candidates | Where-Object { $_.Name -match '(?i)^smpl.*h.*\.tar\.xz$' })
    $plain = @($candidates | Where-Object { $_.Name -ieq 'model.npz' })
    foreach ($c in @($candidates | Where-Object { $_.Name -match '(?i)^smplh_300\.zip$|^SMPLH_NEUTRAL\.npz$' })) {
        $bodyWhy += ($c.FullName + ': the 300-component SMPL+H, which FlowHMR cannot use')
    }
    foreach ($a in $archives) {
        $x = Expand-BodyModel $a.FullName
        if (-not $x.npz) { $bodyWhy += ($a.FullName + ': ' + $x.why); continue }
        $verdict = Test-BodyModel $x.npz
        if ($verdict -ne 'ok') { $bodyWhy += ($a.FullName + ': ' + $verdict); Remove-Item -LiteralPath $x.tmp -Recurse -Force; continue }
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $bodyDst) | Out-Null
        Move-Item -LiteralPath $x.npz -Destination $bodyDst -Force
        Remove-Item -LiteralPath $x.tmp -Recurse -Force
        Set-Done 'yours-smplh' $a.FullName
        $how += ('SMPL+H neutral model.npz taken out of ' + $a.FullName)
        $bodyMissing = $false
        break
    }
    if ($bodyMissing) {
        foreach ($p in $plain) {
            $verdict = Test-BodyModel $p.FullName
            if ($verdict -ne 'ok') { $bodyWhy += ($p.FullName + ': ' + $verdict); continue }
            $placed = Set-FileAt $p.FullName $bodyDst
            Set-Done 'yours-smplh' $p.FullName
            $how += ('SMPL+H neutral model.npz ' + $placed + ' from ' + $p.FullName)
            $bodyMissing = $false
            break
        }
    }
}
if ($missing.Count -gt 0 -or $bodyMissing) {
    Write-Host ''
    Write-Host ('WAITING FOR YOUR FILES: these are not in ' + ($places -join '; ') + ' yet.')
    foreach ($f in $missing) {
        Write-Host ('  SAM 3D Body ' + $f.name + ' (' + $f.size + ' bytes): ' + $f.url)
    }
    if ($missing.Count -gt 0) {
        Write-Host ('  Download each in your browser while signed in to the Hugging Face account that has access (' + $SamPage + ').')
    }
    if ($bodyMissing) {
        Write-Host ('  SMPL+H: on ' + $ManoPage + ' (signed in), the "Extended SMPL+H model", smplh.tar.xz.')
        foreach ($why in $bodyWhy) { Write-Host ('    not used: ' + $why) }
    }
    Write-Host '  Leave them in your Downloads folder (or name their folder with -ImportFrom), then run this script again;'
    Write-Host '  everything finished so far is kept and skipped.'
    if (-not $NoBrowser) {
        if ($missing.Count -gt 0) { Start-Process ($SamPage + '/tree/' + $SamRevision) }
        if ($bodyMissing) { Start-Process $ManoPage }
    }
    exit 3
}
if ($how.Count -eq 0) { $how = @('skipped (done before)') }
Complete-Step 5 'your files' $w ($how -join '; ')

# ---- 6 adapter -----------------------------------------------------------------------------------------------------
$w = Start-Step 6 'adapter: GraphCode''s files'
$adapterFiles = @((Join-Path $PSScriptRoot 'gc_generator_flowhmr.py'),
                  (Join-Path $PSScriptRoot 'gc_smplh_take.py'),
                  (Join-Path $PSScriptRoot '..\Common\gc_generator_server.py'),
                  (Join-Path $PSScriptRoot '..\Common\gc_take_writer.py'),
                  (Join-Path $PSScriptRoot '..\Common\gc_keys.py'))
$copied = 0
foreach ($src in $adapterFiles) {
    if (-not (Test-Path -LiteralPath $src -PathType Leaf)) { Stop-Setup ('GraphCode''s adapter file ' + $src + ' is missing: reinstall GraphCode Move') }
    $dst = Join-Path $full (Split-Path -Leaf $src)
    $same = (Test-Path -LiteralPath $dst -PathType Leaf) -and ((Get-Sha256 $src) -eq (Get-Sha256 $dst))
    if (-not $same) { Copy-Item -LiteralPath $src -Destination $dst -Force; $copied += 1 }
}
if ($copied -eq 0) { Complete-Step 6 'adapter' $w 'skipped (up to date)' } else { Complete-Step 6 'adapter' $w ('copied ' + $copied + ' file(s)') }

# ---- 7 smoke -------------------------------------------------------------------------------------------------------
$w = Start-Step 7 ('smoke: one take of ' + $SmokeFrames + ' frames from the model''s example video')
$runEnv = [ordered]@{ PYTHONUTF8 = '1'; FLOWHMR_ATTENTION_BACKEND = 'query_batched'; HF_HOME = $hfHome; HF_HUB_OFFLINE = '1';
                      TORCH_HOME = $torchHome; YOLO_CONFIG_DIR = (Join-Path $full 'ultralytics') }
$adapter = Join-Path $full 'gc_generator_flowhmr.py'
$runArgs = @($adapter, '--port', '<port>', '--takes-dir', $takesDir, '--flowhmr-dir', $flowDir, '--work-dir', $workDir)
$listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Loopback, 0)
$listener.Start()
$smokePort = $listener.LocalEndpoint.Port
$listener.Stop()
$argList = @($runArgs | ForEach-Object { if ($_ -eq '<port>') { [string]$smokePort } else { $_ } }) + @('--parent-pid', [string]$PID, '--idle-minutes', '10')
$quoted = ($argList | ForEach-Object { '"' + $_ + '"' }) -join ' '
$saved = @{}
foreach ($k in $runEnv.Keys) {
    $saved[$k] = [Environment]::GetEnvironmentVariable($k, 'Process')
    [Environment]::SetEnvironmentVariable($k, [string]$runEnv[$k], 'Process')
}
$errLog = Join-Path $logs 'smoke.err.txt'
try {
    $proc = Start-Process -FilePath $VenvPython -ArgumentList $quoted -WorkingDirectory $flowDir -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $logs 'smoke.out.txt') -RedirectStandardError $errLog
} finally {
    foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k], 'Process') }
}
$base = 'http://127.0.0.1:' + $smokePort
$deadline = (Get-Date).AddSeconds($SmokeTimeoutSec)
$status = $null
try {
    while ($true) {
        if ($proc.HasExited) { Stop-Setup ('the FlowHMR adapter stopped while starting; its messages are in ' + $errLog) }
        if ((Get-Date) -gt $deadline) { Stop-Setup ('the FlowHMR adapter was not ready within ' + $SmokeTimeoutSec + ' s; its messages are in ' + $errLog) }
        try { $status = (Invoke-Local 'GET' ($base + '/v1/status') '' 2000).body } catch { $status = $null }
        if ($status -and $status.state -eq 'ready') { break }
        if ($status -and $status.state -eq 'failed') { Stop-Setup ([string]$status.error + ' (its messages are in ' + $errLog + ')') }
        Start-Sleep -Milliseconds 1000
    }
    $video = Join-Path $flowDir 'assets\example\example.mp4'
    if (-not (Test-Path -LiteralPath $video -PathType Leaf)) { Stop-Setup ('the example video is missing at ' + $video + ': run this again') }
    $videoSha = Get-Sha256 $video
    $fps = [int]$status.fps
    # The request's id (the video request's identity: canonical JSON of these keys, sorted, no spaces; first 16 hex).
    $canonical = '{"camera":"fixed","fps":' + $fps + ',"frames":' + $SmokeFrames + ',"generator":' + (ConvertTo-JsonString ([string]$status.generator)) +
                 ',"model":' + (ConvertTo-JsonString ([string]$status.model)) + ',"person":null,"samples":1,"seed":1,"start":0,"video_sha256":"' + $videoSha + '"}'
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    $id = (-join ($hasher.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($canonical)) | ForEach-Object { $_.ToString('x2') })).Substring(0, 16)
    $body = '{"id":"' + $id + '","video":' + (ConvertTo-JsonString $video) + ',"video_sha256":"' + $videoSha + '","frames":' + $SmokeFrames +
            ',"camera":"fixed","seed":1,"samples":1}'
    $answer = Invoke-Local 'POST' ($base + '/v1/generate') $body ($SmokeTimeoutSec * 1000)
    if ($answer.code -ne 200) { Stop-Setup ('the smoke take failed: ' + $answer.body.error + ' (the adapter''s messages are in ' + $errLog + ')') }
    foreach ($t in $answer.body.takes) {
        if (-not (Test-Path -LiteralPath $t.glb -PathType Leaf) -or -not (Test-Path -LiteralPath $t.json -PathType Leaf)) {
            Stop-Setup ('the smoke test did not write its take files under ' + $takesDir)
        }
    }
    $smokeNote = ([string]$SmokeFrames + ' frames made in ' + $answer.body.seconds_taken + ' s after a ' + $status.load_seconds + ' s load, cameras ' +
                  (@($status.cameras) -join ' and ') + ', id ' + $id)
} finally {
    if (-not $proc.HasExited) { $proc.Kill(); $proc.WaitForExit(10000) | Out-Null }
}
Complete-Step 7 'smoke' $w $smokeNote

# ---- 8 register ----------------------------------------------------------------------------------------------------
$w = Start-Step 8 'register: generator.json'
$startArgs = @($runArgs | ForEach-Object { if ($_ -eq '<port>') { [string]$Port } else { $_ } })
$generator = [ordered]@{
    contract = 1
    name = 'flowhmr'
    title = 'FlowHMR (video)'
    input = 'video'
    video_types = @('.mp4', '.mov', '.m4v', '.avi', '.mkv', '.webm')
    port = $Port
    # COMBAT1 G13: its first load can outlast the editor's 180 s (38.8 s warm by hand, still loading at 180 s from the editor on 8 Dec).
    start_timeout = 600
    start = [ordered]@{
        exe = $VenvPython
        args = $startArgs
        cwd = $flowDir
        env = $runEnv
    }
    takes_dir = $takesDir
    installed = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ', [Globalization.CultureInfo]::InvariantCulture)
    source = [ordered]@{ repo = $Sources[0].url; commit = $Sources[0].commit }
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $full 'generator.json'), (ConvertTo-AsciiJson $generator), $utf8)
$registerNote = 'wrote ' + (Join-Path $full 'generator.json')
# The editor looks in -RegisterIn and in its folders one deep. An install anywhere else is written there as well, as
# FlowHMR, its paths all absolute, so it is found with no setting.
$removeToo = ''
if ($RegisterIn) {
    $registerRoot = [System.IO.Path]::GetFullPath($RegisterIn).TrimEnd('\')
    $installDir = $full.TrimEnd('\')
    $parent = [System.IO.Path]::GetDirectoryName($installDir)
    $inRoot = [string]::Equals($parent, $registerRoot, [StringComparison]::OrdinalIgnoreCase) -or
              [string]::Equals($installDir, $registerRoot, [StringComparison]::OrdinalIgnoreCase)
    if (-not $inRoot) {
        $there = Join-Path $registerRoot 'FlowHMR'
        if (Test-Path -LiteralPath (Join-Path $there 'setup-state') -PathType Container) {
            Write-Host ('  NOTE: ' + $there + ' holds another FlowHMR install, and the editor uses that one. To use this one,')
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
