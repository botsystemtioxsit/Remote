# Убирает Phonecast: программу и ярлык. Настройки (%APPDATA%\Phonecast) остаются.
$ErrorActionPreference = 'Stop'
$dest = if ($env:PHONECAST_INSTALL_DIR) { $env:PHONECAST_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'Programs\Phonecast' }
$menu = if ($env:PHONECAST_MENU_DIR) { $env:PHONECAST_MENU_DIR } else { Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs' }
Get-Process -Name Phonecast -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $menu 'Phonecast.lnk')
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
Write-Host 'Phonecast удалён.'
