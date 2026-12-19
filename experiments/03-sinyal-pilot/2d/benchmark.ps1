param(
    [string]$NodePath = '.\cache\three\node-v22.16.0-win-x64\node.exe',
    [string]$OutputDirectory = '.\renders\pilot-2d'
)
$ErrorActionPreference = 'Stop'
$node = (Resolve-Path $NodePath).Path
$output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if (Test-Path -LiteralPath $output) { throw 'Choose a fresh output directory.' }
New-Item -ItemType Directory -Path $output | Out-Null
$timer = [Diagnostics.Stopwatch]::StartNew()
$batches = @()
# Use independent browser profiles to keep large PNG transfers bounded.
foreach ($range in @(@(1, 96), @(97, 192))) {
    $folder = Join-Path $output ('batch-' + $range[0])
    & $node (Join-Path $PSScriptRoot 'benchmark.mjs') $folder $range[0] $range[1]
    if ($LASTEXITCODE -ne 0) { throw "Capture failed for frames $($range[0])-$($range[1])." }
    $batches += Get-Content (Join-Path $folder 'benchmark.json') -Raw | ConvertFrom-Json
    foreach ($frame in Get-ChildItem -LiteralPath $folder -Filter 'frame-*.png' -File) {
        Move-Item -LiteralPath $frame.FullName -Destination (Join-Path $output $frame.Name)
    }
}
$timer.Stop()
$frames = @(Get-ChildItem -LiteralPath $output -Filter 'frame-*.png' -File)
$expected = @(1..192 | ForEach-Object { 'frame-{0:D4}.png' -f $_ })
if ($frames.Count -ne 192 -or @(Compare-Object $expected $frames.Name).Count -ne 0) { throw 'Incomplete capture.' }
$result = [ordered]@{
    Engine = 'Canvas 2D pilot'; Width = 1920; Height = 1080; FPS = 24
    WallSeconds = [math]::Round($timer.Elapsed.TotalSeconds, 2)
    FrameLoopSeconds = [math]::Round(($batches | Measure-Object frameLoopSeconds -Sum).Sum, 3)
    SampledBrowserTreePeakRAMMiB = ($batches | Measure-Object SampledBrowserTreePeakRAMMiB -Maximum).Maximum
    SampledBoardPeakVRAMMiB = ($batches | Measure-Object SampledBoardPeakVRAMMiB -Maximum).Maximum
    Frames = $frames.Count; FrameBytes = ($frames | Measure-Object Length -Sum).Sum; Batches = $batches; ExitCode = 0
}
$result | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $output 'benchmark.json') -Encoding UTF8
$result
