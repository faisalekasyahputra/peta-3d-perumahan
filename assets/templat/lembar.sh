#!/bin/sh
# lembar.sh hasil lebar kolom a b c ... : gabung potret jadi satu lembar
o=$1; w=$2; k=$3; shift 3; cd "$(dirname "$0")/bukti"; i=""; f=""; n=0; for x in "$@"; do i="$i -i $x.jpg"; f="$f[$n]scale=$((w/k)):-2[s$n];"; n=$((n+1)); done
l=""; s=""; for j in $(seq 0 $((n-1))); do s="$s[s$j]"; x=$((j%k)); y=$((j/k)); X=0; [ $x -gt 0 ] && X=$(seq -s+ 0 $((x-1)) | sed 's/[0-9]\+/w0/g'); Y=0; [ $y -gt 0 ] && Y=$(seq -s+ 0 $((y-1)) | sed 's/[0-9]\+/h0/g'); l="$l|${X}_$Y"; done
ffmpeg -v error -y $i -filter_complex "$f${s}xstack=inputs=$n:layout=${l#|}" -frames:v 1 $o.jpg
