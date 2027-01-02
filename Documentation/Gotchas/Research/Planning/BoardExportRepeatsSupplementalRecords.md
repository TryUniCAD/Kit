# Exporting the entire graph would repeat task records

The board shows every scheduled task, including tasks stored in [SupplementalLinks.json](../../../Planning/SupplementalLinks.json). A [schedule download](../../../../re/automation/Planning/Board/Board.jsx) serializes the board's draft `Links` object. Filling that object with the combined task graph would write the additional tasks and scope links into the primary input a second time. The next build would encounter duplicate IDs.

Keep `BoardData.Items` complete and `BoardData.Links` limited to the primary input. The board also looks up the `PlanningViews` branch in that primary list for source links. Keep this task in `Links.json`. Apply only the intended schedule changes from the download, retain the second file and [regenerate](../../../Planning/README.md#agent-update-procedure) all views.
