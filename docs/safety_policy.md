# Safety Policy

## Company Mac Boundary

The company Mac may run the Home AI OS server, but the system must not read company files, mail, chat records, browser passwords, Keychain, SSH private keys, or unconfigured directories.

## Path Allowlist

File access is allowlist-first. A path must resolve under an explicitly configured home project directory before it can be considered allowed.

## Forbidden Paths

Baseline forbidden paths include Keychain, SSH, browser profiles, WeChat local data, containers, Mail, `/System`, and `/Library/Keychains`.

## Risk Levels

- `LEVEL_0_READ_ONLY`: read-only status checks.
- `LEVEL_1_LOW_RISK`: reports and summaries.
- `LEVEL_2_MEDIUM_RISK`: ordinary device control.
- `LEVEL_3_HIGH_RISK`: router reboot or disruptive home operations.
- `LEVEL_4_FORBIDDEN`: credential, password, Keychain, or unsafe network scanning actions.

## Confirmation

High-risk actions require a second confirmation. Forbidden actions must be denied.

## Real Device Writes

Writes to real devices, Home Assistant, router settings, and network controls are disabled by default and must be explicitly enabled in later sessions.

