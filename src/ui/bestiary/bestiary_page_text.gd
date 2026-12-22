## Text of a Bestiary page and of the notebook, built from the static page
## (`BestiaryPage`) and the player's progress (`Bestiary`).
##
## Written lines in common ink; heard lines written in Wren's slanted hand;
## heard lines not yet written in graphite; missing lines as a placeholder
## that names only their category (I-38). Static, so tests read it without
## a scene (design/mechanics/incontri-e-bestiario.md, section 8).
class_name BestiaryPageText
extends RefCounted

## Placeholder labels for missing lines, one per `PageLineData.Category`.
const CATEGORY_NAMES := {
	PageLineData.Category.APPEARANCE: "What it looks like",
	PageLineData.Category.PLACE: "Where it lives",
	PageLineData.Category.HABIT: "What it does",
	PageLineData.Category.FEAR_RESPECT: "What it fears or respects",
	PageLineData.Category.TALE: "Its tale",
}
const PLACEHOLDER_DOTS := ". . . . . . . . . . . ."


## BBCode for one page: name, As found, every line in its state, the
## Warden's pending links and, once catalogued, the tales and the curator.
static func page_bbcode(page: BestiaryPage, book: Bestiary) -> String:
	var id := page.creature_id
	var out := "[font_size=30]%s[/font_size]\n" % _t(page.display_name)
	if page.as_found != "":
		out += (
			"[color=#%s][b]%s[/b] %s[/color]\n\n"
			% [UiPalette.LIVING_INK.to_html(false), _t("As found:"), _t(page.as_found)]
		)
	else:
		out += (
			"[color=#%s][i]%s[/i][/color]\n\n"
			% [UiPalette.GRAPHITE.to_html(false), _t("Only the name.")]
		)
	var written := book.lines_of(id)
	var heard := book.heard_of(id)
	for page_line in page.lines:
		out += line_bbcode(page_line, written.has(page_line.id), heard.has(page_line.id)) + "\n\n"
	if page.warden and book.pending_link_count(id) > 0:
		out += (
			"[color=#%s]%s[/color]\n\n"
			% [
				UiPalette.GRAPHITE.to_html(false),
				_t("Links waiting: %d of %d") % [book.pending_link_count(id), Bestiary.LINK_BLOCK],
			]
		)
	if book.state_of(id) >= Bestiary.State.CATALOGUED:
		for tale in page.tale_versions:
			var teller := "" if tale.teller == "" else "[b]%s:[/b] " % _t(tale.teller)
			out += "%s%s\n\n" % [teller, _t(tale.text)]
		if page.curator_note != "":
			out += (
				"[color=#%s][i]%s[/i][/color]\n"
				% [UiPalette.GRAPHITE.to_html(false), _t(page.curator_note)]
			)
	return out


## One line: written, heard but not written, or missing (category only).
static func line_bbcode(page_line: PageLineData, is_written: bool, is_heard: bool) -> String:
	if is_written:
		if page_line.kind == PageLineData.Kind.HEARD:
			return "[i]%s[/i]" % _t(page_line.text)
		return _t(page_line.text)
	if is_heard:
		return (
			"[color=#%s][i]%s %s[/i][/color]"
			% [UiPalette.GRAPHITE.to_html(false), _t("Heard, not yet written:"), _t(page_line.text)]
		)
	return (
		"[color=#%s]%s  (%s)[/color]"
		% [
			UiPalette.GRAPHITE.to_html(false),
			PLACEHOLDER_DOTS,
			_t(CATEGORY_NAMES.get(page_line.category, "")),
		]
	)


## BBCode for the notebook: every note owned, under the creature it is
## about, with where it was found. Notes of unknown pages are left out.
static func notebook_bbcode(catalog: BestiaryCatalog, book: Bestiary) -> String:
	var owned := book.notes()
	if owned.is_empty():
		return "[i]%s[/i]" % _t("No notes yet. Watch, listen, follow the signs.")
	var out := "[font_size=30]%s[/font_size]\n\n" % _t("Notebook")
	for page in catalog.pages:
		var lines_out := ""
		for note in page.notes:
			if owned.has(note.id):
				lines_out += "- %s\n" % note.text
		if lines_out != "":
			out += "[b]%s[/b]\n%s\n" % [page.display_name, lines_out]
	return out


## Fixed interface text goes through the translation server (static-safe).
static func _t(text: String) -> String:
	return TranslationServer.translate(text)
