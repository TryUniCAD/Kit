# Observe first use of Kit

Use this procedure to evaluate the CLI and its guides with representative readers.
Keep technical checks and observations from people in separate records.
A passing command or a maintainer walkthrough cannot show that a new reader completed the task unaided.

## Prepare a session

1. Recruit a conversion operator who works with CAD files or a Python integrator who manages application dependencies.
   Cover both roles across sessions. Record prior Kit experience.
2. Explain the purpose and how you will use the notes. Obtain consent before observing.
3. Use a disposable workspace with Git, `uv`, dependency access and no installed Kit tool or SDK.
4. Give the reader the repository link at the selected revision. Start at its README.
5. Record the product and guide commits, operating system, terminal, browser and viewport in CSS pixels.
6. Ask which input method and assistive technology the reader prefers. Keep those settings available.

Use only the repository examples. Keep private paths, credentials, personal details and customer files out of the notes.
Use an anonymous session identifier. Stop if the reader withdraws or any unrelated file is at risk.

## Give the reader one goal at a time

Read only the prompts for the reader's role. Keep the checks below out of view.
Allow the reader to use the published instructions and built-in help.
Record the first obstacle before offering any assistance.
If you intervene, record what you supplied and which steps it affected.

### Conversion operator

1. “Install Kit and show which version you are running.”
2. “Use the sample part to find a way to save a Kit JSON model. Explain why the two formats work in those directions.”
3. “Show the saved height and unit. Explain which file you would keep for another conversion and what the report proves.”
4. “Try the same conversion again with the same names. Keep the first result and the source. Save a second copy and show what changed.”

### Python integrator

1. “Install the SDK from this revision for a Python application. Show that you can import the conversion function.”
2. “Without supplying a CAD file, save and reopen the example length. Show its value and unit in the saved result.”
3. “Find out whether that example can go through the terminal conversion command. Explain your answer.”
4. “Show where you would check an output claim and how you would report a misleading instruction.”

### Both readers

Ask the reader to revisit the difficult step using the keyboard at a narrow width, if accessible to them.
Ask what they expected and which wording or control affected the task.
Record an unavailable observation as untested.

## Check the observations

For each step record one outcome, **unaided**, **assisted**, **stopped** or **untested**.
Preserve mistakes, detours, help requests and corrections even when the final answer is correct.

- For the [operator exercise](../Tasks/FirstConversion.md), check the installed version and interpreter.
  Look for a Fusion reader and Kit JSON writer, a saved model and a separate inspection report.
  The height is 22.6 mm. Check that the reader distinguishes writer evidence from application acceptance.
  The second attempt should refuse replacement. Both originals should survive and the new model should match.
- For the [integrator exercise](../Tasks/Install.md#verify-the-installation-with-kit-json), check the environment and import.
  The reopened width is 25 mm. The parameter-only example lacks the model history required by `kit convert`.
- For each guide, record the entry link, heading, keyboard focus, readable command or table and recovery route.
  Identify any missing instruction, horizontal scrolling or barrier to copying a command.

## Keep a private record

Use one record per session. Repeat the task lines for each prompt.

```text
Session and date
Role and prior experience
Product and guide revisions
Environment and starting state
Input method and viewport
Task and observed actions
Expected and observed result
Outcome and help supplied
Obstacle and page section
Correction or open finding
Owner and retest evidence
```

Report sanitized findings through [documentation feedback](Feedback.md).
Link each correction to its affected revision. Repeat the affected task with a fresh reader before claiming unaided first use.
Keep unresolved findings and missing roles visible in the [conversion backlog](ConversionBacklog.md).
Do not close B10 or B11 from technical checks alone.
