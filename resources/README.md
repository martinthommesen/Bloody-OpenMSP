# Portable time-zone data

[zoneinfo.zip](zoneinfo.zip) contains 598 TZif files from the public-domain [IANA Time Zone Database](https://www.iana.org/time-zones), release 2026f. The file is an unmodified [archive published by the Go project](https://github.com/golang/go/blob/5285839196d485333380c6bfb968cfd984eb15f3/lib/time/zoneinfo.zip). See its [data notice](https://github.com/golang/go/blob/5285839196d485333380c6bfb968cfd984eb15f3/lib/time/README).

Windows uses this data for named business calendars and on-call schedules. Keep the archive under `resources` in the process working directory. Blood reads it directly and checks SHA-256 `e134486e2884878a957e658bce719f58fd8e169b0cfaa00c10707ae4ed52c7ac` before parsing any entry. It never extracts files. Linux and macOS use the system zoneinfo tree. A system package may track a different IANA release.

## Update the archive

1. Select a reviewed upstream update and verify its IANA version in the same commit. Replace only the data archive. Update this notice, the checksum in [the reader](../adapters/zones/portable.blood) and the expected [member count](../tests/zones.blood) if it changed.
2. Run `blood test tests/zones.blood tests/state/portable_zones.blood tests/state/business_hours.blood tests/state/daily_handoff.blood --engine native`. Review any changes to clock transitions and check all three native jobs before merging.
3. Package the matching archive with Windows binaries. Keep the previous archive with earlier builds for reproducible investigations.
