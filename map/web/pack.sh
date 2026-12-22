# compresse tout ce qui concerne une zone : sh pack.sh q1
cd "$(dirname "$0")"; mkdir -p data
for f in /tmp/web/raw/$1_*.glb; do n=$(basename $f .glb); case $n in *_ext) a="512 256 0.0003";; *_int_*) a="512 0 0.0003";; *_objets) a="256 0 0.006";; *_col) a="256 0 0.00012 0 col";; esac; node pack.mjs $f data/$n.glb $a 2>&1 | grep ' tri '; done
