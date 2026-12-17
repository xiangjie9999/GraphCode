# nedo_infer.py: NeDO's infer.py with deterministic execution, so the same input bakes the same cloth.
# NEDO_DET: comma list of 'warp' (Warp RUN_TO_RUN atomics), 'torch' (torch deterministic kernels). Default none: Warp's RUN_TO_RUN breaks NeDO's CUDA graph capture and did not make runs repeat (9 Dec).
# Run with cwd = the NeDO source dir; arguments as infer.py.
import os, sys
det = set(filter(None, os.environ.get('NEDO_DET', '').split(',')))
import warp as wp
if 'warp' in det: wp.config.deterministic = wp.config.DeterministicMode.RUN_TO_RUN
import torch
if 'torch' in det:
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8'); torch.use_deterministic_algorithms(True, warn_only=True)
sys.path.insert(0, os.getcwd())
import infer
infer.main()
