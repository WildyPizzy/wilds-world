[CmdletBinding()]
param(
    [string] $BlenderPath,
    [switch] $Render,
    [ValidateRange(1, 16384)] [int] $Width = 480,
    [ValidateRange(1, 16384)] [int] $Height = 270,
    [ValidateRange(1, 4096)] [int] $Samples = 8
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor
$installedMemory = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory
[pscustomobject]@{
    OS = $os.Caption
    Build = $os.BuildNumber
    CPU = $cpu.Name
    CPUCores = $cpu.NumberOfCores
    RAMGiB = [math]::Round($installedMemory / 1GB, 2)
    AvailableRAMGiB = [math]::Round(($os.FreePhysicalMemory * 1KB) / 1GB, 2)
} | Format-List
Get-CimInstance Win32_LogicalDisk -Filter 'DriveType = 3' |
    Select-Object DeviceID, @{Name='FreeGiB'; Expression={[math]::Round($_.FreeSpace / 1GB, 1)}}
Get-PhysicalDisk | Select-Object MediaType, BusType, @{Name='SizeGiB'; Expression={[math]::Round($_.Size / 1GB)}}
Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion

$nvidia = Get-Command 'nvidia-smi.exe' -ErrorAction SilentlyContinue
if ($nvidia) {
    & $nvidia.Source '--query-gpu=name,driver_version,memory.total' '--format=csv'
    & $nvidia.Source | Select-String 'CUDA Version'
}
foreach ($tool in 'git', 'ffmpeg', 'python', 'node', 'godot') {
    $command = Get-Command $tool -CommandType Application -ErrorAction SilentlyContinue
    Write-Output "${tool}: $(if ($command) { 'found in PATH' } else { 'missing from PATH' })"
}
if (-not $BlenderPath) {
    $blender = Get-Command 'blender.exe' -ErrorAction SilentlyContinue
    if ($blender) {
        $BlenderPath = $blender.Source
    } else {
        $candidate = Get-ChildItem -Path "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe" -ErrorAction SilentlyContinue |
            Sort-Object DirectoryName -Descending | Select-Object -First 1
        if ($candidate) { $BlenderPath = $candidate.FullName }
    }
}
if ($BlenderPath) { & $BlenderPath --version | Select-Object -First 1 }
if (-not $Render) { return }
if (-not $BlenderPath) { throw 'Blender was not found. Pass -BlenderPath with the full executable path.' }

$source = Join-Path $root 'experiments\01-sinyal\scene.py'
$output = Join-Path $root ('renders\windows-' + (Get-Date -Format 'yyyyMMdd-HHmmssfff'))
New-Item -ItemType Directory -Path $output | Out-Null
$stdout = Join-Path $output 'blender.log'
$stderr = Join-Path $output 'blender-error.log'
$arguments = "-b --python-exit-code 1 --python `"$source`" -- --output `"$output`" --engine eevee --samples $Samples --width $Width --height $Height"
$timer = [Diagnostics.Stopwatch]::StartNew()
$renderProcess = Start-Process -FilePath $BlenderPath -ArgumentList $arguments -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden
# Retain the process handle so Windows PowerShell can retrieve its exit code after exit.
$null = $renderProcess.Handle
$peakRAMMiB = 0
$peakVRAMMiB = $null
while (-not $renderProcess.HasExited) {
    $renderProcess.Refresh()
    try {
        $peakRAMMiB = [math]::Max($peakRAMMiB, [math]::Round($renderProcess.PeakWorkingSet64 / 1MB))
    } catch [InvalidOperationException] {
        if (-not $renderProcess.HasExited) { throw }
    }
    if ($nvidia) {
        $usage = & $nvidia.Source '--query-gpu=memory.used' '--format=csv,noheader,nounits'
        foreach ($line in $usage) {
            $memory = 0
            if ([int]::TryParse($line.Trim(), [ref] $memory)) {
                $peakVRAMMiB = [math]::Max([int] $peakVRAMMiB, $memory)
            }
        }
    }
    Start-Sleep -Milliseconds 500
}
$renderProcess.WaitForExit()
$timer.Stop()
$frames = @(Get-ChildItem -Path $output -Filter 'frame-*.png')
$result = [pscustomobject]@{
    Engine = 'Blender EEVEE'
    Width = $Width
    Height = $Height
    Samples = $Samples
    FPS = 24
    WallSeconds = [math]::Round($timer.Elapsed.TotalSeconds, 2)
    ProcessPeakRAMMiB = $peakRAMMiB
    SampledBoardPeakVRAMMiB = $peakVRAMMiB
    Frames = $frames.Count
    FrameBytes = ($frames | Measure-Object -Property Length -Sum).Sum
    ExitCode = $renderProcess.ExitCode
}
$result | ConvertTo-Json | Set-Content -Path (Join-Path $output 'benchmark.json') -Encoding UTF8
$result | Format-List
if ($renderProcess.ExitCode -ne 0 -or $frames.Count -ne 72) {
    throw "Render incomplete. See logs in $output."
}
