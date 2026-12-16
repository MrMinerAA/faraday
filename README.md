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

Enable GitHub Actions in the fork and manually run **Propose validated registry
update** on `master`. There is no schedule. The read-only validation job
reads only registry data from one upstream commit, rejects older registries,
unvalidated records, unexpected files and oversized data, and runs Faraday's
existing artifact verifier before uploading an artifact.

After validation succeeds, a separate job with branch and PR write permissions
opens a reviewable pull request against `master` if registry data changed.
It cannot run on pull requests or other branches and never pushes directly to
`master`, force-pushes, approves, or merges PRs. Review and merge the proposed
update manually. If GitHub rejects PR creation, the repository must allow
GitHub Actions to create pull requests, or alternatively open a PR manually
from the generated branch. An existing branch is never silently overwritten.

The artifact and proposed registry's `upstream-source.json` record the source
commit. No upstream code executes during validation. The registry data depends
on upstream maintenance; GitHub release assets are not included. The
validation job in the manual run is the evidence for the proposed data; GitHub
may not start a separate PR CI run for a PR created by its workflow token.

**Probe YouTube Player (guest diagnostic)** remains a manual, read-only
workflow. A guest login failure there does not affect the registry sync.
Keep Silverwave on its existing registry until the staged update passes and
has been reviewed and published in the fork.

## Used by

- Metrolist KMP (WIP)
- Metrolist
- InnerTubeX and all projects using it
