cd /tmp/gr
printf '%s\n' "goe 80 5 7000" "goe 90 5 7000" "goe 100 5 7000" "bau 80 5 9000" "bau 90 5 9000" "bau 100 5 9000" "bau 20 5 9000" "loe 80 5 7000" "hhu 30 5 6500" "loe 40 5 7000" "bau 70 5 9000" "goe 30 5 7000" "goe 50 5 7000" "hhu 40 5 6500" "ebe 40 5 6500" "loe 50 5 7000" "loe 30 5 7000" | xargs -P 3 -L 1 bash -c '
 g=$0; km=$1; s=$2; D=$3; case $g in bau) x=-21956; z=-36837;; loe) x=-4973; z=-27243;; goe) x=17642; z=-34099;; hhu) x=270; z=-18500;; ebe) x=-11114; z=-17600;; esac; R=$((8000+km*260+(D>6000?4000:0))); T=$((25+km/3))
 POI=/tmp/gr/poise.json CX=$x CZ=$z RAD=$R DC=$D ALLE=0.3 LIM=0.62 MAX=14 node s3.js $km $((km*7+s)) $T > pool/${g}_${km}_$s.json 2>>pool/log.txt; echo "$g $km $s fertig" >> pool/stand3.txt'
