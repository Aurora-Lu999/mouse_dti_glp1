#!/bin/bash
# Opens the single-connection example (mouse B26010902) in mrview.
# Usage:  bash open_view.sh
cd "$(dirname "$0")" || exit 1

if ! command -v mrview >/dev/null 2>&1; then
  echo "mrview was not found. It is part of MRtrix3 (https://www.mrtrix.org)."
  exit 1
fi

for f in b0_s.nii.gz seed_59.mif inc_51.mif seed_225.mif inc_217.mif \
         show400_trim_59-51.tck show400_trim_225-217.tck; do
  if [ ! -f "$f" ]; then
    echo "Missing file: $f (keep all files in the same folder as this script)"
    exit 1
  fi
done

mrview b0_s.nii.gz -mode 2 \
  -overlay.load seed_59.mif  -overlay.colour 255,170,0 -overlay.opacity 0.6 -overlay.threshold_min 0.5 \
  -overlay.load inc_51.mif   -overlay.colour 0,90,255  -overlay.opacity 0.6 -overlay.threshold_min 0.5 \
  -overlay.load seed_225.mif -overlay.colour 255,170,0 -overlay.opacity 0.6 -overlay.threshold_min 0.5 \
  -overlay.load inc_217.mif  -overlay.colour 0,90,255  -overlay.opacity 0.6 -overlay.threshold_min 0.5 \
  -tractography.load show400_trim_59-51.tck \
  -tractography.load show400_trim_225-217.tck \
  -tractography.opacity 0.5
