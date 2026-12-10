# Mouse DTI: shift correction, gradient-table check and connectome pipeline

Scripts used for in-vivo mouse DTI (Bruker DtiEpi, 128 x 96 x 64, 34 volumes, b = 1005-1038). 

## Steps
1. `01_shift_correction`: after denoising and Gibbs removal, every DW volume is shifted along the phase-encoding axis j: s = s0 + C (k - ck) / hk, with s0 and C fitted per volume by maximising normalised cross-correlation with the mean b0 (`eddy2_sc.py`). The gradient directions are not used in the fit.
2. `02_gradient_check`: the gradient table (y flip = negate column 2) is chosen with MRtrix `dwigradcheck` (48 axis permutation and flip options, 10000 streamlines); mean streamline length is the criterion.
3. `03_labels`: atlas labels (332 regions) in T2 space are moved to b0 space with FLIRT (6 dof, mutual information). Make sure b0 and T2 have the same NIfTI strides (`mrconvert -strides`), otherwise FLIRT can return a rotated, wrong registration. Check the label coverage of the mask for every mouse (`label_all_chk.py`, `cov2.py`).
4. `04_tractography`: CSD, iFOD2, 100k streamlines, cutoff 0.1, length 0.5-80 mm, `tck2connectome -symmetric -zero_diagonal -assignment_radial_search 1`.
5. `05_colour_fa`: tensor fit with the chosen table, colour FA, principal-direction shares.
6. `06_analysis`: homotopic and interhemispheric connectome shares, group comparisons, covariate checks.
7. `07_handover_pipeline`: one-mouse script (`run_mouse.sh <mouse> <config.sh>`) from denoised DWI to connectome with automatic QA; tested on one control mouse and three GLP-1 mice against our earlier runs of the same mice (not yet on the other GLP-1 mice, a new cohort, or more than two mice in parallel; see its README).
8. `08_single_connection`: streamlines of one region pair (from the whole-brain tractogram, or by ROI-targeted tractography), eye checks of the label positions, and an `mrview` launcher for the example (`mrview_demo/`).

Homotopic share = sum of m[i, i+166] over the 166 region pairs / sum of the upper triangle of the 332 x 332 matrix.

## Known issues
- `04_tractography/glp1_tract_sc.sh` registers T2 to a b0 written with different NIfTI strides than the T2 (T2 -1 -2 3, b0 1 2 3). Its label step is wrong in most mice: do not use its labels or count files. `glp1_tract_shift.sh` (not included here) has the same T2-to-b0 step.
- `03_labels/glp1_label_fix.sh` adds the strides fix, but still fails on 2 of 23 mice (label coverage of the mask 0.62 and 0.69). Two mice needed their own registration (scripts not included). Always check label coverage for every mouse (`cov2.py`, `label_all_chk.py`).
- The labels used for the homotopic / interhemispheric analysis come from `glp1_conn3.sh` / `conn_v4new.sh`. They write `b0_v3` with `mrconvert` and no strides option (unlike `glp1_label_fix.sh`, which forces the T2's strides); the strides of `b0_v3` were checked to equal the T2's (-1 -2 3) in every mouse, and label coverage of the mask was checked for all mice.
- Test / exploratory scripts (3-mouse shear-reorientation test): `gradcheck_shear.sh`, `shear_tab.py`, `glp1_tract_shear.sh`, `homo_shear.py`.
- Atlas-to-T2 registration scripts (ANTs) are not included; `07_handover_pipeline/run_mouse.sh` expects the atlas labels in T2 space as an input.
- `07_handover_pipeline`: the y flip (`YFLIP=1`) is validated for this scanner and protocol only; the QA reference ranges come from our 57 mice and the WARN thresholds are guesses.
- `mrview` A/P/S/I letters do not describe the anatomy of our images (see `08_single_connection/README.md`).
- Scripts that read `glp1_check/<mouse>/mask.mif`: converting it with `mrconvert` without `-strides` gives a mask with the right number of voxels in the wrong voxel order relative to the nibabel arrays of FA and V1 (Dice with the tensor-fit mask `eddy/mask.nii.gz` median 0.66, 23 of 23 mice). `05_colour_fa/haze_loc.py`, `05_colour_fa/haze_all.py` and `02_gradient_check/shear_tab.py` now read `eddy/mask.nii.gz` instead (the earlier versions gave wrong direction shares, FA > 0.2 fractions and b0 repeatability values for the GLP-1 mice; the z range `hk` used by `shear_tab.py` was identical). Use `mrconvert -strides 1,2,3` (as `03_labels/cov2.py` does) whenever a `.mif` mask is read with nibabel. Not rechecked: other scripts that are not in this repository.

## Requirements
MRtrix3, FSL, ANTs (Python), Python 3 with numpy, scipy, nibabel, matplotlib.

## Figures
The colour FA images in our slides were made in `mrview` from the outputs of `05_colour_fa/fa_sc.sh` (colour FA = V1 x FA x 2.5, capped at 1). The tractography images (original vs y flip) use a b0 underlay and the 100k tractograms from `04_tractography/glp1_tract_sc.sh`; they were rendered with `mrview` command-line options on a local machine (the figure scripts are not included). The single-connection picture (`08_single_connection`) was also made by hand in `mrview`: sagittal plane, tractography slab 5 mm, white streamlines, regions shown as silhouettes along the left-right axis (a display trick that is valid only for the sagittal slab view; use the real 3D label masks in other views), 400 of the 2000 streamlines trimmed to the section between seed and target (display only); the display settings are not scripted, so record them for every figure. For interactive viewing (both hemispheres, real 3D labels, ortho view) see `08_single_connection/mrview_demo/`.
