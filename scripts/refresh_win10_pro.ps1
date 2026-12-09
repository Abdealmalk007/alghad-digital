$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$target = Join-Path $root 'assets/win10-pro-links.json'
$tool = Join-Path ([IO.Path]::GetTempPath()) ('fido-'+[guid]::NewGuid()+'.ps1')
try {
  Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/pbatard/Fido/266084e3765ab8bf96767bd55c51b0ee70934551/Fido.ps1' -OutFile $tool -TimeoutSec 30
  if ((Get-FileHash $tool -Algorithm SHA256).Hash -ne '89A26B4A8BE2721E610BA3F563EC44024E6CF7975938EE5B61D624D2BFBF4643') { throw 'Fido hash mismatch' }
  $data = Get-Content $target -Raw | ConvertFrom-Json
  $count=0
  foreach ($lang in @('ar','en')) {
    $name=if($lang -eq 'ar'){'Arabic'}else{'English'}
    try {
      $url=(& powershell.exe -NoProfile -File $tool -Win 'Windows 10' -Rel '22H2' -Ed 'Pro' -Lang $name -Arch 'x64' -GetUrl | Where-Object {$_ -match '^https://software\.download\.prss\.microsoft\.com/'} | Select-Object -Last 1)
      if (!$url) {throw 'No official URL'}
      $u=[uri]$url
      if ($u.Host -ne 'software.download.prss.microsoft.com' -or $u.Scheme -ne 'https' -or $u.AbsolutePath -ne "/dbazure/Win10_22H2_${name}_x64v1.iso") {throw 'Unexpected URL'}
      $expiry=[regex]::Match($u.Query,'[?&]P1=(\d+)').Groups[1].Value
      if (!$expiry -or [long]$expiry -lt [DateTimeOffset]::UtcNow.AddHours(6).ToUnixTimeSeconds()) {throw 'Insufficient validity'}
      $h=Invoke-WebRequest -Uri $url -Method Head -UseBasicParsing -TimeoutSec 30
      $bytes=[long]($h.Headers['Content-Length'] | Select-Object -First 1)
      if ($h.StatusCode -ne 200 -or $bytes -lt 4000000000 -or [string]$h.Headers['Content-Disposition'] -notmatch 'attachment.*\.iso') {throw 'Not a verified ISO'}
      $data.$lang=[pscustomobject]@{url=$url;bytes=$bytes}
      $count++
      Write-Output "$lang verified HTTP 200 ($bytes bytes)"
    } catch { Write-Warning "$lang refresh failed: $($_.Exception.Message)" }
  }
  if (!$count) {throw 'No newly verified links; previous data retained'}
  [IO.File]::WriteAllText($target,($data|ConvertTo-Json -Depth 4)+"`n",[Text.UTF8Encoding]::new($false))
} finally { if(Test-Path $tool){Remove-Item -LiteralPath $tool -Force} }
