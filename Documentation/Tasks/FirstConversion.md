# Convert a sample part to Kit JSON

Use the terminal to save a model, check a driving dimension and recover from a refused write.
The sample is a Kit-generated Fusion cuboid. You do not need a CAD application.

## Before you start

Use a [Kit checkout](../../README.md#quick-start) with Git, `uv` and access to the package dependencies.
Start in the checkout root. Record the revision.
For this geometry check, install the CLI with Python 3.14.
Skip the installation command if this revision already uses Python 3.14.

```sh
git rev-parse HEAD
uv tool install --python 3.14 .
kit --version
```

Keep the revision and version together.
If `kit` is missing, follow the [tool path instructions](CommandLine.md#before-you-start) before continuing.

Copy [edited.f3d](../../re/Fusion/WriterMeasurement/edited.f3d) from `re/Fusion/WriterMeasurement` into a new empty directory.
Open a terminal in that directory. Keep the original file unchanged.
Allow 40 MiB for the example files.

## Choose a reader and writer

1. Run `kit formats` to list the registered identifiers.
2. Run `kit formats f3d --json`. Check that `fusion.f3d` has `read` set to `true`.
3. Run `kit formats interchange.json --json`. Check that `write` is `true` and `extensions` includes `.json`.

Stop if either direction is missing. Check the [format limits](SelectFormat.md) before substituting another file.

## Save and inspect the model

1. Run `kit convert edited.f3d Box.json --json`.
2. Check the report printed in the terminal. The source is `fusion.f3d` and the destination is `interchange.json`.
3. Compare `path` and `bytes_written` with the saved `Box.json`. The file contains the model.
4. Check that `dropped` and `requirements` are empty. Each entry in `transfers` should have mode `native`.
5. Run `kit decode Box.json -o View.json`.
6. Open `View.json` in a text editor. Check that `kind` is `kit.decode` and `partial` is `false`.
7. Under `document`, find `kitHeight` in `parameters`. Its value should be `22.6` and its unit should be `mm`.

Keep `Box.json` for model input. Use `View.json` only for inspection.
The `acceptance` field describes writer evidence. These steps do not verify opening or editing a native file in Fusion.

## Recover without replacing a file

Work only in the sample directory. Leave `--overwrite` off.

1. Run `git hash-object edited.f3d Box.json`. Keep the two identifiers in file order.
2. Repeat `kit convert edited.f3d Box.json --json`. Expect `FileExistsError` and exit status `1`.
3. Keep `edited.f3d` and `Box.json`. Check that `Another.json` is unused.
4. Run `kit convert edited.f3d Another.json --json`. Check that the report names `Another.json`.
5. Run `git hash-object edited.f3d Box.json Another.json`.

The first two identifiers should match step 1. The third should match the second.

## If the task fails

- If the message requires Python 3.14, check the interpreter used for the installed tool. Follow the [CLI setup](CommandLine.md#before-you-start).
- If `View.json` exists, choose another unused report name with `-o`.
- If Kit rejects an inspection report, return to `edited.f3d` or the saved model.
- For any other failure or unexpected value, stop. Keep the files and follow [error recovery](Troubleshoot.md).

See [result evaluation](InspectResult.md) for the difference between writer claims and independent evidence.
