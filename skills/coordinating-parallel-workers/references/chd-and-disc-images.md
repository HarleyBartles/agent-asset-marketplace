# CHD and Disc Images (chdman)

Domain knowledge for jobs converting disc images (iso/bin/cue) to CHD, e.g. for PCSX2 or MAME. `chdman` ships with MAME.

## Pick the right verb

- `createdvd` - DVD images: `.iso` with 2048-byte sectors (PS2 DVDs, most DVD-era games).
- `createcd` - CD images: raw `.bin` with 2352-byte sectors, `.cue` sheets, `.gdi`, `.toc`.
- `createraw`/`createhd`/`createld` - other media types.

Check the input format before choosing: `CD001` at offset `0x8001` = ISO9660 DVD; a `00 FF*10 00` sync header at offset 0 = raw 2352-byte CD image.

## Lone .bin files need a generated .cue

`createcd` will not take a raw `.bin` directly. For a single data track:

1. Validate: `size % 2352 == 0`, sync header `00 FF FF FF FF FF FF FF FF FF FF 00` at offset 0.
2. Read the sector mode byte at offset 15: `0x01` -> `MODE1/2352`, `0x02` -> `MODE2/2352` (XA).
3. Write `<name>.cue` beside it:

```
FILE "<name>.bin" BINARY
  TRACK 01 MODE2/2352
    INDEX 01 00:00:00
```

## chdman writes the final name directly - no .part staging

There is no output-staging option. A killed conversion leaves a truncated file under the finished name, so the resume path must detect partial output:

- `.chd` exists + `chdman verify -i file.chd` passes -> already done; just delete the source if the job owns cleanup.
- `.chd` exists + verify fails -> partial; delete it and reconvert.

`chdman verify` exit code 0 means the raw SHA1 + overall SHA1 check out - this is the verify-before-delete check for any job that removes sources.

## Progress and parallelism

- chdman streams `Compressing, X% complete... (ratio=Y%)` to stdout. Drain the pipe and regex the percent for live per-item progress (see `native-subprocesses.md` for pipe rules).
- `-np N` caps compression worker threads; default is all cores. Set it explicitly when running parallel chdman instances or they oversubscribe each other.
- `--hunksize` and `--compression` default fine for games; the multi-codec default (lzma/zstd/flac variants) picks the best per hunk.

## Expected ratios

- Raw `.iso`/`.bin` -> ~70% of original (30-45% space saved); heavily padded discs do better.
- Already-compressed inputs (.7z/.zip extracted then re-chd'd, or comparing chd against a compressed archive) -> ~95-105%. Do not budget space savings there.

## Playback target matters

- PCSX2, NetherSX2/AetherSX2: CHD native. MAME: native.
- OPL on real PS2 hardware does NOT read CHD - use ZSO or plain ISO there.
- `extractdvd`/`extractcd` round-trips back to a byte-identical image - CHD is lossless.
