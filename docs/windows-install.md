# Check a Windows release candidate

Use synthetic data on a private test machine. Record the exact Windows edition, version, build, architecture and PowerShell version. Only claim support for a specific artifact and host after this exercise passes there.

## Before starting

Verify the archive's SHA-256 against an independently trusted release record before extraction. Record that digest and the executable digest. Check the extracted files against `SHA256SUMS`. A manifest supplied with the files cannot establish their origin.

Use a fresh PowerShell 7.4+ session. In this example the extracted directory is `D:\OpenMSP\app`. Replace the paths with your own. Always start in this directory. Windows reads `resources/zoneinfo.zip` relative to the working directory for named calendars and on-call schedules. UTC alone does not exercise it.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:OPENMSP_SECRET_FILE = $null
Set-Location -LiteralPath 'D:\OpenMSP\app'
.\openmsp.exe methods --json | Out-Null
```

**Already have a store?** Skip creation. Use the original absolute `OPENMSP_DB` and original `OPENMSP_SECRET`. Run `.\openmsp.exe status`. If the file is missing, stop and check the volume, path and permissions. Never initialize a replacement.

## Create a disposable store once

Prepare a private local NTFS directory outside the extracted files. Choose an unused absolute filename including the drive. An existing file or a leftover SQLite journal, WAL or shared memory file blocks initialization. Keep the key separate from the store and out of command arguments and logs.

```powershell
$env:OPENMSP_DB = 'D:\OpenMSP\data\openmsp.db'
$env:OPENMSP_SECRET = .\openmsp.exe generate-key
.\openmsp.exe init-store
.\openmsp.exe status
```

Require `initialized` and `ready` to be true and the same `location_fingerprint` in both results. After an interruption check `status` with the same filename and key before proceeding. Keep the key in separate private storage if you need to reopen the store after closing this shell.

## Exercise a named calendar

Run these local owner commands only on the new disposable store. Each invocation reopens it.

```powershell
.\openmsp.exe call CreateTenant '{"slug":"acme","display_name":"Acme"}'
.\openmsp.exe call UpsertBusinessCalendar '{"tenant_id":"acme","name":"Oslo","iana_timezone":"Europe/Oslo"}'
.\openmsp.exe call ListBusinessCalendars '{"tenant_id":"acme"}'
.\openmsp.exe verify-store
```

Require a nonempty `calendar.id`, one item in `calendars` with the same ID and `Europe/Oslo`, and successful store verification. Stop on any failure. A successful `status` alone says nothing about named calendars.
