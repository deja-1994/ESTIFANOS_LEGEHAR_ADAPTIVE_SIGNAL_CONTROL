$ErrorActionPreference = "Stop"

# This script starts a PowerShell transcript for the current research session.
# It records PowerShell commands and console output from this point onward.
# It does NOT record or export the ChatGPT conversation.

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$TranscriptDir = Join-Path $PSScriptRoot "PowerShell_Transcripts"

New-Item -ItemType Directory -Path $TranscriptDir -Force | Out-Null

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$TranscriptPath = Join-Path $TranscriptDir "TrafficSignalResearch_$Timestamp.txt"

Start-Transcript -Path $TranscriptPath -NoClobber

$global:TrafficSignalResearchTranscriptPath = $TranscriptPath

Write-Host ""
Write-Host "Research PowerShell transcript started."
Write-Host "Transcript: $TranscriptPath"
Write-Host "At the end of the session, run: Stop-Transcript"
Write-Host "This transcript records PowerShell only, not the ChatGPT conversation."
