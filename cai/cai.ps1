# Tep khoi dong, CHI chu ASCII, KHONG co BOM (de lenh "irm ... | iex" khong bi dong do dau tep).
# Viec duy nhat: tai cai-chinh.ps1 (tieng Viet, co BOM) ve thanh TEP trong thu muc tam roi chay nhu tep that.
# Lenh khach dan:
#   powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai.ps1 | iex"
# Bien XUONG_NGUON (thu muc ma co san, dung khi thu): lay cai-chinh.ps1 tu do, khong tai mang.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$XuongTam = Join-Path ([IO.Path]::GetTempPath()) ('xuong_cai_' + [guid]::NewGuid().ToString('N'))
$XuongTep = Join-Path $XuongTam 'cai-chinh.ps1'
try {
    New-Item -ItemType Directory -Force -Path $XuongTam | Out-Null
    if ($env:XUONG_NGUON) {
        Copy-Item -LiteralPath (Join-Path $env:XUONG_NGUON 'cai\cai-chinh.ps1') -Destination $XuongTep
    } else {
        Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/ductuenam/xuong-video-ai/main/cai/cai-chinh.ps1' -OutFile $XuongTep
    }
} catch {
    Write-Host ""
    Write-Host ("DUNG: khong tai duoc bo cai (kiem tra mang roi dan lai cau lenh): " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}

$XuongPs = (Get-Process -Id $PID).Path
& $XuongPs -NoProfile -ExecutionPolicy Bypass -File $XuongTep
$XuongMa = $LASTEXITCODE
Remove-Item -Recurse -Force $XuongTam -ErrorAction SilentlyContinue
exit $XuongMa
