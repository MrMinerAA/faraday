# Faraday

Faraday watches YouTube `player.js` rotations, derives cipher configs (`sig`,
`nClass`, `sts`, `aliases`), validates them against real CDN streams, and
updates the registry automatically.

Validation requires two distinct test-video ciphers. The probe tries an ordered
pool of six videos, including two NCS backup tracks, and skips videos that
remain unavailable after retries. Set `VALIDATION_VIDEO_IDS` to override the
pool with at least two distinct video IDs. Both selected streams must pass the
strict HTTP 206 audio range checks before a config can be published. Failed
player requests retry once after a one-second pause, with at least 15 seconds
for the retry. CDN connection errors and timeouts get up to two retries, one
second apart, within the validation deadline.

Authenticated validation reads the YouTube Music session from `YT_COOKIE`, which
must contain `SAPISID`, and `YT_VISITOR_DATA`. Without a cookie, Faraday
validates with guest requests only.

## Silverwave registry maintenance

GitHub-hosted guest requests can be blocked by YouTube's login requirement.
To avoid storing personal session credentials or publishing unverified configs,
the fork can stage the existing [upstream validated registry](https://github.com/MetrolistGroup/faraday)
for review.

Enable GitHub Actions in the fork and manually run **Preview validated registry update**
on `master`. The workflow reads only registry data from one upstream commit.
It rejects older registries, unvalidated player records, unexpected files
and oversized data, and runs Faraday's existing artifact verifier before
uploading an artifact for review. The workflow has read-only repository
permissions and does not update the default branch. The artifact's
`upstream-source.json` records the source commit. No upstream code executes
during validation. The registry data depends on upstream maintenance; GitHub
release assets are not included.

**Probe YouTube Player (guest diagnostic)** remains a manual, read-only
workflow. A guest login failure there does not affect the registry sync.
Keep Silverwave on its existing registry until the staged update passes and
has been reviewed and published in the fork.

## Used by

- Metrolist KMP (WIP)
- Metrolist
- InnerTubeX and all projects using it
