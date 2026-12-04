# D44 — Whether a direct Share is allowed on a lake listing

**Status:** Decided 2026-10-27 by the user, *"Proibido; detecção (Recomendado)"*
([Stage 6f](../stages/stage-06f-data-governance.md) decision 5). No lake listing exists since
[D42](D42-lake-in-the-catalog.md)'s revert on 2026-12-02; the rules hold on a deployment project's
listing ([Stage 19](../stages/stage-19-smus-native-data-product.md)).

**In one line:** No direct Share on a lake listing, and the control is detection: `./aws/catalog.py`
`CT-11` judges every access act against the approval and `CT-10` every grant against a subscription. No
preventive deny is written, since the approval itself runs as the domain execution role.

**Related decisions:** [D13](D13-lake-formation-enforcement.md), [D26](D26-unified-studio.md),
[D42](D42-lake-in-the-catalog.md), [D43](D43-fulfilment-grants.md)

**Referenced by stages:** [Stage 6f](../stages/stage-06f-data-governance.md) (decision 5, verification
vii), [Stage 19](../stages/stage-19-smus-native-data-product.md) (decisions 15 and 20 (b))

---

## The question

A direct Share, the owner's *Create subscription* for another project, is a request the owner makes and
DataZone accepts at creation, with no reviewer (`SUP-362`, read by Stage 19's pass 2 on 2026-11-14). The
question was whether it is allowed on a lake listing, and where its control lives: DataZone's
authorization, a deny on the domain execution role, or detection by `./aws/catalog.py`.

## The readings

- **A project role holds the IAM half of the catalog's acts** (Stage 17's log, 2026-10-17).
  `SageMakerStudioProjectRoleMachineLearningPolicy` v45 grants `datazone:CreateSubscriptionRequest`,
  `RevokeSubscription`, `CreateListingChangeSet`, `Get*`, `*Agent*` and `*DataApp*` on `*`, which the D13
  boundary does not narrow. Simulated, it allows the request, the revocation, a publication and
  `CreateAsset` for both project roles, and no policy of either allows `AcceptSubscriptionRequest`,
  `RejectSubscriptionRequest`, `CreateSubscriptionGrant` or `AddPolicyGrant`.
- **DataZone's half is membership** (read 2026-10-18). Each project role is a DataZone user and a
  `PROJECT_CONTRIBUTOR` of its project. AWS's pages put publishing on the owner or contributor
  designation, a request on membership of a project, and approving, rejecting and revoking on membership
  of the owning project; a publisher may switch approval off for an asset it owns.
- **The publishing role can regrant** (read 2026-10-27). `SageMakerStudioProjectUserRolePolicy` v75's
  `LFResourceSharingPermissions` allows `lakeformation:BatchGrantPermissions` and
  `BatchRevokePermissions` on `*` with no condition, and the RAM share and the catalog policies follow
  through `aws:CalledVia` (`XAcctLFCreate`, `XAcctRAMGlue`). Any session of the role can regrant, outside
  an approval, what it holds with the grant option, and only that.
- **The approval runs as the domain execution role**, `awsds-data-studio-domain-execution`, in a session
  named after the approver (6f verification vii, 2026-10-26; read again 2026-11-22).

## The decision

No direct Share on a lake listing, enforced by detection:

- `CT-11` fails on an approved subscription to a lake listing that is a user's or a group's, has no
  accepted request, was requested by a member of the owning project or approved by anyone but its owner;
  on a listing whose `approvalRequired` is not `YES`; and on a member of the owning project other than
  its owner, its own role and `InfrastructureAccess`.
- `CT-10` fails on a grant made outside DataZone ([D43](D43-fulfilment-grants.md)).

No preventive deny is written. A deny on the domain execution role refuses the approval too, and a deny
in the project boundary keyed to the fulfilment's session name binds an undocumented name (Lesson 23).
`POLICIES.md` carries no statement for this decision.

## The products' road

On a listing a deployment project owns, `CT-16` holds `CT-11`'s rules with Stage 19 decision 15's
approver. A Sandbox project shares its product as SMUS lets it (Stage 19 decision 20 (b)): those acts are
a note naming each one's shape, the owner's Share among them (`SUP-362`).

## Revision trigger

A documented condition key or session name that lets a deny tell a direct Share from an approval; or a
direct Share that `CT-11` cannot see.
