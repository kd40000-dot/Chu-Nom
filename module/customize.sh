# Sourced by Magisk during installation.
[ "$BOOTMODE" = true ] || abort "! Install from the running Android system."
[ "${API:-0}" -ge 29 ] || abort "! Android 10 or newer required."
for dir in /data/adb/modules/* /data/adb/modules_update/*; do
  [ -d "$dir" ] || continue
  [ "${dir##*/}" = chu_nom_fallback ] && continue
  [ -e "$dir/disable" ] && continue
  [ -e "$dir/remove" ] && continue
  for cfg in fonts.xml font_fallback.xml; do
    [ ! -e "$dir/system/etc/$cfg" ] || abort "! Another active font module: ${dir##*/}"
  done
done
mkdir -p "$MODPATH/system/etc" || abort "! Cannot create overlay"
count=0
for cfg in fonts.xml font_fallback.xml; do
  src="/system/etc/$cfg"
  [ -f "$src" ] || continue
  grep -q 'CHU_NOM_FALLBACK_BEGIN' "$src" && abort "! Disable previous Chu Nom module and reboot first."
  sh "$MODPATH/patch-fonts.sh" "$src" "$MODPATH/system/etc/$cfg" || abort "! Cannot safely patch $cfg"
  count=$((count+1))
  ui_print "- Extended $cfg"
done
[ "$count" -gt 0 ] || abort "! No supported font configuration found."
for font in NomNaTong-Regular.ttf PlangothicP1-Regular.ttf PlangothicP2-Regular.ttf; do
  [ -s "$MODPATH/system/fonts/$font" ] || abort "! Missing font: $font"
  [ ! -e "/system/fonts/$font" ] || abort "! Existing font file: $font"
done
set_perm_recursive "$MODPATH/system" 0 0 0755 0644
rm -f "$MODPATH/patch-fonts.sh"
ui_print "- Reboot to apply fallback. No stock font replaced."
