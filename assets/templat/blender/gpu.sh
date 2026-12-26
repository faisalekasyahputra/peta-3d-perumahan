#!/bin/bash
# Antrean GPU bersama: hanya satu Blender berjalan pada satu waktu. Pakai: bash blender/gpu.sh -b -P blender/azalea.py -- [arg]
K="$(dirname "$0")/.gpu-kunci"
until mkdir "$K" 2>/dev/null; do
  # kunci basi (pemilik mati) dilepas setelah 20 menit
  [ -n "$(find "$K" -maxdepth 0 -mmin +20 2>/dev/null)" ] && rmdir "$K" 2>/dev/null
  sleep 2; done
trap 'rmdir "$K"' EXIT
"/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" --factory-startup "$@" 2>&1 | grep -v -E '^(Fra:|Saved: .*tmp)' | tail -60
exit ${PIPESTATUS[0]}
