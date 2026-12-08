# Single-connection streamlines and a check of the label positions

Server paths and the default example mouse are hard-coded in the scripts; adapt them.

- `extract_connection_from_connectome.sh A B [mouse]`: takes the streamlines of one region pair out of an existing whole-brain tractogram (`tck2connectome -out_assignments` + `connectome2tck`), for the pair and the same pair in the other hemisphere (ids + 166). The number of streamlines in the file equals the connectome entry, which is the built-in check. With 100k whole-brain streamlines a single pair has few streamlines (9 and 5 for hypothalamus - hippocampus in the example mouse).
- `roi_tractography.sh A B [mouse] [N]`: ROI-targeted tractography with the same CSD fibre orientation distribution: seed = whole label A, streamlines must reach label B and stop there (`-stop`), must not enter the other hemisphere (`-exclude`, labels > 166 or <= 166). N streamlines are generated, so the count is chosen, not a connection strength; use it for pictures and path shape, not for connection strength.
- `trim_tck.py in.tck seed.nii.gz target.nii.gz out.tck [N]`: display only; keeps each streamline from its first point inside the seed label to its end in the target (streamlines grow in both directions from the seed, so one end otherwise extends beyond the seed).
- `chk_labels_on_t2.py`, `chk_labels_on_b0.py`: outlines of two labels (default hypothalamus and hippocampus) on the T2 (atlas-to-T2 step only) or on the mean b0 (b0 space), in the coronal slices through the label centroids. Eye check only.

Image axes in our data (checked with label centroids in one mouse, and the left-right and dorsoventral axes in all 57 mice): image x = left-right, image y = dorsoventral (+y ventral), image z = anteroposterior (+z anterior). `mrview` writes A/P/S/I letters from the NIfTI header; they do not describe the anatomy here: in an `mrview` sagittal view (x fixed) left = ventral and top = anterior; rotate the picture 90 degrees counter-clockwise to get anterior left and dorsal up. Do not print the mrview orientation letters in figures.

`mrcentroid` without `-voxelspace` printed the voxel index plus the grid translation in our version, not scanner mm. Scanner mm = translation + voxel size x voxel index (diagonal transform).
