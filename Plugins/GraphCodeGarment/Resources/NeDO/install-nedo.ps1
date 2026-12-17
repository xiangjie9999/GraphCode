<#
install-nedo.ps1 - the Python packages NeDO needs. NeDO itself (NVIDIA, Apache-2.0) ships beside this file in vendor\nedo.
Garment bakes cloth with NeDO when these are installed AND an NVIDIA GPU is present, else with Chaos. An author's AI runs
this once, on demand: about 5 GB (torch with CUDA 13.0, warp, triton-windows, numpy, scipy, PyYAML, trimesh).
Everything is pinned; nothing outside -Root is touched. Exit 0 = ready, 2 = no NVIDIA GPU (Chaos stays), 1 = failed.
  .\install-nedo.ps1 [-Root <dir>] [-Python <python.exe>]
#>
param(
    [string]$Root = (Join-Path $env:LOCALAPPDATA 'GraphCode\NeDO'),
    [string]$Python = ''
)
$ErrorActionPreference = 'Stop'
$Torch = 'torch==2.14.1'; $TorchIndex = 'https://download.pytorch.org/whl/cu130'
$Pins = @('warp-lang==1.18.0', 'numpy==2.5.3', 'scipy==1.18.1', 'PyYAML==6.0.3', 'trimesh==5.1.1',
          'triton-windows==3.8.0.post29')   # NeDO imports triton; torch's Windows build has none. 3.8.0 = what torch 2.14.1 uses on Linux
function Say($m) { Write-Host "[nedo] $m" }

# 0. NeDO shipped with the plugin
$src = Join-Path $PSScriptRoot 'vendor\nedo'
if (-not (Test-Path (Join-Path $src 'infer.py'))) { Say "NeDO not found at $src (the plugin's Resources\NeDO\vendor)"; exit 1 }

# 1. NVIDIA GPU, or stop: Chaos is the fallback
$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if (-not $smi) { Say 'no NVIDIA driver (nvidia-smi not found): Garment keeps Chaos.'; exit 2 }
$gpu = (& nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader 2>$null | Select-Object -First 1)
if (-not $gpu) { Say 'no NVIDIA GPU answered: Garment keeps Chaos.'; exit 2 }
Say "GPU: $gpu"

# 2. Python 3.12 or newer
if (-not $Python) {
    foreach ($v in '3.14', '3.13', '3.12') {
        try { $p = (& py "-$v" -c 'import sys; print(sys.executable)' 2>$null); if ($LASTEXITCODE -eq 0 -and $p) { $Python = $p.Trim(); break } } catch {}
    }
}
if (-not $Python) { Say 'Python 3.12+ not found: install it (python.org) and run again, or pass -Python.'; exit 1 }
Say "Python: $Python"

# 3. venv with pinned packages
New-Item -ItemType Directory -Force $Root | Out-Null
$venv = Join-Path $Root 'venv'; $py = Join-Path $venv 'Scripts\python.exe'
if (-not (Test-Path $py)) { & $Python -m venv $venv; if ($LASTEXITCODE) { throw 'venv failed' } }
& $py -m pip install --disable-pip-version-check -q --upgrade pip
Say "installing $Torch (CUDA 13.0 build, about 3 GB)"
& $py -m pip install --disable-pip-version-check -q $Torch --index-url $TorchIndex; if ($LASTEXITCODE) { throw 'torch install failed' }
Say "installing $($Pins -join ', ')"
& $py -m pip install --disable-pip-version-check -q @Pins; if ($LASTEXITCODE) { throw 'package install failed' }

# 4. smoke test: CUDA from torch and warp, triton present, the shipped NeDO imports
$check = @'
import json, sys, torch, triton, warp as wp
sys.path.insert(0, sys.argv[1]); import nedo
wp.config.quiet = True; wp.init()
ok = torch.cuda.is_available() and wp.is_cuda_available()
print(json.dumps(dict(ok=bool(ok), torch=torch.__version__, warp=wp.__version__, gpu=torch.cuda.get_device_name(0) if ok else None)))
sys.exit(0 if ok else 1)
'@
$res = & $py -I -c $check $src 2>$null | Select-Object -Last 1
if ($LASTEXITCODE) { Say "not usable: $res. Garment keeps Chaos."; exit 1 }
$info = $res | ConvertFrom-Json
@{ python = $py; source = $src; runner = (Join-Path $PSScriptRoot 'nedo_run.py'); torch = $info.torch; warp = $info.warp; gpu = $info.gpu; installed = (Get-Date).ToString('s') } |
    ConvertTo-Json | Set-Content (Join-Path $Root 'nedo.json') -Encoding utf8
Say "ready: $($info.gpu), torch $($info.torch), warp $($info.warp) -> $Root\nedo.json"
exit 0
