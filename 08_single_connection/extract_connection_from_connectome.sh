# usage: bash extract_connection_from_connectome.sh A B [mouse]   -- streamlines of one connection (labels A and B, and the same pair in the other hemisphere = +166)
E=/mnt/newStor/paros/paros_WORK/aurora/eddy_ysign_test
A=$1; B=$2; M=${3:-B26010902}
S=$E/glp1_tract_sc/$M; L=$S/fix/label_global.mif; T=$S/yflip/tracks_100k.tck
O=$E/conn_pair/$M; mkdir -p $O; cd $O
for f in $L $T; do [ -f $f ] || { echo "MISSING $f"; exit 1; }; done
[ -f assign.txt ] || tck2connectome -quiet -force -symmetric -zero_diagonal -assignment_radial_search 1 $T $L conn.csv -out_assignments assign.txt
A2=$((A+166)); B2=$((B+166))
for pair in "$A $B" "$A2 $B2"; do
  set -- $pair
  rm -f pair_*.tck
  connectome2tck -quiet -force -nodes $1,$2 -exclusive -files per_edge $T assign.txt pair_
  ls pair_*.tck
  [ -f pair_$1-$2.tck ] || { echo "no file pair_$1-$2.tck (see list above)"; continue; }
  c=$(tckstats -output count pair_$1-$2.tck 2>/dev/null | tail -1); l=$(tckstats -output mean pair_$1-$2.tck 2>/dev/null | tail -1)
  m=$(awk -v r=$1 -v c=$2 'NR==r{ gsub(/,/," "); print $c }' conn.csv)
  cp pair_$1-$2.tck keep_$1-$2.tck
  echo "labels $1-$2: streamlines in file $c, mean length $l mm, connectome entry $m"
done
