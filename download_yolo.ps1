# Download YOLOv3 files
$ErrorActionPreference = "Stop"

# Create models directory if it doesn't exist
$modelsDir = "models"
if (-not (Test-Path $modelsDir)) {
    New-Item -ItemType Directory -Path $modelsDir
}

# Download files
$files = @{
    "yolov3.cfg" = "https://raw.githubusercontent.com/AlexeyAB/darknet/master/cfg/yolov3.cfg"
    "yolov3.weights" = "https://pjreddie.com/media/files/yolov3.weights"
}

foreach ($file in $files.GetEnumerator()) {
    $outFile = Join-Path $modelsDir $file.Key
    Write-Host "Downloading $($file.Key)..."
    
    try {
        Invoke-WebRequest -Uri $file.Value -OutFile $outFile
        Write-Host "Downloaded $($file.Key) successfully"
    }
    catch {
        Write-Host "Error downloading $($file.Key): $_"
        exit 1
    }
}