# Chữ Nôm — Android font fallback

Experimental Magisk module for Android 15/16 (and compatible older Android builds). Adds Nôm Na Tống and Plangothic P1/P2 as separate, unnamed fallback families at the end of the existing system font chain. Does not replace Roboto, Noto, emoji or existing CJK fonts.

## Install

Download the module ZIP from a successful GitHub Actions build, extract the outer Actions artifact ZIP, then select the inner module ZIP using Magisk > Modules > Install from storage. Reboot. This is an alpha: verify normal UI text, Chinese, emoji, and the samples below. Keep a recovery path available before rebooting.

Do not combine with another module that overlays the system font XML. Disable this module and reboot before a ROM upgrade or module reinstall; reinstall afterward against the new stock configuration. No direct writes to the system partition. If needed, disable the module in Magisk or use root shell `touch /data/adb/modules/chu_nom_fallback/disable` and reboot.

## Test

𡨸 喃 𠊛 𡗶 𠬠 𠃩 𱺵 茹 水 國 學
碎𱺵𠊛低，空沛𱺵魔。

Test in Firefox, a native Android app and the intended reading app. Apps using their own fonts may not use system fallback. This module does not add a keyboard.

## Upstream fonts

- [Nôm Na Tống](https://github.com/nomfoundation/font), MIT, release v5.20.
- [Plangothic](https://github.com/Fitzgerald-Porthmouth-Koenigsegg/Plangothic_Project), SIL OFL 1.1, release V2.9.5795.
- [Android font configuration](https://source.android.com/docs/core/fonts/custom-font-fallback).
- [Magisk developer guide](https://topjohnwu.github.io/Magisk/guides.html).

Build includes upstream license notices; fonts are not modified. Device compatibility remains unverified until a real installation and reboot.
