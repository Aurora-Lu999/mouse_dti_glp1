Single-connection example: hypothalamus <-> hippocampus (one mouse, B26010902)

HOW TO OPEN
  bash open_view.sh
  (needs MRtrix3 / mrview installed; keep all files in this folder)

WHAT YOU SEE
  Orange = hypothalamus (atlas labels 59 and 225, one per side)
  Blue   = hippocampus  (atlas labels 51 and 217, one per side)
  Streamlines = tractography between the two regions, coloured by direction
  (red left-right, green front-back, blue up-down).
  Labels are real 3D masks. Background is the b0 image.

HOW TO USE IT IN mrview
  - Click in a view to move the cursor; the other two views follow.
    Clicking the orange block in the sagittal view is a good start.
  - Tool > Tractography: "crop to slab" ticked = only the part of each
    streamline near the current slices is drawn (few streamlines).
    Unticked = all streamlines of the file are drawn (whole bundle).
  - Opacity sliders: Tractography panel (streamlines), Overlay panel (labels).
  - View > Volume render gives a 3D view.

HOW THE STREAMLINES WERE MADE (08_single_connection/roi_tractography.sh)
  - fODFs: CSD, y-flipped gradient table; algorithm iFOD2, cutoff 0.1,
    length 0.5-80 mm, brain mask of this mouse.
  - Seed: the whole hypothalamus label of one side (59: 942 voxels,
    225: 898 voxels). Target: the hippocampus label of the same side
    (51: 2869 voxels, 217: 2849 voxels).
  - Tracking stops at the first entry into the target; every label of the
    other hemisphere is excluded.
  - 2000 streamlines per side were generated. Each streamline was trimmed to
    the section between seed and target (display only). This folder holds the
    first 400 of the 2000 per side (not a random sample).

LIMITS - PLEASE READ BEFORE USING THE PICTURE
  - One mouse, one pair of regions. It is an illustration that tractography
    with these rules can extract a single connection.
  - The number of streamlines is set by us (2000), so it is not a measure of
    connection strength. It does not show that a connection exists, that a
    path is the fornix, or any group difference.
  - The letters R/L/A/P/S/I in mrview come from the file header and are not
    verified against the animal's anatomy; left/right of the animal has not
    been checked.
