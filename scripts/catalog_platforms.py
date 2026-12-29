"""Explicit audited platform membership and transparent editorial ordering."""
PLATFORMS={
'windows': '7zip audacity bitwarden bleachbit bruno capframex concat crystaldiskinfo devtoys dmde everything ffmpeg fileconverter filezilla fdm fancontrol freefilesync ghidra gimp handbrake heroic imhex irfanview kdeconnect kdenlive keepassxc libreoffice llamacpp lmstudio localsend losslesscut markitdown moonlight afterburner obs ollama openwebui openrgb paintnet playnite powertoys presentmon rtss rufus rustdesk scrcpy sharex sniffnet specialk stirlingpdf sumatrapdf sunshine syncthing uptimekuma ventoy vlc vscodium wireshark',
'linux':'mxlinux kubuntu linuxlite elementary ubuntubudgie 7zip arch audacity bazzite bitwarden bleachbit bottles bruno btop debian devtoys distrobox fedora ffmpeg filezilla fdm flatpak freefilesync ghidra gimp gnomeboxes gparted handbrake heroic homebrew imhex kali kdeconnect kdenlive keepassxc libreoffice mint llamacpp lmstudio localsend losslesscut lubuntu lutris mangohud markitdown moonlight obs ollama openwebui openrgb opensuse parrot popos protonupqt rustdesk scrcpy sniffnet stirlingpdf sunshine syncthing timeshift ubuntu uptimekuma ventoy vlc vscodium wine wireshark zorin',
'android':'adaway appmanager aurora bitwarden breezyweather droidify fdm fdroid heliboard kdeconnect localsend moonlight newpipe obtainium rustdesk seal smartautoclicker termux vlc',
'macos':'7zip audacity bitwarden bruno btop devtoys ffmpeg filezilla fdm freefilesync ghidra gimp handbrake heroic homebrew iina imhex kdeconnect kdenlive keepassxc libreoffice llamacpp lmstudio localsend losslesscut markitdown moonlight obs ollama openwebui openrgb rectangle rustdesk scrcpy sniffnet stirlingpdf sunshine syncthing uptimekuma vlc vscodium wine wireshark'
}
# Explicit platform support means native desktop, CLI, or documented self-hosted runtime.
# Never use Android membership just because a PC utility controls a phone.
# Ventoy Linux refers to its host installation tool; 7-Zip Linux/macOS refers to CLI.
FEATURED={
'windows':'vlc 7zip libreoffice gimp obs powertoys rufus audacity everything handbrake sumatrapdf sharex ffmpeg paintnet crystaldiskinfo localsend ollama scrcpy filezilla keepassxc',
'linux':'ubuntu mint mxlinux debian fedora zorin kubuntu elementary ubuntubudgie linuxlite arch opensuse popos kali lubuntu bazzite parrot vlc libreoffice gimp ffmpeg obs audacity flatpak wine gparted kdenlive ollama timeshift',
'android':'fdroid newpipe termux vlc localsend bitwarden obtainium aurora seal adaway droidify heliboard kdeconnect moonlight rustdesk appmanager breezyweather smartautoclicker',
'macos':'homebrew vlc libreoffice gimp obs iina rectangle audacity handbrake ollama ffmpeg localsend',
'gaming':'afterburner rtss obs playnite heroic sunshine moonlight mangohud lutris openrgb fancontrol presentmon capframex bottles protonupqt specialk bazzite',
'ai':'ollama llamacpp lmstudio openwebui markitdown',
'security':'bitwarden keepassxc wireshark adaway ghidra kali parrot rustdesk sniffnet appmanager syncthing bleachbit',
'developers':'vscodium github ghidra scrcpy bruno devtoys imhex ollama ffmpeg homebrew flatpak termux'
}
def enrich(items):
 from pathlib import Path
 import json
 snapshots=json.loads((Path(__file__).resolve().parents[1]/"assets/software-hub/legacy-github.json").read_text(encoding="utf8"))
 ids={d['id'] for d in items}
 assert all(set(v.split())<=ids for v in PLATFORMS.values())
 for d in items:
  old=d['sections']
  # Keep audited overrides for existing entries; new verified entries declare
  # their platforms in the manifest instead of silently losing membership.
  audited=any(d['id'] in v.split() for v in PLATFORMS.values())
  d['platforms']=[p for p,v in PLATFORMS.items() if d['id'] in v.split()] if audited else [p for p in old if p in PLATFORMS]
  d['sections']=d['platforms']+[s for s in old if s not in PLATFORMS]
  if d['id'] in snapshots:
   d.update(snapshots[d['id']])
   if 'github' not in d['sections']:d['sections'].append('github')
  if d['id']=='fdm':
   d['url']='https://www.freedownloadmanager.org/download.htm'
   d['distribution_note_ar']='يتوفر على Android؛ راجع قنوات التنزيل الرسمية ولا تفترض أنه حصري خارج المتجر.'
   d['distribution_note_en']='Android is supported; see official download channels, not necessarily outside Play.'
  if d['id']=='7zip':
   d['description_ar']+=' إصدار Linux وmacOS يعمل عبر سطر الأوامر.'
   d['description_en']+=' Linux and macOS editions use the command line.'
  if d['id'] in ('markitdown','openwebui','stirlingpdf','uptimekuma','llamacpp'):
   d['description_ar']+=' قد يتطلب Python أو حاوية أو بيئة تشغيل مناسبة بحسب النظام.'
   d['description_en']+=' May require Python, containers, or a compatible runtime depending on platform.'
  if d['id']=='ventoy':
   d['description_ar']+=' أداة إنشاء USB متاحة على Windows وLinux.'
   d['description_en']+=' USB creation utility available on Windows and Linux.'
  if d['id']=='scrcpy':
   d['description_ar']+=' يُشغّل على الكمبيوتر وليس تطبيق Android مستقلًا.'
   d['description_en']+=' Runs on the computer, not as a standalone Android app.'
  if d['id']=='kdeconnect':
   d['description_ar']+=' تتفاوت حالة الدعم والميزات بين الأنظمة.'
   d['description_en']+=' Support status and features vary across platforms.'
 return items
def ranked(items,section):
 order=FEATURED.get(section,'').split()
 positions={k:i for i,k in enumerate(order)}
 def key(d):
  if section=='github':return (0 if d.get('stars') is not None else 1,-(d.get('stars') or 0),d['name'].casefold())
  return (positions.get(d['id'],999),-(d.get('stars') or 0),d['name'].casefold())
 return sorted(items,key=key)
