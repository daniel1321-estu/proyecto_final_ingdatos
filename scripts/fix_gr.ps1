# fix_gr.ps1 — descarga e instala el binario de GR manualmente
# (evita el error de 7z no encontrado en juliaup)

$GR_VERSION = "0.49.0"
$GR_URL     = "https://github.com/sciapp/gr/releases/download/v$GR_VERSION/gr-$GR_VERSION-Windows-x86_64.tar.gz"
$GR_PKG     = "$env:USERPROFILE\.julia\packages\GR\cRdXQ"
$GR_DEPS    = "$GR_PKG\deps"
$GR_DEST    = "$GR_DEPS\gr"
$TGZ_FILE   = "$GR_DEPS\downloads\gr-$GR_VERSION-Windows-x86_64.tar.gz"

Write-Host "Directorio deps: $GR_DEPS"

# Crear directorios
New-Item -ItemType Directory -Force "$GR_DEPS\downloads" | Out-Null
New-Item -ItemType Directory -Force $GR_DEST              | Out-Null

# Descargar
if (-not (Test-Path $TGZ_FILE)) {
    Write-Host "Descargando GR $GR_VERSION..."
    Invoke-WebRequest -Uri $GR_URL -OutFile $TGZ_FILE -UseBasicParsing
    Write-Host "Descargado: $(Get-Item $TGZ_FILE | Select-Object -ExpandProperty Length) bytes"
} else {
    Write-Host "GR ya descargado."
}

# Extraer con tar nativo de Windows
Write-Host "Extrayendo..."
Set-Location $GR_DEPS
tar -xzf $TGZ_FILE -C $GR_DEST --strip-components=1

# Verificar DLL principal
$dll = Join-Path $GR_DEST "lib\libGR.dll"
if (Test-Path $dll) {
    Write-Host "OK: libGR.dll encontrada en $dll"
} else {
    Write-Host "ERROR: libGR.dll no encontrada. Estructura del directorio:"
    Get-ChildItem $GR_DEST -Recurse -Filter "*.dll" | Select-Object FullName
}

Write-Host "Listo. Ahora ejecuta: julia scripts/rebuild_gr.jl"
