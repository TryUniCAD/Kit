# Assemble a large observation file on Windows

Run in `re/automation/InferenceGrid/Authoring/Independent`. Use a manifest when [owner mode](OwnerPinCoverage.md) requires more paths than a single command line can hold.

## Usage

Supply one `--pin-manifest PATH SHA256` or one or more `--pin PATH SHA256` arguments. Use Windows Python 3.14 or newer.
The manifest is a nonempty UTF-8 JSON array of two-string arrays. Each pair contains the absolute local Windows path and the expected lowercase SHA-256 of that file.
For example, the following roster pin describes a file that contains the three bytes `abc`.

```json
[
  ["C:\\staging\\input.txt", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"]
]
```

```powershell
python -IB AssemblePinObservations.py --pin-manifest 'C:\staging\roster.json' '<trusted-manifest-sha256>' --output 'C:\staging\observations.json'
```

Supply the manifest's expected digest independently of the manifest being read. It covers the raw bytes, including whitespace, and must be 64 lowercase hexadecimal digits.
The assembler hashes the same bytes it later parses and verifies every listed file independently. Changing even the roster's whitespace requires a pin for the new bytes.
The assembler reads only the explicit manifest and its listed inputs. The published file uses the original sorted JSON object format, including the final LF.

## Limits

- The manifest has a 16 MiB byte ceiling and the existing per-input stable read has a 256 MiB byte ceiling.
- The manifest and listed files must be standalone regular files on real directories of a local fixed drive. Existing checks refuse redirects, hard links and duplicate input names or identities. Paths are absolute, and the original path spelling is preserved in the resulting JSON keys.
- Choose an unused `.json` destination in an existing local directory outside the source checkout. Publication creates one complete file using the existing exclusive output operation. A refusal exits with status 2.
- The Windows snapshot check verifies file state across the read, and SHA-256 verifies the actual bytes consumed. Close writable handles before running the assembler. It retains a Windows read handle for the manifest and each input through publication. A conflicting open writer causes a refusal. The command provides neither a simultaneous snapshot of the whole roster nor a lock on the files after verification.

## Evidence

Windows Python 3.14.6 failed to start the original 107,792-character command with error 206. The 404-character manifest invocation published all 618 synthetic entries. Reordering the pairs preserved the output bytes. All 25 refusal cases passed. Two concurrent publishers produced one complete output and one refusal.

See [the Windows command length limit](../../../../../../Gotchas/Research/Automation/LargeObservationArguments.md). This procedure does not establish private cohort eligibility or authorize a capture.

The assembler rechecks the manifest identity after reading and again before publication, alongside each observed file. With the file identity checks integrated, the Windows process exercise matched all 618 synthetic paths, held an incomplete set and rejected changed inputs and observations. Keep the files under exclusive custody through handoff.

Run the [observation boundary exercise](ObservationBoundary.md) to verify the inclusive 256 MiB file limit for both input routes.
