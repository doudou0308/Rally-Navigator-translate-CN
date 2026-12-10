<#
.SYNOPSIS
    将本项目生成的中文语言文件部署到 Rally Navigator 的立陶宛语目录。
.PARAMETER RallyPath
    Rally Navigator 安装目录。
.PARAMETER Force
    跳过软件正在运行时的确认，不会覆盖已有备份。
#>
[CmdletBinding()]
param(
    [string]$RallyPath = 'C:\Program Files\Rally Navigator',
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
try {
    $source = (Get-Item -LiteralPath (Join-Path $PSScriptRoot 'resources/locales/zh-Hans-CN/translation.json')).FullName
    $folder = Get-Item -LiteralPath (Join-Path $RallyPath 'resources/locales/lt')
    if (-not $folder.PSIsContainer) { throw '找不到立陶宛语目录。' }
    $target = Join-Path $folder.FullName 'translation.json'
    $backup = "$target.lt.bak"

    if (-not $Force -and (Get-Process -Name 'Rally Navigator' -ErrorAction SilentlyContinue)) {
        if ((Read-Host 'Rally Navigator 正在运行，仍要继续吗？(y/N)') -ne 'y') {
            Write-Host '已取消，未修改语言文件。'
            exit 0
        }
    }

    $stage = Join-Path $folder.FullName ([guid]::NewGuid().ToString('N') + '.tmp')
    $backupStage = "$stage.bak"
    try {
        [IO.File]::Copy($source, $stage)
        if ([IO.File]::Exists($target)) {
            if (-not [IO.File]::Exists($backup)) {
                # Move without overwrite, so a failed backup never replaces the original.
                [IO.File]::Copy($target, $backupStage)
                [IO.File]::Move($backupStage, $backup)
            }
            [IO.File]::Replace($stage, $target, [System.Management.Automation.Language.NullString]::Value)
        } else {
            [IO.File]::Move($stage, $target)
        }
    } finally {
        [IO.File]::Delete($stage)
        [IO.File]::Delete($backupStage)
    }
    Write-Host "[部署] 中文翻译已部署到 $target"
    Write-Host '在 System and Menu Language 中选择 Lietuviškai（立陶宛语）。'
} catch {
    [Console]::Error.WriteLine("[错误] $($_.Exception.Message)")
    exit 1
}
