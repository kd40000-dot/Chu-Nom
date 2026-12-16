#!/bin/sh
# Preserve existing configuration byte-for-byte except for appended families.
# Fail closed if the closing tag is not a standalone line or is ambiguous.
set -eu
src=$1
dst=$2
[ "$src" != "$dst" ]
tmp="$dst.tmp"
trap 'rm -f "$tmp"' EXIT HUP INT TERM
awk '
/^[[:space:]]*<familyset([[:space:]>])/ { roots++ }
/^[[:space:]]*<\/familyset>[[:space:]]*$/ {
  closes++
  print "    <!-- CHU_NOM_FALLBACK_BEGIN -->"
  print "    <family><font weight=\"400\" style=\"normal\">NomNaTong-Regular.ttf</font></family>"
  print "    <family><font weight=\"400\" style=\"normal\">PlangothicP1-Regular.ttf</font></family>"
  print "    <family><font weight=\"400\" style=\"normal\">PlangothicP2-Regular.ttf</font></family>"
  print "    <!-- CHU_NOM_FALLBACK_END -->"
}
{print}
END {if (roots != 1 || closes != 1) exit 1}
' "$src" > "$tmp"
mv "$tmp" "$dst"
