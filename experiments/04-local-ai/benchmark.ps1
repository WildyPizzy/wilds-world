param(
    [ValidateSet('all','upscale','interpolate','generate')][string]$Test = 'all',
    [string]$Source = 'renders/2d-sinyal',
    [string]$Output = 'renders/local-ai'
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
Push-Location $Root
try {
    $sourcePath = (Resolve-Path $Source).Path
    $outputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
    New-Item -ItemType Directory -Force $outputPath | Out-Null
    $inputFrames = Join-Path $outputPath 'source-frames'
    New-Item -ItemType Directory -Force $inputFrames | Out-Null
    $frames = @(Get-ChildItem $sourcePath -Filter 'frame-*.png' -File)
    if ($frames.Count -ne 72) { throw 'Expected 72 preview PNG frames.' }
    $frames | Copy-Item -Destination $inputFrames
    $nvidia = (Get-Command nvidia-smi.exe).Source
    function Find-Executable($folder, $name) {
        $file = Get-ChildItem $folder -Recurse -File -Filter $name | Select-Object -First 1
        if (-not $file) { throw "Executable missing: $folder/$name" }
        return $file.FullName
    }
    function Run-Model($name, $exe, $arguments, $directory, $expectedFiles, $actualPattern) {
        if (Test-Path $directory) { throw "Choose a fresh output: $directory" }
        New-Item -ItemType Directory $directory | Out-Null
        $watch = [Diagnostics.Stopwatch]::StartNew()
        try {
            $process = Start-Process -FilePath $exe -ArgumentList $arguments -PassThru -WindowStyle Hidden -RedirectStandardOutput "$directory/stdout.log" -RedirectStandardError "$directory/stderr.log"
        } catch {
            $watch.Stop()
            $failure = [ordered]@{Model=$name; WallSeconds=[Math]::Round($watch.Elapsed.TotalSeconds,2); Frames=0; ExpectedFrames=$expectedFiles; ExitCode=$null; Status='LaunchFailed'; Error=$_.Exception.Message; Command=$arguments}
            $failure | ConvertTo-Json | Set-Content "$directory/benchmark.json" -Encoding UTF8
            throw
        }
        $null = $process.Handle
        $ram = 0; $vram = 0
        while (-not $process.HasExited) {
            $process.Refresh()
            try { $ram = [Math]::Max($ram, $process.PeakWorkingSet64 / 1MB) } catch [InvalidOperationException] {}
            $usage = & $nvidia --query-gpu=memory.used --format=csv,noheader,nounits | Select-Object -First 1
            if ($usage -match '^\s*\d+\s*$') { $vram = [Math]::Max($vram, [int]$usage) }
            Start-Sleep -Milliseconds 250
        }
        $process.WaitForExit(); $watch.Stop()
        $files = @(Get-ChildItem $directory -Filter $actualPattern -File)
        $metrics = [ordered]@{Model=$name; WallSeconds=[Math]::Round($watch.Elapsed.TotalSeconds,2); ProcessPeakRAMMiB=[Math]::Round($ram); SampledBoardPeakVRAMMiB=$vram; Frames=$files.Count; ExpectedFrames=$expectedFiles; OutputBytes=($files | Measure-Object Length -Sum).Sum; ExitCode=$process.ExitCode; Command=$arguments}
        $metrics | ConvertTo-Json | Set-Content "$directory/benchmark.json" -Encoding UTF8
        $metrics | ConvertTo-Json
        if ($process.ExitCode -ne 0 -or $files.Count -ne $expectedFiles) { throw "Inference failed: $directory" }
    }
    if ($Test -in 'all','upscale') {
        $exe = Find-Executable 'cache/local-ai/realesrgan' 'realesrgan-ncnn-vulkan.exe'
        $models = Join-Path (Split-Path $exe) 'models'
        $dir = Join-Path $outputPath 'upscale'
        Run-Model 'Real-ESRGAN AnimeVideo-v3 x4' $exe ('-i "{0}" -o "{1}" -n realesr-animevideov3 -s 4 -m "{2}" -g 0 -j 1:1:1 -f png' -f $inputFrames,$dir,$models) $dir 72 '*.png'
    }
    if ($Test -in 'all','interpolate') {
        $exe = Find-Executable 'cache/local-ai/rife' 'rife-ncnn-vulkan.exe'
        $models = Join-Path (Split-Path $exe) 'rife-v4.6'
        # RIFE v4.6's Windows build produced corrupted intermediate frames
        # for RGBA PNGs. Convert opaque source images to RGB24 before inference.
        $ffmpeg = Get-Command ffmpeg.exe -ErrorAction SilentlyContinue
        $ffmpegPath = if ($ffmpeg) { $ffmpeg.Source } else { Find-Executable 'cache/imageio-ffmpeg' 'ffmpeg.exe' }
        $rgbFrames = Join-Path $outputPath 'rife-rgb-frames'
        if (Test-Path -LiteralPath $rgbFrames) { throw "Choose a fresh RGB input directory: $rgbFrames" }
        New-Item -ItemType Directory -Path $rgbFrames | Out-Null
        & $ffmpegPath -hide_banner -loglevel error -framerate 24 -start_number 1 -i (Join-Path $inputFrames 'frame-%04d.png') -vf 'format=rgb24' -frames:v 72 -start_number 1 (Join-Path $rgbFrames 'frame-%04d.png')
        if ($LASTEXITCODE -ne 0 -or @(Get-ChildItem $rgbFrames -Filter 'frame-*.png').Count -ne 72) { throw 'RGB source conversion failed.' }
        $dir = Join-Path $outputPath 'interpolate'
        Run-Model 'RIFE v4.6 2x RGB' $exe ('-i "{0}" -o "{1}" -n 144 -m "{2}" -g 0 -j 1:1:1 -f %04d.png' -f $rgbFrames,$dir,$models) $dir 144 '*.png'
        $dir = Join-Path $outputPath 'interpolate-holdout'
        Run-Model 'RIFE v4.6 midpoint RGB' $exe ('-0 "{0}/frame-0037.png" -1 "{0}/frame-0039.png" -o "{1}/midpoint.png" -m "{2}" -g 0' -f $rgbFrames,$dir,$models) $dir 1 '*.png'
    }
    if ($Test -in 'all','generate') {
        $exe = Find-Executable 'cache/local-ai/sd' 'sd-cli.exe'
        $model = (Resolve-Path 'models/local-ai/stable-diffusion-v1-5-Q4_0.gguf').Path
        $dir = Join-Path $outputPath 'concept'
        $prompt = 'Original illustrated cinematic concept art, rainy blue hour city bus shelter, glowing amber strip light overhead, lonely orange raincoat figure facing a small mint green beacon, teal enamel, moody dark city silhouettes, wet pavement, stylized low polygon geometric forms, film composition'
        Run-Model 'Stable Diffusion 1.5 Q4_0' $exe ('-m "{0}" -p "{1}" -n "text, watermark, logo, extra limbs" -W 512 -H 512 --steps 20 --seed 426 --cfg-scale 7 -o "{2}/concept.png"' -f $model,$prompt,$dir) $dir 1 '*.png'
    }
} finally { Pop-Location }
