# 本机 <-> 远端 同步（Track2）
#
#   powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 check
#   powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 push    # 代码 -> 远端 ~/track2
#   powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 pull    # results/docs/runs -> 本机
#
# 为什么不用 `tar | ssh tar`：本机是 Windows PowerShell 5.1，原生命令之间的二进制管道会被
# 解码成字符串，tar.gz 必然损坏。所以走 "本地打包 -> scp 文件 -> 远端解包"。

param(
    [Parameter(Position = 0)]
    [ValidateSet('push', 'pull', 'check')]
    [string]$Action = 'push',

    [string]$SshHost = '10.16.51.141',
    [string]$RemoteRoot = 'track2',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$LocalRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Parent = Split-Path -Parent $LocalRoot
$Name = Split-Path -Leaf $LocalRoot
$Tmp = Join-Path $env:TEMP ("track2-sync-{0}.tar.gz" -f $PID)

function Invoke-Step([string]$desc, [scriptblock]$block) {
    Write-Host "==> $desc" -ForegroundColor Cyan
    if ($DryRun) { Write-Host '    (dry run)' -ForegroundColor DarkGray; return }
    & $block
}

switch ($Action) {
    'check' {
        Invoke-Step 'ssh reachability' { ssh -o BatchMode=yes -o ConnectTimeout=8 $SshHost 'echo REMOTE_OK; hostname; ls -d ~/' + $RemoteRoot + ' 2>/dev/null || echo "(remote copy missing)"' }
    }
    'push' {
        Invoke-Step "tar -> $Tmp" {
            & tar -C $Parent -czf $Tmp `
                --exclude "$Name/predictions" --exclude "$Name/results" `
                --exclude "$Name/runs" --exclude "$Name/.cache" `
                --exclude "$Name/data/7scenes" --exclude "$Name/data/dtu" `
                --exclude "$Name/data/tum_rgbd" --exclude "$Name/data/kitti_odom" `
                --exclude "$Name/data/sintel" --exclude "__pycache__" `
                $Name
            if ($LASTEXITCODE -ne 0) { throw "tar failed" }
        }
        Invoke-Step 'scp up' {
            scp $Tmp "${SshHost}:/tmp/track2-push.tar.gz"
            if ($LASTEXITCODE -ne 0) { throw "scp failed" }
        }
        Invoke-Step 'remote extract' {
            ssh $SshHost "mkdir -p ~/$RemoteRoot && tar -xzf /tmp/track2-push.tar.gz -C ~/$RemoteRoot --strip-components=1 && rm -f /tmp/track2-push.tar.gz && find ~/$RemoteRoot -name '*.sh' -exec chmod +x {} + && echo EXTRACT_OK"
            if ($LASTEXITCODE -ne 0) { throw "remote extract failed" }
        }
        Invoke-Step 'cleanup' { Remove-Item -Force $Tmp -ErrorAction SilentlyContinue }
    }
    'pull' {
        Invoke-Step 'remote pack results/docs/runs' {
            ssh $SshHost "cd ~/$RemoteRoot 2>/dev/null && tar -czf /tmp/track2-pull.tar.gz $(if($true){'results docs runs scripts'}) 2>/dev/null; ls -l /tmp/track2-pull.tar.gz"
        }
        Invoke-Step 'scp down' {
            scp "${SshHost}:/tmp/track2-pull.tar.gz" $Tmp
            if ($LASTEXITCODE -ne 0) { throw "scp failed" }
        }
        Invoke-Step 'local extract' {
            & tar -xzf $Tmp -C $LocalRoot
            if ($LASTEXITCODE -ne 0) { throw "tar failed" }
        }
        Invoke-Step 'cleanup' {
            Remove-Item -Force $Tmp -ErrorAction SilentlyContinue
            ssh $SshHost 'rm -f /tmp/track2-pull.tar.gz'
        }
    }
}

Write-Host "done: $Action" -ForegroundColor Green