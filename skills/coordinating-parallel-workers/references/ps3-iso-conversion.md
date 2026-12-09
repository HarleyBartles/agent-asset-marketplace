# PS3 ISO / PKG Conversion

Domain knowledge for jobs converting PS3 content into mountable ISOs (CFW consoles, emulators like PS5SX3).

## Disc archives (JB folders)

- A JB dump = `PS3_DISC.SFB` + `PS3_GAME/` tree. `makeps3iso <jb_dir> <out.iso>` builds the ISO.
- Verify the ISO by listing (`7z l out.iso`): every extracted file under the JB root must appear. Normalize `.666##` split suffixes to the base name; exclude `PS3_UPDATE` (builders drop it legitimately).
- `makeps3iso` quirks: wants native Windows paths; on failure prints "Press ENTER key to exit" and waits - feed empty stdin; verify the ISO file, not just the exit code.
- `makeps3iso` silently SKIPS any file under a non-ASCII path (or a non-ASCII filename) - no error, the file is just absent from the ISO. Pre-normalize: transliterate diacritics, replace remaining non-ASCII chars, deepest-first so parent renames don't invalidate child paths. Applies to the JB root dir name itself too ("Invalid Path Folder!").
- `makeps3iso` dies in `fill_entries()` on trees with ~1000+ empty directories. Prune empty dirs before building - games never reference them. (`genps3iso_v2.0` tolerates them but emits "self-linked directory" anomalies; prefer makeps3iso + pruning.)
- Scene repacks with a `PS3_GAME-` (trailing dash) dir ship the payload disabled; sibling folders like `3.55/`/`4.21+/` hold firmware-targeted EBOOTs. Activate by renaming `PS3_GAME-` to `PS3_GAME` and dropping in the eboot for the target firmware.
- Missing `PARAM.SFO` (or missing `PS3_GAME` internals like USRDIR/EBOOT.BIN) = gutted/broken repack. No local fix - the source needs re-downloading. `PARAM.SFO` alone can be fabricated if the rest of the tree is intact, but that's a judgment call.
- "All DLC" repacks often park installer `.pkg` sidecars in a folder inside the JB root. At ~1-2 MB they are unlock/fix stubs for DLC already in USRDIR, not the DLC itself. After non-ASCII normalization they pack into the ISO harmlessly - preferable to dropping them.
- Archives containing only `.pkg` files are NOT disc archives - they need the PSN pipeline below. Classify by `7z l` first.

## PSN packages (PKG)

- Extract with `PS3P_PKG_Ripper` into a game tree.
- NPDRM-locked files (`.self`, `EBOOT.BIN`) must be resigned to run on CFW: `resign_rap_to_free` with the matching `.rap` license, or `resign_to_disc` for disc-style builds.
- License type 3 = already free - skip resigning those files entirely; resigning free files can break them.
- Patch `PARAM.SFO` category from the PSN category to `DG` (disc game) for disc layout; build `PS3_DISC.SFB` + `PS3_GAME`, then `makeps3iso`.

## Crack-overlay packages

Scene sets ship `Full.pkg` (locked base) + `Crack.pkg`/`FIX.pkg` (small overlay with a free eboot). Extract the full package, overlay the crack files on the extracted tree, resign what remains locked, build the ISO. Both variants of a fix (`_341-355`, `_421-441` style suffixes) target different firmware levels - the newest compatible one is usually sufficient; earlier ones are redundant.

## Mates: updates and DLC

Packages matching a base game's title ID (e.g. `BCUS98472` mates for a `BCUS98472` base) are updates/DLC. Merging them into the base before building produces a complete ISO. Only rebuild when a mate is newer than the existing ISO - "has mates" alone rebuilds redundantly forever.

## Naming and filing

`Title (Region) (Languages) [SERIAL].iso` - region only matters when multiple releases of the same game exist; keep the preferred one and drop the rest. Title ID (the bracketed serial) is the reliable key - display names lie.

## Validating a finished collection

Two tiers: (1) every ISO lists cleanly via `7z l` and carries the expected layout, (2) PSN-derived ISOs get `selfinfo` on the eboot (license type 3 / disc-signed = good, NPDRM-locked = broken on CFW).

- Valid boot structures (a disc needs ONE): `PS3_GAME\USRDIR\EBOOT.BIN` **or** `PS3_GAME\PKGDIR\PKG*\INSTALL.PKG`. PKGDIR discs are legit retail "installer" layouts - the game ships as an on-disc pkg that installs to HDD on first run. A validator demanding an eboot false-flags these (seen on compilations, JP releases, MMO discs).
- `PS3_DISC.SFB` is not boot-critical for Cobra/webMAN but is part of spec - flag missing ones, they can be fabricated (below).
- `grep -i ERROR` on `7z l` output false-flags: game asset names contain ERROR (`ERRORTEXTURES`, `ERRORMESSAGES.psarc`). Match `^ERROR|Errors: [1-9]` only.
- A `7ZERR`/exit!=0 over SMB is often a transient dead-handle read, not corruption. Re-verify (re-list, or byte-compare against a known-good copy at sampled offsets) before deleting.
- Bracketed filenames (`[BLUS12345]`) break git-bash path translation for Windows tools - pass `cygpath -w` output, not `/y/...` posix paths.
- Off-by-design stubs: separate "crack" overlay ISOs (~10 MB, eboot+SFO only) are redundant when the sibling full ISO is already free/disc-signed - verify with `selfinfo` on the install ISO's eboot before deleting.

## Fabricating PS3_DISC.SFB

1536 bytes (0x600). Layout verified against a real disc: `0x00` `.SFB` + version `0001`; `0x20` `HYBRID_FLAG` key descriptor (data at `0x200`, len `0x20`); `0x40` `TITLE_ID` key descriptor (data at `0x220`, len `0x10`). Values: `0x200` = `gu` for a game disc with `PS3_UPDATE`; `0x220` = hyphenated title ID `BLES-00130` (PARAM.SFO stores unhyphenated `BLES00130`). Clone a same-region disc's SFB and patch 0x220 - then rebuild the ISO (extract + `makeps3iso`), since ISOs can't be patched in place.

## Category traps in PARAM.SFO

- `CATEGORY=DG` = disc game - must have a real boot structure.
- `CATEGORY=PE` = PSP remaster PSN pkg - has NO `EBOOT.BIN` by design (payload is `USRDIR\ISO.BIN.EDAT` run by the system launcher). Cannot become a bootable ISO; only usable as a pkg+rap HDD install. The same game's retail `DG` disc DOES carry the engine eboot - only that dump is ISO-able.
