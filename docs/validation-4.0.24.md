# Validation: 4.0.24-mac1

Performed December 12, 2026 on Apple Silicon, macOS 15.7.9 (24G830).

## Automated and package checks

- `sh scripts/test.sh`: **15 checks passed** (5 Python tests and 10 native host
  assertions). These cover pinned inputs, unsafe archive rejection, executable
  permissions, atomic seeding, incomplete-install recovery, version ordering,
  preservation of existing settings, 4.0.24 profile upgrade, and restart arguments.
- Native host rebuilt for ARM64 with warnings treated as errors.
- Final ZIP extracted and verified: **294 app file hashes**, **19 ARM64 Mach-O
  signatures**, complete app signature, plist/runtime version consistency, and
  executable permissions.
- **94 managed/config files are byte-identical to upstream**. Only the three
  macOS dylibs are thinned and signed during packaging.
- The final app's complete file manifest is identical to the GUI-tested candidate.
- Microsoft's runtime archive SHA-512 and the server's portable ZIP size/SHA-256
  were checked. The server's ECDSA update metadata signature verified against the
  public key embedded in the new launcher.

## Live launcher and game checks

The launcher ran with separate `UNORA_LAUNCHER_HOME`, `XDG_CONFIG_HOME`, and
`XDG_DATA_HOME` directories. A copy of the previous isolated game install was used.
PATH contained only system directories before the host prepended bundled dotnet.
Discord presence was disabled in the test profile.

- Launcher visibly displayed **4.0.24.0** and the native **Unora Launcher** menu.
- Home art, current server patch notes, Characters, and Settings rendered correctly.
- Searching the Updates feed for `Tamer` and selecting Patch notes produced the
  filtered entries and the corresponding reader content.
- The saved test install location loaded correctly. The launcher automatically
  patched **1,035 files**, completed successfully, and enabled **PLAY**.
- An independent hash check of all **2,013 Mac-relevant files** in the 2,049-entry
  server index found **zero missing files or hash mismatches**. The 36 Windows/
  Linux runtime entries were excluded according to upstream's platform filter.
- Pressing PLAY started `dotnet Chaos.Client.dll` on ARM64. The process loaded
  bundled .NET **10.0.15**, macOS SDL2, ARM64 SDL2_mixer, and macOS SkiaSharp.
  It remained alive beyond the early-start failure window and after closing the
  launcher, then was stopped as test cleanup.

## Real self-update and restart

A test-only app copy was seeded with all 94 managed/config files from the supplied
**4.0.23.0 AppImage**, plus the identical-version macOS native libraries from the
portable package. It used another isolated profile and the already-updated test
game folder. This fixture is not included in the release.

It downloaded the live **4.0.24.0** update and relaunched the native Mac executable
with the new DLL argument. The new process loaded the preserved bundled runtime
and displayed **4.0.24.0 / Up to date**. All **123 files** in the installed updater
payload matched the portable ZIP byte-for-byte. This exercises the actual signed
update path, native-host argument handling, and upstream universal macOS libraries.

## Boundaries

- No game account login, gameplay, or live Discord presence publication was tested.
  The game check verifies process startup and native-library loading, not gameplay.
- Steam shortcut integration remains Linux-only upstream.
- Ad-hoc signing was verified; Apple notarization is not provided.
- Other macOS versions and Intel Macs were not tested.
- The supplied artifacts contain no managed C# source, so upstream source-level
  builds/tests were unavailable. Managed binaries are preserved unchanged.
- Normal launcher profiles and the installed Applications copy were not updated
  by these tests. Test processes were stopped after validation.
