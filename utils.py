def extract_tags(description: str) -> list[str]:
	"""Extract simple keyword tags from a description.

	Example:
		extract_tags("Extracts structured data from PDFs") -> ["extracts", "structured", "data", "pdfs"]
	"""
	stopwords = {
		"from",
		"the",
		"a",
		"an",
		"and",
		"to",
		"of",
		"in",
		"for",
		"is",
		"that",
		"it",
		"with",
		"on",
		"as",
		"by",
		"are",
		"was",
		"this",
		"which",
		"or",
		"be",
		"at",
		"not",
	}

	tags_set: set[str] = set()
	for raw_word in description.lower().split():
		word = "".join(ch for ch in raw_word if ch.isalnum())
		if len(word) < 4:
			continue
		if word in stopwords:
			continue
		tags_set.add(word)

	return list(tags_set)

