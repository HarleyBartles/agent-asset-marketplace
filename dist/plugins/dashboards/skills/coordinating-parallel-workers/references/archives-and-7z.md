# Archive Inputs (rar/zip/7z)

Patterns for jobs that read archive files - content classification, extraction, verification.

## Classify by listing before extracting

`7z l <archive>` prints the member list without extracting. Use it to route the item: does it contain a buildable payload, a different content type, or nothing useful? Listing first avoids extracting multi-GB archives only to discard them.

Caveat: `7z l` reads the archive over the wire like an extraction does - on a dead network handle it hangs exactly the same way (see `network-shares.md`). It needs the same timeout protection.

Single-file archives are the common case in some domains (one `.iso` inside each `.7z`): skip the listing, extract everything, then route the job by the extracted file's extension. Saves a full read pass per item.

## Extraction

- `7z x <archive> -o"<dir>" -y` - check the exit code; nonzero = log FAIL and move on.
- `-bsp1 -bso1` puts live progress percentages on stdout - parse the drained stream for per-item extract %.
- Pipe or discard output (`'' | & tool` / redirect); 7z is chatty and a full pipe can wedge the call (see `native-subprocesses.md`).
- Multi-volume sets: `.rar` is volume 1; siblings `.r00`, `.r01`, ... must all be present. A listing/extract that stops early may mean a missing volume, not corruption.
- Extraction writes many small files - byte-count growth is the honest progress signal; file count is bursty and misleads.

## Verify built output by listing

Compare the extracted payload's file set against the built artifact's `7z l` member list:

- Normalize split-file suffixes: `file.dat.66601`, `.66602` -> same logical `file.dat`.
- Exclude content the build legitimately drops (update/patch dirs, metadata).
- A payload file missing from the output = failed build; an extra installer sidecar the payload ships = expected difference, not an error. Decide which before treating mismatches as failures.

## Archive layout clues

- Disc-style payloads (a root marker file + game directory tree) are one pipeline; archives containing only installer packages are a different job type entirely - classify and route rather than force-fit.
- "Full + small crack/fix" archive sets are common in some domains: the large package is the base payload, the small one overlays replacement files. Extract both, apply the overlay, then build.
