# Official Windows utility logos — provenance and usage

The Windows utilities directory displays the programs' **original publisher branding**, not generated substitutes. These marks identify third-party products only; **ALGHAD DIGITAL / ProTech does not claim ownership, endorsement, or affiliation**.

Each logo's original HTTPS source, original pixel dimensions, normalized PNG checksum (SHA-256), and source asset are recorded in [`assets/tools/vendor/SOURCES.json`](../assets/tools/vendor/SOURCES.json).

| Program | Publisher logo source |
| --- | --- |
| Everything | [voidtools original icon pack](https://www.voidtools.com/Everything-Icons.zip), `voidtools-15-Everything-1.5.ico` |
| Ventoy | [Ventoy upstream GitHub icon](https://github.com/ventoy/Ventoy/blob/master/ICON/logo_512.png) |
| Rufus | [rufus.ie icon](https://rufus.ie/pics/rufus-256.png) |
| IrfanView | [IrfanView official site graphic](https://www.irfanview.com/images/logo-download.png) |
| File Converter | [File Converter publisher app icon](https://file-converter.io/images/application-icon.png) |
| VLC | [VideoLAN original icon](https://images.videolan.org/images/VLC-IconSmall.png) |
| Free Download Manager | [FDM original favicon](https://www.freedownloadmanager.org/favicon.ico) |
| Microsoft PowerToys | [Microsoft PowerToys official GitHub PNG](https://github.com/microsoft/PowerToys/tree/main/doc/images/icons/PowerToys%20icon/PNG) |
| Concat | [Official upstream application icon](https://raw.githubusercontent.com/jub0t/Concat/076c97763e7cf2101e58653ad4831d45dfcc8d29/assets/icons/concat_logo_256.png) |
| 7-Zip | [Publisher artwork](https://raw.githubusercontent.com/ip7z/7zip/d3296e39e1f1f92c7b41c0c3848e65640428d42d/CPP/7zip/UI/FileManager/7zipLogo.ico) |
| LibreOffice | [Publisher artwork](https://raw.githubusercontent.com/LibreOffice/core/master/sysui/desktop/icons/hicolor/256x256/apps/main.png) |
| SumatraPDF | [Publisher artwork](https://raw.githubusercontent.com/sumatrapdfreader/sumatrapdf/a771059537f93b8a89755aa96dabd3980c04b5c2/src/ng/linux/icons/sumatrapdf-256.png) |
| OBS Studio | [Publisher artwork](https://raw.githubusercontent.com/obsproject/obs-studio/6b658101861d406e6e5c0e2d3c99fa094a0bfde4/frontend/cmake/linux/icons/obs-logo-256.png) |
| HandBrake | [Publisher artwork](https://raw.githubusercontent.com/HandBrake/HandBrake/5d8bb3846d375976e92d729785a809d1d88a6fde/gtk/icons/256x256/apps/fr.handbrake.ghb.png) |
| LosslessCut | [Publisher artwork](https://raw.githubusercontent.com/mifi/lossless-cut/a30b05393768002f52a14b02fa8da374471c25a0/website/public/favicon.ico) |
| Audacity | [Publisher artwork](https://raw.githubusercontent.com/audacity/audacity/dfe592804d5effb02d34e099caf8eec609947f88/au3/win/audacity.ico) |
| GIMP | [Publisher artwork](https://www.gimp.org/images/frontpage/wilber-big.png) |
| Paint.NET | [Publisher artwork](https://paint.net/apple-touch-icon.png) |
| ShareX | [Publisher artwork](https://raw.githubusercontent.com/ShareX/ShareX/9a806cad31da045b8d474f406a2ddc20280a86df/ShareX.HelpersLib/Resources/ShareX_Icon.ico) |
| LocalSend | [Publisher artwork](https://raw.githubusercontent.com/localsend/localsend/44f48f18a5503c43873570ff489d27ff1983e198/app/assets/img/logo-256.png) |
| FreeFileSync | [Publisher artwork](https://freefilesync.org/images/FreeFileSync.png) |
| CrystalDiskInfo | [Publisher artwork](https://raw.githubusercontent.com/hiyohiyo/CrystalDiskInfo/cabe686f0b09a8d0a777a24b410c0041630010ad/resA/DiskInfo.ico) |
| KeePassXC | [Publisher artwork](https://raw.githubusercontent.com/keepassxreboot/keepassxc/e9dc281454a12b0296f173035d9c1b8af25520c8/share/icons/application/256x256/apps/keepassxc.png) |
| BleachBit | [Publisher artwork](https://raw.githubusercontent.com/bleachbit/bleachbit/f342498d5876b4d1c2340951d9bf3694834fbe21/windows/bleachbit.ico) |

The vendor images are stored in `assets/tools/vendor` and embedded in local self-contained `assets/tools/{id}.svg` cards. **No external images or ad/analytics endpoints are contacted to render these logos.** `python scripts/build_real_tool_art.py` regenerates and verifies covers offline. `python scripts/generate_tool_art.py` delegates to the same verified builder, preserving compatibility. The site does not redistribute vendor installers; existing official download-site links remain unchanged.

The images are not licensed as ALGHAD DIGITAL assets. Brand owners retain their rights. Keep provenance visible to maintainers; do not imply any partnership. If a publisher requires removal or replacement, update that single product only after verifying a compliant replacement.

QA: `node tests/vendor-icons-test.cjs` validates each embedded image byte-for-byte against the local publisher-logo PNG and its SHA-256 record.

LosslessCut icon credit: Dimi Kazak, Flaticon, CC BY 3.0 (see [upstream README](https://github.com/mifi/lossless-cut#credits)). PNGs are normalized from the original publisher artwork; source and normalized checksums are recorded.
