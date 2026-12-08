# usage: bash roi_tractography.sh A B [mouse] [N]  -- seed in label A, must reach label B and stop there (-stop), must not enter the other hemisphere (-exclude); then the same pair +166
E=/mnt/newStor/paros/paros_WORK/aurora/eddy_ysign_test
A=$1; B=$2; M=${3:-B26010902}; N=${4:-2000}
S=$E/glp1_tract_sc/$M; L=$S/fix/label_global.mif; F=$S/yflip/fod.mif; K=$E/glp1_check/$M/mask.mif
O=$E/conn_pair/$M/roi2; mkdir -p $O; cd $O
for f in $L $F $K; do [ -f $f ] || { echo "MISSING $f"; exit 1; }; done
for h in 0 166; do
  a=$((A+h)); b=$((B+h))
  mrcalc $L $a -eq seed_$a.mif -datatype uint8 -force -quiet
  mrcalc $L $b -eq inc_$b.mif -datatype uint8 -force -quiet
  if [ $h = 0 ]; then mrcalc $L 166 -gt exc_$a-$b.mif -datatype uint8 -force -quiet
  else mrcalc $L 0 -gt $L 167 -lt -mult exc_$a-$b.mif -datatype uint8 -force -quiet; fi
  echo "voxels: seed $a $(mrstats seed_$a.mif -ignorezero -output count 2>/dev/null | tail -1), target $b $(mrstats inc_$b.mif -ignorezero -output count 2>/dev/null | tail -1), excluded (other hemisphere) $(mrstats exc_$a-$b.mif -ignorezero -output count 2>/dev/null | tail -1)"
  tckgen $F roi2_$a-$b.tck -algorithm iFOD2 -seed_image seed_$a.mif -include inc_$b.mif -stop -exclude exc_$a-$b.mif -mask $K -select $N -cutoff 0.1 -minlength 0.5 -maxlength 80 -nthreads 8 -force -quiet
  echo "labels $a-$b: $(tckstats -output count roi2_$a-$b.tck | tail -1) streamlines, mean length $(tckstats -output mean roi2_$a-$b.tck | tail -1) mm"
done
