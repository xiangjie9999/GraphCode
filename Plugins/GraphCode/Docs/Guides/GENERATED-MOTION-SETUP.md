# Set up a motion generator

Kimodo turns a sentence into a body animation. GraphCode Move brings the motion onto your character so you can add poses, foot contacts and a grip in a `.gcmove` animation file. This page sets up the text generator first; [Set up motion from video](#set-up-motion-from-video) at the end sets up the second one, which reads a film instead of a sentence. [Choose between them](CAPABILITY-MAP.md#choose-the-route-for-a-human-or-animal-motion).

**GraphCode ships no generator, no model weights and no text encoder.** You install the generator on your own machine and accept its licences yourself. The setup script below downloads Kimodo, its motion model and its text encoder from their publishers into a folder you choose. Before it installs, it lists each one with its source and a link to its licence.

## What you need

> **Do this first.** Create a Hugging Face account or sign in, open the Meta Llama 3 8B Instruct model page, accept Meta’s licence there and request access. Meta reviews requests by hand, so approval can take hours or days. Until access is granted, setup can stop with `WAITING FOR ACCESS` (exit 3). Run it again once the model page confirms access. Completed steps are kept. [Request model access](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct)

- Windows and Unreal with GraphCode Move installed, and Windows PowerShell 5.1 or PowerShell 7.
- An NVIDIA GPU with at least **8 GB VRAM** and a driver supporting **CUDA 12.8** or newer. Setup runs the text encoder, which prepares prompts for Kimodo, on the CPU below 20 GB VRAM.
- At least **24 GB system RAM** and **30 GB free disk space** on the installation drive.
- `uv` for installing the Python environment. If `winget` is available, type `yes` when setup offers to install `uv`. Setup refreshes its PATH and checks the usual install locations. If it still reports `uv` missing after installation, open a new PowerShell window and run setup again. [Install uv](https://docs.astral.sh/uv/getting-started/installation/)
- Git and a C++ compiler are optional. Kimodo’s own foot cleanup needs both. You can skip them and still use Move to plant the feet.

The panel lists the checks under **What the machine has**. You can also run `nvidia-smi` to see the GPU memory and driver, and open **Task Manager > Performance > Memory** to see system RAM.

Setup downloads about **20 GB**, including about 16 GB for the text encoder, 1.1 GB for the motion model and 2.6 GB for PyTorch. Allow roughly 30–60 minutes for a first install on a 100–200 Mbps connection once access is approved.

## Install and start Kimodo

1. In Unreal, open **Window > GraphCode Motion Generator** and press **Set up Kimodo** to open setup in its own PowerShell window. If the menu entry is missing, enable GraphCode Move under **Edit > Plugins** and restart the editor. The Unreal console command `GraphCode.Generator.Open` also opens the panel. Use the PowerShell method below if Unreal is closed or you want another installation folder or port.
2. Leave the PowerShell window open while setup runs. Setup prints `OK` or `STOP` for each check. It lists what it installs, where each comes from and a link to its licence, including the **NVIDIA Open Model License** for the Kimodo-SOMA-RP-v1.2 motion model and the **Meta Llama 3 Community License** for the text encoder. Each licence is its publisher's: read it on its page. Setup prints `PREFLIGHT READY` and continues installing. [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) · [Meta Llama 3 Community License](https://www.llama.com/llama3/license/)
3. If you need to sign in, setup opens the model access page and runs `hf auth login`. Open the device page at the address shown in PowerShell, `hf.co/oauth/device`. Enter the device code from the window and approve sign-in with your Hugging Face account. The device code is all you need for the browser sign-in. Once approved, return to PowerShell.
4. The 16 GB text encoder may download with little visible progress. If you need to stop during the download, press **Ctrl+C**. Running setup again for the same folder reuses completed steps and resumes downloading. If the window closes before you can read the result, use the PowerShell method below to keep the output visible.
5. `READY` in PowerShell means installation and the setup test are complete. Wait a few seconds for **Kimodo (NVIDIA)** to appear in the open panel, then press **Start**. The row shows `Kimodo (NVIDIA): starting` while it loads and `Kimodo (NVIDIA): ready` when it can take requests. First start can take about a minute, because the text encoder loads on the CPU; if the row stays on `starting`, read `<Project>\Saved\Logs\GcGenerator-kimodo.log`. **Test** times a two-second generation run and imports no animation.
6. Under **Generate**, enter a prompt and set **Seconds**, **Seed** and **Takes**. The **Takes** field sets how many animations to generate. Press **Generate**. In the **Takes** list, choose a skeletal mesh in **Character** and press **Preview** beside the take you want. Preview shows the motion on Kimodo’s original skeleton and on your character side by side. If **Character** only shows `(none)`, add a skeletal mesh to your project and reopen the list. **Open** finds the generated animation in the Content Browser. [Generated motion author guide](GENERATED-MOTION.md)

### Run setup from PowerShell

Find `Setup-Kimodo.ps1` under `Resources\Generators\Kimodo` in `GraphCodeMove`. Look under the project’s `Plugins\` folder or `<Unreal installation>\Engine\Plugins\Marketplace\` for a Fab or Marketplace install. In File Explorer, hold **Shift**, right-click the script and choose **Copy as path**. Open **Windows PowerShell** or **PowerShell 7** from Start and paste that path after `-File`. Keep the quotes around the path. Use `pwsh` in place of `powershell` to run it with PowerShell 7.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Path\To\GraphCodeMove\Resources\Generators\Kimodo\Setup-Kimodo.ps1"
```

The default folder is `%LOCALAPPDATA%\GraphCode\Generators\Kimodo` and the default port is `47860`. The optional command below changes both. `-ExecutionPolicy Bypass` applies to this PowerShell process. If organizational policy still blocks the script, ask your administrator how to run it on that machine.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Path\To\GraphCodeMove\Resources\Generators\Kimodo\Setup-Kimodo.ps1" -Folder "D:\Generators\Kimodo" -Port 47861
```

## If setup stops

| What you see | What to do |
|---|---|
| `STOP` with an NVIDIA GPU, driver or memory message | Meet the minimums above and rerun. If `nvidia-smi` is missing or the driver is old, install a current NVIDIA driver. |
| `STOP: only … GB free … 30 GB needed` | Use the `-Folder` command above to choose a drive with enough space. |
| `WAITING FOR ACCESS` (exit 3) | Check that the signed-in account can download the model. Once access is granted, rerun setup using that account. [Meta Llama 3 8B Instruct access](https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct) |
| `STOP` naming `huggingface.co` (exit 2) | Check that the machine can reach Hugging Face, including any proxy settings, then rerun. If the message names a model page, check the connection and that page. |
| `STOP: port … is in use by another program` | Rerun with `-Port` and a free port. |
| The setup test fails | Read the PowerShell message and open `<Folder>\logs\smoke.err.txt`. |
| `Kimodo (NVIDIA): failed: <reason>` in the panel | Read the reason and open `<Project>\Saved\Logs\GcGenerator-kimodo.log`. The row shows `Its log: …` when this editor started the generator or the generator has failed, if the log exists. |

## What setup installs

The chosen folder contains the `kimodo` code, `venv` Python environment, `hf` motion model cache, `text-encoders` files, connector scripts and `generator.json`. For an install outside the default generator directory, setup also registers the install through `%LOCALAPPDATA%\GraphCode\Generators\Kimodo\generator.json`. If an existing install occupies that location, setup reports the conflict and preserves that install.

To remove Kimodo, press **Stop** next to it in the panel and remove the installation folder. For a custom installation, also remove the registration manifest at `%LOCALAPPDATA%\GraphCode\Generators\Kimodo\generator.json` if it points to that folder. Animations saved in your Unreal project stay available.

## Your first move file

Replace `character:` with the package path of your character Blueprint. Set `part:` to the name of its skeletal mesh component in the Blueprint’s **Components** list. The example calls that component `Body`. Set `ik_rig:` to the package path of the IK Rig asset for that body.

The IK Rig defines each leg chain as a named run of bones, from the upper leg through the foot. Open your IK Rig asset and find the names of its left and right leg chains in the **IK Retargeting** panel. Use those names in place of `leg_l` and `leg_r`. A contact profile supplies a weight from the times a foot is down. `plant()` uses that weight to hold the foot on the floor. Set `ground(z=0)` to your floor height in centimetres. [Unreal IK Rig chain names](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.7#retarget-chains)

```gcmove
gcmove 2 character:/Game/Hero/BP_Hero part:Body
         ik_rig:/Game/Hero/IK_Hero into:/Game/Hero/Anims fps:30
generator:kimodo
build { A_StepStop = $StepStop }
Floor = ground(z=0)
LeftDown = profile(curve=contact.left_foot, smooth=0.12s)
RightDown = profile(curve=contact.right_foot, smooth=0.12s)

StepStop = clip(prompt='A person takes two steps forward and comes to a stop.', frames=72, seed=7) {
  plant(leg_l, on=$Floor, weight=$LeftDown)
  plant(leg_r, on=$Floor, weight=$RightDown)
  collision(self)
}
```

Save the example as `<Project>\Content\Hero\Anims\StepStop.gcmove`. `generator:kimodo` picks the generator. `A_StepStop = $StepStop` writes the `StepStop` clip as `/Game/Hero/Anims/A_StepStop`, using the `into:` folder.

Keep Unreal open and ask an AI assistant connected to the GraphCode MCP bridge to run `gc_apply`, exposed by the bridge as `unreal_gc_apply`. Use the source package path, without the `.gcmove` extension. [Connect your assistant to GraphCode](../CONNECTING.md#the-short-version)

Check the file first.

```text
unreal_gc_apply({"asset_path":"/Game/Hero/Anims/StepStop","dry_run":true,"create":true})
```

Then build it with the same tool.

```text
unreal_gc_apply({"asset_path":"/Game/Hero/Anims/StepStop","dry_run":false,"create":true})
```

The finished reply starts with `Built 1 animation` and lists `/Game/Hero/Anims/A_StepStop` in `built_assets`. Read any warnings and open the new animation in Unreal to play it. [GCMOVE build and playback steps](GCMOVE.md)

To repeat a single-take request from the panel, use its prompt and **Seed**. Multiply **Seconds** by the file’s `fps:` and round to a whole interval for `frames=`. At 30 fps, 2.4 seconds gives `frames=72`, or 72 steps between 73 sampled poses. An unchanged request can reuse the saved take. Change `seed=` to ask for another. [Generated motion author guide](GENERATED-MOTION.md)

## Set up motion from video

This sets up a second generator on the same machine. It turns a short film of one person into a take ([Motion from a video](MOTION-FROM-VIDEO.md)). It runs the FlowHMR model, which reads the film, and the SAM 3D Body model, which reads the person's body in it. GraphCode ships neither. You download the gated files and accept their licences yourself. The body each take is made on is built on this machine from your own body-model file, and stays on it.

### What you need

- Windows and Unreal with GraphCode Move installed, and Windows PowerShell 5.1 or PowerShell 7.
- An NVIDIA GPU with at least **11 GB** of memory and a driver for **CUDA 12.8** or newer (Windows driver 570.65 or newer). Setup installs PyTorch 2.7.1 for CUDA 12.8, which runs on RTX 50-series cards and older ones alike.
- At least **16 GB** of system RAM and **30 GB** free on the installation drive.
- `uv`, as for the text generator.
- Port **47861** free on this machine. The text generator uses 47860.

### The steps only you can do

Setup prints these and does none of them. It never signs in anywhere and never reads a token.

1. Make a Hugging Face account if you have none, open the [SAM 3D Body page](https://huggingface.co/facebook/sam-3d-body-dinov3), request access and wait until it is granted. Approval is by hand and can take time.
2. Once access is granted, download SAM 3D Body's three files in your browser, signed in to that account, into your **Downloads** folder. The links are to the release setup checks against, on Hugging Face:
   - [model.ckpt](https://huggingface.co/facebook/sam-3d-body-dinov3/resolve/11aaa346c7204874a1cbafe3d39a979080b2c55a/model.ckpt?download=true) (2.0 GB)
   - [model_config.yaml](https://huggingface.co/facebook/sam-3d-body-dinov3/resolve/11aaa346c7204874a1cbafe3d39a979080b2c55a/model_config.yaml?download=true)
   - [assets/mhr_model.pt](https://huggingface.co/facebook/sam-3d-body-dinov3/resolve/11aaa346c7204874a1cbafe3d39a979080b2c55a/assets/mhr_model.pt?download=true) (0.7 GB)

   If you use the Hugging Face command line yourself instead, after your own `hf auth login`:

   ```powershell
   hf download facebook/sam-3d-body-dinov3 model.ckpt model_config.yaml assets/mhr_model.pt --revision 11aaa346c7204874a1cbafe3d39a979080b2c55a --local-dir "$env:USERPROFILE\Downloads\sam-3d-body"
   ```

3. Register at the [MANO site](https://mano.is.tue.mpg.de/), accept its licence there and, on its [download page](https://mano.is.tue.mpg.de/download.php), download the **Extended SMPL+H model**, `smplh.tar.xz`, into your **Downloads** folder. GraphCode never ships or copies this file. The body and every take are made on your machine from it, and nothing made from it is shipped, packed or bundled.

### Run setup

Find `Setup-FlowHMR.ps1` under `Resources\Generators\FlowHMR` in `GraphCodeMove`, as for the text generator's script, and run it the same way.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Path\To\GraphCodeMove\Resources\Generators\FlowHMR\Setup-FlowHMR.ps1"
```

The default folder is `%LOCALAPPDATA%\GraphCode\Generators\FlowHMR` and the default port is `47861`. `-Folder` and `-Port` change them. If your three SAM 3D Body files or `smplh.tar.xz` are somewhere other than Downloads, name the places with `-ImportFrom`, several separated by `;`. `-CheckOnly` prints the checks as one line of JSON, asks nothing and creates nothing.

Setup prints `OK` or `STOP` for the GPU, the driver, the memory, the disk, `uv` and the port. It prints the steps above, then lists what it installs, where each comes from and a link to its licence: FlowHMR's code and weights, SAM 3D Body, DINOv3, YOLOX, the SMPL joint regressor and SMPL+H. Each licence is its publisher's: read it on its page. `PREFLIGHT READY` means every check passed. Then it installs, in eight steps, each timed and each skipped on a later run once it is done:

1. **source**: FlowHMR, SAM 3D Body's code and YOLOX at fixed commits, from GitHub.
2. **python**: a Python 3.10 environment with PyTorch 2.7.1 for CUDA 12.8, FlowHMR's requirements, YOLOX and pycolmap. It checks that PyTorch sees the GPU.
3. **weights**: the FlowHMR checkpoint (from Hugging Face, `fafsaf1/flowhmr-0.46B`), the YOLOX-L person detector (from YOLOX's GitHub release) and the SMPL joint regressor (from GVHMR's GitHub repository), each checked by size and SHA-256. A stopped download resumes.
4. **dinov3**: the code of SAM 3D Body's backbone, at a fixed commit from GitHub.
5. **your files**: finds SAM 3D Body's three files and `smplh.tar.xz` and checks them. The SAM 3D Body files must match the release linked above. From the archive it takes only `neutral\model.npz` and checks that it is the 16-component Extended SMPL+H model. Each file goes in place as a hard link on the same drive, or a copy, and your downloads stay where they are. If a file is not there yet, setup lists the links and stops with `WAITING FOR YOUR FILES` (exit 3). Download them and run setup again.
6. **adapter**: copies GraphCode's generator files into the folder.
7. **smoke**: starts the generator and makes one 30-frame take from FlowHMR's own example video.
8. **register**: writes `generator.json`, where Unreal finds the generator and starts it when a move file asks it for a take. You never start it yourself.

`READY` means installation and the setup test are complete. Setup downloads about **6 GB** (PyTorch 3.3 GB, the FlowHMR checkpoint 1.8 GB, the person detector 0.4 GB, the rest small) besides your own 2.8 GB of SAM 3D Body files. Every cache stays inside the folder.

### If setup or the generator stops

| What you see | What to do |
|---|---|
| `STOP: nvidia-smi found no NVIDIA GPU` or `the GPU … has less than 11 GB` | Use a machine with a larger NVIDIA GPU. |
| `STOP: … is too old for CUDA 12.8` | Update the NVIDIA driver to 570.65 or newer. |
| `STOP: memory … is under 16 GB` or `only … GB free … 30 GB needed` | Use a machine with more memory, or `-Folder` on a drive with space. |
| `WAITING FOR YOUR FILES` (exit 3) | Download each file it lists while signed in, into Downloads, and run setup again. |
| `not used: … the 300-component SMPL+H` | That file is `SMPLH_NEUTRAL.npz` from the 300-component release. Download the Extended SMPL+H model, `smplh.tar.xz`, instead. |
| `STOP: the download of … stopped` | Check the network and run setup again. The download resumes. |
| `STOP: PyTorch cannot see the NVIDIA GPU` | Update the NVIDIA driver and run setup again. |
| The setup test fails | Read the PowerShell message and open `<Folder>\logs\smoke.err.txt`. |

To remove the generator, remove the installation folder. For an install outside the default folder, also remove `%LOCALAPPDATA%\GraphCode\Generators\FlowHMR`. Animations saved in your Unreal project stay available.
