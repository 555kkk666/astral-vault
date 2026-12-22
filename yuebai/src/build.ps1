$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$fw = Join-Path $env:windir 'Microsoft.NET\Framework64\v4.0.30319'
$references = @('System','System.Core','System.Web.Extensions','System.Drawing','System.Windows.Forms','System.Security','System.Xaml','WPF\WindowsBase','WPF\PresentationCore','WPF\PresentationFramework') | ForEach-Object { "/r:$fw\$_.dll" }
$meta = @()
if(Test-Path .\moon.ico){$meta += '/win32icon:moon.ico'}
& "$fw\csc.exe" /nologo /codepage:65001 /target:winexe /platform:x64 /optimize+ /out:..\Yuebai.exe @references @meta *.cs
if ($LASTEXITCODE -ne 0) { throw 'Build failed' }

