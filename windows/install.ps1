# Устанавливает Phonecast для текущего пользователя (права администратора не нужны):
# копирует программу в %LOCALAPPDATA%\Programs\Phonecast и добавляет ярлык в меню «Пуск».
# Для проверок можно подменить папки: PHONECAST_INSTALL_DIR, PHONECAST_MENU_DIR.
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
if (-not (Test-Path (Join-Path $src 'Phonecast.exe'))) {
    throw 'Рядом с install.ps1 нет Phonecast.exe — распакуйте архив целиком.'
}
$dest = if ($env:PHONECAST_INSTALL_DIR) { $env:PHONECAST_INSTALL_DIR } else { Join-Path $env:LOCALAPPDATA 'Programs\Phonecast' }
$menu = if ($env:PHONECAST_MENU_DIR) { $env:PHONECAST_MENU_DIR } else { Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs' }

Get-Process -Name Phonecast -ErrorAction SilentlyContinue |
    Where-Object { $_.Path -like "$dest*" } | Stop-Process -Force -ErrorAction SilentlyContinue
if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Force (Join-Path $src '*') $dest
Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $dest 'install.ps1'), (Join-Path $dest 'Установить.cmd')
Copy-Item -Force (Join-Path $src 'uninstall.ps1') $dest -ErrorAction SilentlyContinue

New-Item -ItemType Directory -Force -Path $menu | Out-Null
$shell = New-Object -ComObject WScript.Shell
$lnk = $shell.CreateShortcut((Join-Path $menu 'Phonecast.lnk'))
$lnk.TargetPath = Join-Path $dest 'Phonecast.exe'
$lnk.WorkingDirectory = $dest
$lnk.Description = 'Экран телефона на компьютере: управление мышью и клавиатурой, игры'
$lnk.Save()
Write-Host "Готово. Phonecast установлен в $dest и добавлен в меню «Пуск»."
