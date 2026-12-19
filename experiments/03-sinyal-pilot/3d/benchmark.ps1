param(
    [string]$BlenderPath = '.\blender-4.3.2-windows-x64\blender.exe',
    [string]$OutputDirectory = '.\renders\pilot-3d',
    [int]$Samples = 64,
    [switch]$Extended
)
$ErrorActionPreference = 'Stop'
$blender = (Resolve-Path $BlenderPath).Path
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
New-Item -ItemType Directory -Path $output | Out-Null
$source = Join-Path $PSScriptRoot 'pilot.py'
$stdout = Join-Path $output 'render.log'
$stderr = Join-Path $output 'error.log'
$arguments = "-b --python-exit-code 1 --python `"$source`" -- --output `"$output`" --width 1920 --height 1080 --samples $Samples"
if ($Extended) { $arguments += " --extended" }
$expected = if ($Extended) { 480 } else { 192 }
$timer = [Diagnostics.Stopwatch]::StartNew()
$process = Start-Process -FilePath $blender -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
$null = $process.Handle
$peakRAM = 0
$peakVRAM = $null
$nvidia = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
while (-not $process.HasExited) {
    $process.Refresh()
    try { $peakRAM = [math]::Max($peakRAM, $process.PeakWorkingSet64 / 1MB) } catch [InvalidOperationException] {}
    if ($nvidia) {
        foreach ($memory in (& $nvidia.Source --query-gpu=memory.used --format=csv,noheader,nounits)) {
            if ($memory -match '^\s*\d+\s*$') { $peakVRAM = [math]::Max([int]$peakVRAM, [int]$memory) }
        }
    }
    Start-Sleep -Milliseconds 500
}
$process.WaitForExit()
$timer.Stop()
$frames = @(Get-ChildItem $output -Filter 'frame-*.png')
$result = [pscustomobject]@{
    Engine='Blender EEVEE Pilot'; Width=1920; Height=1080; Samples=$Samples; FPS=24
    WallSeconds=[math]::Round($timer.Elapsed.TotalSeconds,2); ProcessPeakRAMMiB=[math]::Round($peakRAM)
    SampledBoardPeakVRAMMiB=$peakVRAM; Frames=$frames.Count
    FrameBytes=($frames | Measure-Object Length -Sum).Sum; ExitCode=$process.ExitCode
}
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $output 'benchmark.json') -Encoding utf8
$result
if ($result.ExitCode -ne 0 -or $frames.Count -ne $expected) { throw "Incomplete $expected-frame pilot" }
