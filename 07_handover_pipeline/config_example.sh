# Config for run_mouse.sh: edit the paths for your cohort. Patterns are expanded per mouse; ${M} = mouse id.
ROOT=/mnt/newStor/paros/paros_WORK/aurora
OUT_ROOT=$ROOT/eddy_ysign_test/pipeline_out          # one folder per mouse is created here
SHIFT_PY=$ROOT/eddy_ysign_test/eddy2_sc.py           # shift correction script (model sc: s0 + C)
# Input folder per mouse: deg.nii.gz (denoised + Gibbs-removed 4D DWI), mask.nii.gz (brain mask, DWI space),
# grad_orig.b (gradient table as exported, 4 columns, a leading '#' line is fine)
IN_DIR_PATTERN='$ROOT/eddy_cohort/${M}'
T2_PATTERN='$ROOT/data/GLP_1/control_niis/T2/${M}_T2_bfc.nii.gz'                      # T2 (same space as the labels)
LAB_PATTERN='$ROOT/diffusion_control_batch_corrected/${M}/${M}_labels_BFCspace.nii.gz' # atlas labels (332 regions) in T2 space
YFLIP=1          # 1 = negate column 2 of the gradient table (validated for this scanner / protocol, see README), 0 = keep
NTHREADS=8
NTRACK=100000
PY=/home/aurora/.conda/envs/aurora_ants/bin/python   # needs numpy, scipy, nibabel, matplotlib
