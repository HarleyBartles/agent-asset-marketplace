# Collection Dedup and Cleanup

Patterns for finding and removing duplicate items across two game/media collections whose file naming differs.

## Normalized-title matching

Filenames across sets almost never match literally - one side is usually `Game.iso`, the other `Game (USA) (En,Fr) (v2.00).7z`. Normalize before comparing:

- Lowercase; strip parentheticals EXCEPT disc markers. `(USA)`, `(En,Fr,De)`, `(v2.00)`, `(Rev 1)` go; `(Disc 1)`, `(Disc 1 of 2)`, `(Bonus Disc)` stay - two discs of one title are different items, dropping the tag falsely merges them.
- Unicode-normalize: NFKD + strip combining marks (`Böse`/`Boese` vs `Bose` may still need manual review - keep a short fuzzy-miss list rather than force-matching).
- Punctuation: `&` -> ` and `, `_`/`,` -> space, collapse whitespace.
- Trailing ` The` -> `the ` prefix (`Cookie & Cream, The` vs `Cookie & Cream The`).

Report matches with the variant tags (`v2.00`, `Collector's Edition`, `Greatest Hits`) visible per row - same title, different disc revision. Let your human partner decide whether revision differences matter before deleting.

## Verify coverage fresh at delete time

The enumeration that produced the match list is stale the moment it finishes. Re-check that the destination still holds the item at the instant of each deletion - on a live-converting set, names persist but formats change; a game counts as covered if any of its acceptable output forms exists.

## Guard before deleting anything

Deletion guards must deny by default - a bug in the guard should skip, never delete:

- **Folder scope check:** the folder being removed must sit at the expected depth under the collection root (`root/<group>/<item>`). Off-by-one in the depth check should fail closed.
- **Member allowlist:** only remove a containing folder when every file inside belongs to the item - same stem as the archive, plus expected sidecars (`cover.jpg`, `.nfo`, art). A stray unrelated filename = skip and log.
- **Self-dup sets:** one title may exist as multiple archives (standard + Greatest Hits); count them all on the delete side.
- **Never delete shared parents:** letter/group folders and root files are out of scope even if empty after cleanup.

## Aftermath

- Cover art/sidecars left behind by archive removal are the normal residue - decide their fate explicitly (usually delete with the folder).
- Root-level tools (converters, scripts) share the collection root; they are not collection items.
