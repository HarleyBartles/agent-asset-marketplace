# Network Shares (SMB/NAS) as Source or Destination

Failure modes and I/O rules specific to jobs whose inputs or outputs live on a network share.

## Dead handle signature

A network read can die without raising an error - the process stays alive and blocked forever:

- Child process alive, ~0 CPU delta over a 10s sample
- I/O read rate trickling at hundreds of B/s (a stale SMB session dripping retries)
- No writes, no new output

**Distinguish dead from degraded:** sustained KB/s-MB/s is a slow path - keep waiting or fix the network. Hundreds of B/s with zero CPU is a dead handle - it will never recover.

**Recovery:** kill the reading *child* process. The parent sees a nonzero exit, logs a failure, advances to the next item. Killing the parent worker loses the whole in-flight item.

## Dropouts fail all workers at once

A share dropout produces simultaneous failures on every worker's current item - same timestamp, different items. Simultaneous failure = infrastructure event, not per-item corruption. Those items are fine to retry on the next pass.

New worker processes launched after the share recovers use fresh sessions and work immediately - you do not need to repair anything session-side.

## I/O placement

- Put extraction/build intermediates on the fastest local disk (NVMe over USB HDD by a wide margin), even when both endpoints are network.
- Stream the source over the wire once: `tool x \\share\input -oC:\local`. Do not copy the input locally first - same network bytes, plus a full local write+read and ~2x the space requirement.
- Watch local free space per item; large items can need ~3x their size in intermediates.

## Writes and renames over the share

- Stage output locally, then copy to `name.part` on the destination, verify, rename. A `.part` at full expected size is a complete file - safe to promote manually if the renamer died between steps.
- A plain rename can fail when the destination name already exists; use an atomic replace (`Move-Item -Force` or equivalent). A failed rename at the last step strands a verified `.part` - the work succeeded but looks unfinished.
- Network deletes of large files/dirs are slow; cleanup phases legitimately take minutes.

## Scanning cadence

Share walks and directory listings are latency-bound and contend with the workers' traffic. Run inventory scans on a slow background cadence (60-120s), not on every UI refresh - the workers will starve otherwise.
