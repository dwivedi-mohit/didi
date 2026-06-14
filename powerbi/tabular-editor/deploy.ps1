# Tabular Editor deployment script
# Requires: Tabular Editor 2.x CLI
# Usage: .\deploy.ps1 -Server "powerbi://api.powerbi.com/v1.0/myorg/Workspace" -Dataset "SIOP_Dataset"

param(
    [Parameter(Mandatory)]
    [string]$Server,
    [Parameter(Mandatory)]
    [string]$Dataset
)

$TE_PATH = "C:\Program Files\Tabular Editor\TabularEditor.exe"

if (-not (Test-Path $TE_PATH)) {
    Write-Error "Tabular Editor not found at $TE_PATH"
    exit 1
}

# Deploy E&O measures
& $TE_PATH "$Server" "$Dataset" `
    -Script "powerbi/tabular-editor/measures_eo.json" `
    -Deploy

# Deploy SIOP measures
& $TE_PATH "$Server" "$Dataset" `
    -Script "powerbi/tabular-editor/measures_siop.json" `
    -Deploy

# Deploy RLS roles
& $TE_PATH "$Server" "$Dataset" `
    -Script "powerbi/tabular-editor/rls_roles.json" `
    -Deploy

Write-Host "Deployment complete for dataset: $Dataset"
