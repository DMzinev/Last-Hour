param([string]$Src, [string]$Dst)
# Converts AiderDesk command files (hk-*.md) into Claude Code slash commands.
$enc = New-Object System.Text.UTF8Encoding($false)
New-Item -ItemType Directory -Force $Dst | Out-Null
Get-ChildItem $Src -Filter 'hk-*.md' | ForEach-Object {
    $text = [IO.File]::ReadAllText($_.FullName, $enc) -replace "`r`n", "`n"
    if ($text -notmatch '(?s)^---\n(.*?)\n---\n(.*)$') { Write-Warning "skip $($_.Name)"; return }
    $fm = $Matches[1]; $body = $Matches[2]
    $desc = ([regex]::Match($fm, '(?m)^description:\s*(.+)$')).Groups[1].Value
    $argDescs = [regex]::Matches($fm, '(?m)^\s+- description:\s*(.+)$') | ForEach-Object { $_.Groups[1].Value.Trim() }
    $two = $body -match '\{\{2\}\}'
    if ($two) {
        # Claude Code positional args are 0-based: $0 = first, $1 = second.
        $body = $body -replace '\{\{1\}\}', '$$0' -replace '\{\{2\}\}', '$$1'
    } else {
        $body = $body -replace '\{\{1\}\}', '$ARGUMENTS'
    }
    $body = $body -replace 'AiderDesk', 'Claude Code'
    $name = $_.BaseName
    $out = "---`nname: $name`ndescription: $desc`n"
    if ($argDescs.Count -gt 0) {
        $hint = ($argDescs | ForEach-Object { '[' + ($_ -replace '\s*\(.*$', '' -replace '\.$', '') + ']' }) -join ' '
        $out += "argument-hint: $hint`n"
    }
    $out += "disable-model-invocation: true`n---`n$body"
    $dir = Join-Path $Dst $name
    New-Item -ItemType Directory -Force $dir | Out-Null
    [IO.File]::WriteAllText((Join-Path $dir 'SKILL.md'), $out, $enc)
    Write-Output "$($_.Name)  args=$($argDescs.Count)"
}
