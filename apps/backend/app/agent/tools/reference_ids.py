"""The numbers that answers cite, shared by every search tool."""

import itertools

# One counter for all tools, so a web result and a document passage never share a number.
reference_ids = itertools.count()
