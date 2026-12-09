# Code signing policy — proposed, not active

The Windows installer is currently unsigned. SHA-256 checksums verify file integrity but are not an Authenticode signature. Do not instruct users to disable Windows security. Even a publicly trusted signature does not guarantee immediate SmartScreen reputation.

## Proposed option

[SignPath Foundation](https://signpath.org/) offers free code signing for eligible open-source projects. Application and approval are required. The installer is our MIT integration code plus its runtime; it downloads Wii apps separately and does not sign upstream Wii binaries. Eligibility has not been assessed by SignPath. A new project may lack verifiable reputation.

Before applying: review [SignPath terms](https://signpath.org/terms), ensure applicable runtime components qualify, set product/version metadata, enable MFA for maintainers, establish explicit authors/reviewers/approvers and a manual approval process, document privacy and removal, and prepare a verifiable CI build. Only after approval should the signing integration be enabled. Do not commit certificate keys or API tokens; use protected signing service credentials, verify Authenticode and recalculate checksums after signing.

Microsoft [SmartScreen guidance](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation) explains publisher reputation. Microsoft Artifact Signing public trust currently accepts EU organizations, but individual developers are limited to the US and Canada; a publicly trusted code-signing certificate from another CA may be an alternative for individuals elsewhere.

## Privacy and removal

The installer makes network requests to Open Shop Channel when the user requests online preparation. Offline mode does not request downloads. The installer does not implement analytics or telemetry. No Windows software is installed permanently by this portable application. Delete the extracted installer files to remove it; remove generated output only if desired, preserving unrelated files and saves. Consult the privacy practices of the external download provider.

This is a preparation document, not a statement of SignPath partnership or certification.
