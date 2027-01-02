# Locate equipment within a site

A company owns each [site](sites.md). A department can leave the site without taking any rooms or installed equipment with it. Use spaces when people need to find or count equipment in part of a site. A single shop can keep just a location label.

| Site | Space path | Location on the unit |
| --- | --- | --- |
| City hospital | North building / Ward 2 / Treatment room | Bedside cabinet 3 |
| Distribution centre | Cold store / Freezer A | Probe above door 2 |
| Exchange | East wing / Data hall / Cabinet C | Rack units 30 to 31 |

Staff can see this layout. A customer's site grant allows the [customer inventory view](reference/assets.md#getasset), which omits rooms, labels and custody history. A space never changes access, service impact, entitlements or billing. Model a relationship such as "two switches share a power supply" in the [service map](service-map.md).

## Set up the layout

1. As an owner or company administrator, open **Assets**, choose the company site, then open **Site spaces**.
2. Select **Add space**. Choose a permanent code such as `north-hall`, give the space a name, describe the kind in your own terminology and record why you are adding it.
3. Open the space and select **Add child** to create another level. Search by code, name or kind. Follow **Child spaces** to inspect one level, or **Installed assets** to include everything in the subtree.
4. Use **Edit space** for a rename. Choose **Choose new parent** or **Move to site root** to move an empty branch. The history records the reviewed path, person and reason.

The [space commands](reference/organization.md#registersitespace) use one company at a time. Use the site's current version for creation. For an edit, read the space and use its current version and path token. To move it under another space, read that destination too. A conflict means the plan or its evidence needs another look. Refresh both records and submit the revised plan with a fresh retry key.

## Install or relocate equipment

Open a unit in **Assets**. Use **Install** for a stocked or assigned unit. Use **Relocate** for an installed unit or one under maintenance. Take an active unit out of service or start maintenance first. Check the destination, enter the location on the unit, then supply a reason and evidence reference.

- **Choose a space** opens a searchable list of active destinations at this site.
- **Use a location label only** keeps a location without a managed space. Confirm removal if the unit had a space.
- The unit shows the current path beside its placement history. Renaming a floor changes the current breadcrumb. The record of the original installation keeps its original labels.

For [TransitionAsset](reference/assets.md#transitionasset), copy the chosen space's `path_token` into `space_token`. The service checks the actor, role, company, site revision and every step in the reviewed path. Use `unassign_space` only to remove an existing assignment. Returning equipment to stock clears the placement. A direct or [approved replacement](replacements.md) takes the same place with current labels. Both units retain their own movement histories.

## Keep the layout consistent

- Each space has one site for life and at most one parent. The path can contain up to 16 spaces. A move must leave all descendants within the limit and cannot introduce a cycle.
- Names and kinds can change. The code is unique within the site even after retirement.
- Move equipment out before changing a space's parent. That includes equipment in any descendant.
- Move or retire all active children before retiring their parent. Retirement is permanent. The history remains available at an active site.
- To transfer equipment to another site, follow the [stock and transfer rules](assets.md#move-one-unit). A layout edit cannot transfer equipment.

## Verify the boundaries

Run `blood test tests/spaces tests/state/spaces tests/state/assets/movement.blood tests/workspace/assets/spaces.blood --engine native`. Cover the distinction between a rename, a physical move and an equipment swap. Verify that an occupied parent stays put, a stale form cannot install equipment and a site remains in the same company after a department leaves.
