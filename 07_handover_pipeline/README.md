# One-mouse pipeline with automatic QA

`bash run_mouse.sh <mouse_id> <config.sh>` runs, for one mouse: shift correction (s0 + C) -> gradient table (y flip) -> tensor, FA, MD, colour FA -> CSD + iFOD2 (100k) -> labels (T2 to b0, FLIRT with matching strides) -> 332 x 332 connectome -> `qa.txt` and `qa_colourFA.png`. Finished steps are skipped, so a failed run can be restarted.

Input per mouse (set the patterns in `config_example.sh` for the control cohort or `config_glp1_example.sh` for the GLP-1 cohort): `deg.nii.gz` (denoised, Gibbs-removed DWI), `mask.nii.gz`, `grad_orig.b`, the T2 and the atlas labels in T2 space. The atlas-to-T2 registration (ANTs) is not part of this script.

The y flip (negate column 2 of the table) is fixed in the config (`YFLIP=1`). It was chosen with `dwigradcheck` on shift-corrected data (22 of 23 GLP-1 mice, 33 of 34 controls) and agrees with the callosal anatomy in all 57 mice. It is validated for this scanner and protocol only; for another protocol run `dwigradcheck` first.

QA: PASS / WARN lines for label coverage, FLIRT matrix, label count, head orientation (from the labels), FA == 0 share; INFO lines with reference ranges from our 57 mice (mean FA, direction share along j, mean streamline length, homotopic / interhemispheric share). Thresholds marked in the text are not validated; check the colour FA picture too (red left-right, blue dorsal-ventral, green front-back; the callosum should be a continuous red arch).

Several mice: `cat ids.txt | xargs -P 2 -I{} bash run_mouse.sh {} config.sh` (ids.txt = one mouse id per line), one or two at a time (CSD and tckgen use 8 threads each; watch memory).

Tested (one control mouse; three GLP-1 mice, two of them run in parallel, 3.5-4 min per mouse on a 256-core server): QA passed for all, FA identical to our earlier run, mean streamline length and connectome (edge-count correlation 0.98-0.99) close to the earlier run of the same mouse; restarting after deleting the label and connectome outputs redid only those steps and gave identical `tracks.tck` and `count.csv`. Not tested: the other GLP-1 mice, a new cohort, more than two mice in parallel, memory use.
