# Try Blood Web on the requester’s queue

Blood Web is an opt-in trial for Casey’s **My requests** list and **New request** form in the synthetic demo. Work item detail and failed submissions still use the original renderer. The default remains unchanged.

## Compare the two views

After [native setup](development.md), run these commands at the repository root. On Windows use `openmsp.exe` for the executable.

```sh
blood pkg fetch
blood build --dev -o openmsp
./openmsp demo 3000
```

1. Open `http://127.0.0.1:3000/`. Choose **Casey Liu** and open **My requests**.
2. In a second tab on that origin, open `/app/queue?tenant=northstar&renderer=blood-web`. The list has `data-renderer="blood-web"`. Search for `VPN`, filter to P1 and sort by deadline. Choose **Clear filters**, then **Clear search** to see both requests again.
3. Follow **New request**. Check the P3 selection, cancel, then reopen it. Submit a synthetic ticket once. The browser redirects to its detail page. Refresh both lists to find the same new key.
4. Remove `renderer=blood-web` or follow an ordinary link out of these screens to leave the trial. No cookie selects Blood Web. Switching views requires no store rollback or resubmission. Stopping the demo discards all sample changes.

The fresh demo shows Casey two requests. To check paging, use a separate demo with at least 26 requests visible after filtering. Follow **Next**, then **Previous**, and compare the selected renderer and filters.

## Trial scope

The [selector](../workspace/navigation/renderer.blood) grants no access. Other roles, private workspaces, special tabs and POSTs keep their normal dispatch. [Acceptance and recovery](blood-web-acceptance.md) covers the comparison.

The initial comparison used [OpenMSP at 6ce6a349](https://github.com/martinthommesen/Bloody-OpenMSP/commit/6ce6a3490ba50269d2caabe71659f22bf1528ca5) and [Blood Web at 328759da](https://github.com/anomalyco/blood-web/tree/328759dad33720f41270fd8295c7d2e09df8872e/pkg/web). The static renderer preserves ordinary links, forms and redirects. The [package lock](../package.lock) pins the source. The upstream [MIT notice](licenses/blood-web.txt) lives outside the package path and accompanies distributed copies and builds.
