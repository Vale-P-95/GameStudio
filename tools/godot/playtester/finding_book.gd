## The defects found by the playtester: near and equal ones are kept as one with a count, and the
## list comes out by severity. Pure data, no nodes.
extends RefCounted

## From the worst down. The number is the order in the report.
enum Severity { CRITICAL, SERIOUS, MEDIUM, MINOR }

const SEVERITY_NAMES: Array[String] = ["critico", "grave", "medio", "lieve"]
## Two equal defects nearer than this are the same one (m).
const SAME_SPOT := 3.0
## Kinds said once for the whole land.
const ANYWHERE: Array[String] = ["errore nel registro", "avviso nel registro", "bordo aperto"]

var findings: Array[Dictionary] = []


## Writes a defect down. `kind` is a short fixed word ("blocco"), `subject` what it is about (the
## path, the object, the error): together with the place they tell two defects apart.
## With `anywhere` the place does not count: one line for the whole land.
func add(
	kind: String,
	severity: Severity,
	at: Vector3,
	subject: String,
	text: String,
	details: Dictionary = {},
	anywhere := false
) -> Dictionary:
	for known in findings:
		if known["kind"] != kind or known["subject"] != subject:
			continue
		var spot := Vector3(known["at"][0], known["at"][1], known["at"][2])
		if anywhere or spot.distance_to(at) <= SAME_SPOT:
			known["count"] += 1
			known["severity"] = mini(known["severity"], severity)
			return known
	var finding := {
		"kind": kind,
		"severity": severity,
		"at": [snappedf(at.x, 0.1), snappedf(at.y, 0.1), snappedf(at.z, 0.1)],
		"subject": subject,
		"text": text,
		"details": details,
		"count": 1,
	}
	findings.append(finding)
	if severity == Severity.CRITICAL:
		print("CRITICAL %s at %s: %s" % [kind, finding["at"], text])
	return finding


## Takes in a defect of another report, read from its file.
func include(finding: Dictionary) -> void:
	var at := Vector3(finding["at"][0], finding["at"][1], finding["at"][2])
	var known := add(
		finding["kind"],
		int(finding["severity"]) as Severity,
		at,
		finding["subject"],
		finding["text"],
		finding["details"],
		ANYWHERE.has(finding["kind"])
	)
	known["count"] += int(finding["count"]) - 1
	if finding.has("photo"):
		known["photo"] = finding["photo"]


## The defects from the worst, the most repeated first, numbered from 1 in "id".
func ranked() -> Array[Dictionary]:
	var out := findings.duplicate()
	out.sort_custom(
		func(a: Dictionary, b: Dictionary) -> bool:
			if a["severity"] != b["severity"]:
				return a["severity"] < b["severity"]
			if a["kind"] != b["kind"]:
				return a["kind"] < b["kind"]
			if a["count"] != b["count"]:
				return a["count"] > b["count"]
			return a["subject"] < b["subject"]
	)
	for i in out.size():
		out[i]["id"] = i + 1
	return out


## How many defects of each severity.
func tally() -> Array[int]:
	var counts: Array[int] = [0, 0, 0, 0]
	for finding in findings:
		counts[finding["severity"]] += 1
	return counts
