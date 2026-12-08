# Release compatibility

This component's declared release line is **0.1**. Owner CI checks
the tracked version policy on pull requests, main updates and tag pushes.
Patch versions advance independently and preserve the accepted package contract.

Select stable releases by immutable version tag. Verify downloadable artifacts by their whole-artifact digest. See [Releasing](releasing.md) for publication channels.

Spanopticon consumes published component artifacts in its own [release and
qualification flow](https://github.com/hyperme-sh/spanopticon/blob/main/docs/releases.md).

Development snapshots are recorded by CI. Prior release records remain available at their original revision. [Historical release records](https://github.com/hyperme-sh/ticket/tree/c0a394c805e858f61625e8fcc69c8f25addcb7b1/releases)
