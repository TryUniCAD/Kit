# Compile typed operation conditions

AUTO-04 belongs to Codex on the #1049 research stack. The generator requires
a validated store record, an independent measurement binding and an eligible
reader fallback. Existing family holds still apply.

For a new rule set restrictions to "typed operation". Supply one exact
container_version, generation, native_class, schema, operation_kind and
join_count. Set code_field to termination_code, second_termination_code
or direction_code. Optional conditions cover those codes, instance_count,
selection_kind and axis_source_kind. Use integer codes and counts. Text
conditions must be identifiers. Unknown keys and lists are refused.

The generator compares each proven original with the selected operation
and measured code. It targets the corresponding Operation attribute and
keeps the existing native fallback outside the conditions. A direction rule
still needs a reader site with an unread code. No new direction rule is
qualified here.

Source review identified the primary end helper and nullable secondary end in
BuildExtrude. The existing publication gate still requires original and
registry replay, including unchanged unrelated values. No eligible missing
validated rule was available for that replay. No tests or local CI ran.

[Final operation scope](TypedReaderScope.md) binds the generated predicates
and replay comparison to the same native operation and code.
