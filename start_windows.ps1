$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$runFile = Join-Path $projectRoot 'run.py'
$configFile = Join-Path $projectRoot 'config/demo_config.json'

Set-Location $projectRoot

$pythonExe = $null
$pythonwExe = Join-Path $projectRoot '.venv/Scripts/pythonw.exe'
$venvPythonExe = Join-Path $projectRoot '.venv/Scripts/python.exe'

if (Test-Path $pythonwExe) {
  $pythonExe = $pythonwExe
} elseif (Test-Path $venvPythonExe) {
  $pythonExe = $venvPythonExe
} else {
  $pyCmd = Get-Command py -ErrorAction SilentlyContinue
  if ($pyCmd) {
    $pythonExe = 'py'
  } else {
    $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonCmd) {
      $pythonExe = $pythonCmd.Source
    }
  }
}

if (-not $pythonExe) {
  throw '未找到可用的 Python 解释器，请先安装 Python 3 或创建 .venv。'
}

if ($pythonExe -eq 'py') {
  Start-Process -FilePath $pythonExe -ArgumentList @('-3', $runFile, '--config', $configFile) -WorkingDirectory $projectRoot
} else {
  Start-Process -FilePath $pythonExe -ArgumentList @($runFile, '--config', $configFile) -WorkingDirectory $projectRoot
}
