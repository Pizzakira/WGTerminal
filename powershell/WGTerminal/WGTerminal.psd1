@{
    RootModule        = 'WGTerminal.psm1'
    ModuleVersion     = '1.1.0'
    GUID              = '5b0e3b1c-2a57-4d0a-9c1e-6f6a3d1983a1'
    Author            = 'WGTerminal'
    Description       = 'Le terminal du film WarGames (1983) pour la console Windows : police, couleurs phosphore, curseur bloc.'
    PowerShellVersion = '5.1'
    FunctionsToExport = 'Set-WGTheme', 'Reset-WGTheme', 'Get-WGTheme', 'Get-WGPalette', 'Start-WGTerminal',
                        'Write-WGTyped', 'Show-WGGreeting', 'Set-WGConsoleProfile'
    CmdletsToExport   = @()
    VariablesToExport = @()
    AliasesToExport   = @()
}
