# Keep provider evidence separate from company authority

Two companies can provision the same email address and put both users on a response team. Neither a directory match nor a browser-supplied claim about MFA identifies which company, account or work the person may access. A previously accepted update also needs a decision if the responder retries it after losing access.

## Decision

Use a [local test provider](../../adapters/identity_provider.blood) with a trusted, fixed set of synthetic assertions. A code selects one assertion by digest. The browser cannot supply the issuer, subject, factor or principal. There is no remote identity route: a redirect or token exchange over an unqualified connection would bypass the [transport policy](../transport.md).

1. The company [grant](../../domains/directory_sign_in.blood) names one operator and requires an exact issuer, subject, company audience, MFA policy and review interval. It stays in the provider directory so tenant work and directory reads can use the same authority. Revocation leaves the enrollment in place: falling back to a static operator key would defeat it.
2. The [session](../../workspace/core/sessions.blood) carries transient evidence outside the serializable principal. The [identity check](../../domains/directory_identity.blood) runs at sign-in and on protected requests. [Command authorization](../../application/authorization.blood) repeats it on the command snapshot before receipt lookup. The existing role, ticket and visibility checks still apply.
3. Replacing a revoked grant or renewing after a lapse gives the same account a new grant ID. Like an [assignment handoff](0004-command-orchestration.md), this changes the retry fingerprint but not its lookup key. An old key can neither repeat the write nor return the saved reply under the replacement grant.

The [exercise](../company-sign-in.md) tests local decisions. It does not verify a real factor, a remote issuer or a browser's ability to erase a page it already displayed. Restarting loses the process's record of redeemed codes; install only fresh evidence.
