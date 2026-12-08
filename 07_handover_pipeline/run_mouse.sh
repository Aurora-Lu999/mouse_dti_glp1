#!/bin/bash
# One mouse, from denoised DWI to connectome, with automatic QA.  usage: bash run_mouse.sh <mouse_id> <config.sh>
# Steps skip when their output exists, so a failed run can be restarted. Needs MRtrix3 and FSL.
M=$1; CFG=$2; [ -n "$M" ] && [ -f "$CFG" ] || { echo "usage: bash run_mouse.sh <mouse_id> <config.sh>"; exit 1; }
source $CFG; HERE=$(cd $(dirname $0) && pwd)
IN=$(eval echo $IN_DIR_PATTERN); T2=$(eval echo $T2_PATTERN); LAB=$(eval echo $LAB_PATTERN)
O=$OUT_ROOT/$M; mkdir -p $O; LOG=$O/run.log
say() { echo "[$(date +%H:%M:%S)] $M: $*" | tee -a $LOG; }
fail() { echo "[$(date +%H:%M:%S)] $M: FAILED: $*" | tee -a $LOG; exit 1; }
for f in $IN/deg.nii.gz $IN/mask.nii.gz $IN/grad_orig.b $T2 $LAB $SHIFT_PY; do [ -f $f ] || fail "missing input $f"; done
say start

# 1 shift correction (every DW volume shifted along the phase-encoding axis j; gradient directions not used)
if [ ! -f $O/sc/corr.nii.gz ]; then $PY $SHIFT_PY $IN $O/sc sc >> $LOG 2>&1 || fail "shift correction"; fi
[ -f $O/sc/corr.nii.gz ] || fail "no corrected DWI"; say "1 shift correction done"

# 2 gradient table, tensor, colour FA
if [ "$YFLIP" = 1 ]; then awk '!/^#/ && NF>=4 {printf "%.8f %.8f %.8f %.8f\n",$1,-$2,$3,$4}' $IN/grad_orig.b > $O/grad_use.b
else awk '!/^#/ && NF>=4' $IN/grad_orig.b > $O/grad_use.b; fi
mrcalc $IN/mask.nii.gz 0.5 -gt $O/mask.mif -datatype uint8 -force -quiet
mrconvert $O/sc/corr.nii.gz $O/dwi.mif -grad $O/grad_use.b -force -quiet || fail "mrconvert dwi"
dwi2tensor $O/dwi.mif $O/dt.mif -mask $O/mask.mif -force -quiet
tensor2metric $O/dt.mif -fa $O/fa.mif -adc $O/md.mif -vector $O/v1.mif -mask $O/mask.mif -force -quiet
mrcalc $O/v1.mif $O/fa.mif -mult 2.5 -mult 1 -min $O/colourFA.nii.gz -force -quiet
for x in fa md; do mrconvert -strides 1,2,3 $O/$x.mif $O/$x.nii.gz -force -quiet; done
mrconvert -strides 1,2,3,4 $O/v1.mif $O/v1.nii.gz -force -quiet; mrconvert -strides 1,2,3 $O/mask.mif $O/mask.nii.gz -force -quiet
[ -s $O/fa.nii.gz ] || fail "tensor"; say "2 tensor and colour FA done (YFLIP=$YFLIP)"

# 3 tractography (CSD, iFOD2)
if [ ! -f $O/tracks.tck ]; then
  dwi2response tournier $O/dwi.mif $O/response.txt -mask $O/mask.mif -nthreads $NTHREADS -force -quiet || fail "response"
  dwi2fod csd $O/dwi.mif $O/response.txt $O/fod.mif -mask $O/mask.mif -nthreads $NTHREADS -force -quiet || fail "csd"
  tckgen $O/fod.mif $O/tracks.tck -algorithm iFOD2 -seed_image $O/mask.mif -mask $O/mask.mif -select $NTRACK -cutoff 0.1 -minlength 0.5 -maxlength 80 -nthreads $NTHREADS -force -quiet || fail "tckgen"
fi
tckstats -output mean $O/tracks.tck 2>/dev/null | tail -1 > $O/meanlen.txt; say "3 tractography done"

# 4 labels: T2 -> mean b0 (6 dof, mutual information). b0 and T2 must have the same strides, otherwise FLIRT can fail by 180 degrees.
if [ ! -f $O/label_global.mif ]; then
  dwiextract $O/dwi.mif $O/b0vols.mif -bzero -config BZeroThreshold 50 -force -quiet
  mrmath $O/b0vols.mif mean $O/b0.nii.gz -axis 3 -force -quiet
  mrconvert $O/b0.nii.gz $O/b0_s.nii.gz -strides $T2 -force -quiet
  flirt -in $T2 -ref $O/b0_s.nii.gz -omat $O/T2_to_b0.mat -dof 6 -cost mutualinfo -out $O/T2_in_b0.nii.gz
  flirt -in $LAB -ref $O/b0_s.nii.gz -out $O/label_flirt.nii.gz -applyxfm -init $O/T2_to_b0.mat -interp nearestneighbour
  mrcalc $O/label_flirt.nii.gz 1000 -gt $O/label_flirt.nii.gz 834 -sub $O/label_flirt.nii.gz -if $O/label_global.mif -datatype uint16 -force -quiet
fi
mrconvert -strides 1,2,3 $O/label_global.mif $O/label.nii.gz -force -quiet; say "4 labels done"

# 5 connectome (332 regions)
[ -s $O/count.csv ] || tck2connectome $O/tracks.tck $O/label_global.mif $O/count.csv -symmetric -zero_diagonal -assignment_radial_search 1 -force -quiet
[ -s $O/count.csv ] || fail "connectome"; say "5 connectome done"

# 6 automatic QA
$PY $HERE/qa_mouse.py $M $O 2>&1 | tee $O/qa.txt | tee -a $LOG
say "done; QA in $O/qa.txt, colour FA picture in $O/qa_colourFA.png"
