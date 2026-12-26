#!/bin/bash
# Hempasan Ki Bayu jadi pembuka 2,1 detik, dipotong dari video jadi (tanpa merekam ulang). bash promo/trailer/kait.sh feed|cerita|gameplay-lanskap
# Sumber tanpa pembuka disimpan di kerja/trailer/utuh-*.mp4; sesudah gabung.mjs dijalankan lagi, hapus utuh-*.mp4 dulu.
n=$1; A=bukti/video/final; U=bukti/video/kerja/trailer/utuh-$n.mp4; [ -f $U ] || mv $A/trailer-$n.mp4 $U
# tiap potongan dibuka sebagai masukan sendiri: satu masukan dengan tiga trim menahan puluhan detik gambar di memori
awal() { echo "[$1:v]settb=AVTB,fps=$fps[v$1];"; }
# pembuka: gambar mulai saat rumah terangkat, suaranya 0,85 detik lebih awal supaya dentumannya ikut
if [ $n = gameplay-lanskap ]; then fps=60; b=3500k; in="-ss 50.5 -t 2.1 -i $U -ss 49.65 -t 2.1 -i $U -i $U"; f="$(awal 0)$(awal 2)[v0][v2]xfade=fadewhite:duration=0.3:offset=1.8[v];[1:a][2:a]acrossfade=d=0.3[a]"
else fps=30; b=3300k; in="-ss 38.5 -t 2.1 -i $U -ss 37.65 -t 2.1 -i $U -t 31.8 -i $U -ss 33.5 -i $U"; f="$(awal 0)$(awal 2)$(awal 3)[v0][v2]xfade=fadewhite:duration=0.3:offset=1.8[x];[x][v3]xfade=fade:duration=0.3:offset=33.3[v];[1:a][2:a]acrossfade=d=0.3[y];[y][3:a]acrossfade=d=0.3[a]"; fi
w="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -ar 48000"
ffmpeg -v error -y $in -filter_complex "$f;[v]split[p][q];[a]asplit[r][s]" -map "[p]" -map "[r]" -c:v libx264 -crf 17 -preset fast -threads 4 -rc-lookahead 20 $w -b:a 256k $A/trailer-$n.mp4 -map "[q]" -map "[s]" -c:v libx264 -preset fast -b:v $b -maxrate 5800k -bufsize 8000k -threads 4 -rc-lookahead 20 $w -b:a 128k $A/trailer-$n-ringan.mp4
