# Chaos 4.0.24.0 / Apple Silicon mac1

## Inputs and version choice

Compared on December 12, 2026:

- Existing Mac release: `v4.0.11-mac1`; repository base `df921a7`.
- Supplied `Unora.AppImage`: Linux x86-64, seeds launcher **4.0.23.0** and
  bundles .NET **10.0.15**. Its SquashFS payload was read without executing it.
- The supplied server, <http://unora.freeddns.org:5001>, advertises **4.0.24.0**.
  Its portable ZIP includes the macOS native libraries missing from the AppImage.
- The Mac package therefore uses the newer portable 4.0.24.0 payload, with the
  official Microsoft **osx-arm64 10.0.15** runtime to match the AppImage's runtime.

Hashes, download URLs, and the AppImage reference version are pinned in
`upstream.json`. The portable ZIP's size and SHA-256 match the live version
metadata. Its ECDSA signature was independently verified against the public key
embedded in the new upstream launcher. Microsoft's runtime archive matches its
published SHA-512. These pin the inspected inputs; future server files can change.

## Binary comparison

Against the old portable 4.0.11.0 payload, 118 of 123 files are unchanged, with no
added or removed paths. The five changed files are:

| File | Treatment |
| --- | --- |
| `Chaos.Launcher.App.dll` | Copy upstream unchanged: new interface and services |
| `Chaos.Launcher.Core.dll` | Copy upstream unchanged: patching, feeds, diagnostics, Discord |
| `Chaos.Launcher.Platform.dll` | Copy upstream unchanged: process monitoring and update behavior |
| `Chaos.Launcher.App.deps.json` | Copy upstream unchanged: launcher version metadata |
| `Chaos.Launcher.App.runtimeconfig.json` | Line endings changed; settings unchanged; copy verbatim |

The AppImage contains 96 launcher files. Of these, 92 match the portable ZIP;
the three Chaos assemblies and dependency manifest differ between 4.0.23 and
4.0.24. The portable ZIP adds 27 native/runtime paths for other targets, including
the three required macOS dylibs. Full hashes and path comparisons are recorded
in `upstream-diff-4.0.24.json`.

Third-party Avalonia 11.3.17, SkiaSharp 2.88.9, and HarfBuzzSharp 8.3.1.1 are
unchanged. The shipped Mac seed has 94 unchanged-from-upstream managed/config
files and three native libraries thinned to ARM64 and ad-hoc signed.

Both upstream packages contain compiled binaries, not the managed C# source.
Targeted decompilation was used for compatibility review only; no decompiled
source or patched managed assemblies are shipped.

## Upstream features included

- Redesigned home screen with background art and launch/update progress.
- Combined, searchable Updates feed and structured patch notes.
- Updated character cards, theme choices, and installation settings.
- Automatic game patching, macOS-aware runtime filtering, and safer install paths.
- Game-start monitoring, error classification, repair actions, and diagnostics.
- Discord presence preferences and Unix socket support; presence was disabled in
  the test profile so testing did not publish activity to the user's Discord.
- Signed launcher update metadata and download size/hash verification.

## Mac-specific behavior preserved

The native Cocoa host, app identifier, icon, menu integration, writable versions
under Application Support, XDG settings/data paths, atomic seeding, recovery of
incomplete installs, newest-complete-version selection, and restart argument
normalization remain in place. The user's `(UNOFFICIAL)` README title is retained.

The host reads the runtime version from `UnoraRuntimeVersion` in Info.plist rather
than hard-coding 10.0.10. The build now takes a pinned Microsoft runtime archive,
validates its SHA-512 and archive members, and packages ARM64 10.0.15. Bundled
`dotnet` still comes first on PATH, which the new GameLauncher uses when running
inside our native host. No system .NET, Wine, CrossOver, or Rosetta is required.

The AppImage's FUSE lifetime handling and Linux desktop-file installation are
Linux-specific. Our installed `.app` already provides a persistent executable and
runtime, so its game child processes do not depend on an AppImage mount.

## Limits

- Upstream does not officially advertise macOS support. This is an unofficial
  wrapper, tested on macOS 15.7.9 / Apple Silicon.
- Steam shortcut integration is explicitly Linux-only upstream.
- Discord settings are included, but live presence publication was not tested.
- Ad-hoc signed, not Apple-notarized. Intel Macs and macOS 12/13 are unverified.
- The .NET patch version matches the supplied AppImage; runtime updates require a
  new Mac app package, while the managed launcher continues to self-update.

See `validation-4.0.24.md` for executed checks and game-launch results.
