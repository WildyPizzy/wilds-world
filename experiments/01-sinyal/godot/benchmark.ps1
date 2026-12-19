param(
    [Parameter(Mandatory=$true)][string]$GodotPath,
    [Parameter(Mandatory=$true)][string]$ScenePath,
    [Parameter(Mandatory=$true)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
$GodotPath = (Resolve-Path $GodotPath).Path
$ScenePath = (Resolve-Path $ScenePath).Path
$OutputDirectory = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if (Test-Path $OutputDirectory) { throw 'Choose a new output directory for each benchmark.' }
New-Item -ItemType Directory $OutputDirectory | Out-Null
$arguments = '--path "{0}" --script capture.gd --audio-driver Dummy --disable-vsync -- "{1}" "{2}"' -f $PSScriptRoot, $ScenePath, $OutputDirectory
$timer = [Diagnostics.Stopwatch]::StartNew()
$process = Start-Process -FilePath $GodotPath -ArgumentList $arguments -PassThru -WindowStyle Hidden -RedirectStandardOutput "$OutputDirectory\capture.log" -RedirectStandardError "$OutputDirectory\capture-error.log"
$null = $process.Handle
$peakRAM = 0
$peakVRAM = $null
$gpuTool = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
$launcherName = [IO.Path]::GetFileNameWithoutExtension($GodotPath)
$workerName = $launcherName -replace '_console$', ''
while (-not $process.HasExited) {
    $process.Refresh()
    try { $peakRAM = [math]::Max($peakRAM, $process.PeakWorkingSet64) } catch [InvalidOperationException] {}
    # The official Windows console launcher delegates to a separate engine process.
    if ($workerName -ne $launcherName) {
        Get-Process $workerName -ErrorAction SilentlyContinue | ForEach-Object {
            try { $peakRAM = [math]::Max($peakRAM, $_.PeakWorkingSet64) } catch [InvalidOperationException] {}
        }
    }
    if ($gpuTool) {
        $sample = & $gpuTool.Source --query-gpu=memory.used --format=csv,noheader,nounits
        foreach ($memory in $sample) {
            if ($memory -match '^\s*\d+\s*$') { $peakVRAM = [math]::Max([int]$peakVRAM, [int]$memory) }
        }
    }
    Start-Sleep -Milliseconds 250
}
$process.WaitForExit()
$timer.Stop()
$result = [ordered]@{
    Engine = 'Godot Forward+'
    WallSeconds = [math]::Round($timer.Elapsed.TotalSeconds, 2)
    ProcessPeakRAMMiB = [math]::Round($peakRAM / 1MB)
    SampledBoardPeakVRAMMiB = $peakVRAM
    Frames = @(Get-ChildItem $OutputDirectory -Filter 'frame-*.png').Count
    ExitCode = $process.ExitCode
}
$result | ConvertTo-Json | Set-Content "$OutputDirectory\benchmark.json" -Encoding UTF8
$result
if ($result.ExitCode -ne 0 -or $result.Frames -ne 72) { throw 'Godot comparison capture incomplete.' }
