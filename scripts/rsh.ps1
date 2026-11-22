# 在远端跑一段 shell 的可靠方式（Windows PowerShell 5.1 专用）
#
# 为什么需要它：PS 5.1 往原生命令的 stdin 写入时会把 \n 翻成 \r\n，所以
#   `$script | ssh host "bash -s"`
# 会带进 CR，症状是 `tail: '/path/log'\r: 没有那个文件或目录`、`head\r: 未找到命令`、
# 以及 `python -m track2.selftest` 变成 `No module named track2.selftest`。
# 正确做法：把脚本写成 LF 文件 -> scp -> `ssh bash file`。本脚本封装这三步。
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\rsh.ps1 -Script "cd ~/track2 && ls -l"
#   powershell -ExecutionPolicy Bypass -File .\scripts\rsh.ps1 -File .\scripts\remote\env_check.sh
#   "多行脚本`n第二行" | powershell -ExecutionPolicy Bypass -File .\scripts\rsh.ps1

param(
    [Parameter(Position = 0, ValueFromPipeline = $true)]
    [string]$Script,

    [string]$File,
    [string]$SshHost = '10.16.51.141',
    [string]$RemotePath = '/tmp/dsh-rsh.sh',
    [switch]$Keep
)

$ErrorActionPreference = 'Stop'

if ($File) {
    $body = [IO.File]::ReadAllText((Resolve-Path $File))
} elseif ($Script) {
    $body = $Script
} else {
    $body = [Console]::In.ReadToEnd()
}

$body = ($body -replace "`r`n", "`n") -replace "`r", "`n"
if (-not $body.EndsWith("`n")) { $body += "`n" }

$tmp = Join-Path $env:TEMP ("dsh-rsh-{0}.sh" -f $PID)
[IO.File]::WriteAllText($tmp, $body, (New-Object System.Text.UTF8Encoding($false)))

scp -q $tmp "${SshHost}:$RemotePath"
if ($LASTEXITCODE -ne 0) { throw "scp failed" }

$remote = if ($Keep) { 'bash {0}' -f $RemotePath } else { 'bash {0}; rc=$?; rm -f {0}; exit $rc' -f $RemotePath }
ssh $SshHost $remote
$code = $LASTEXITCODE
Remove-Item -Force $tmp -ErrorAction SilentlyContinue
exit $code