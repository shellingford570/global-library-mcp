"""Safe XML parsing for untrusted upstream documents (rc1 §30).

All upstream XML (SRU/OAI/ALTO/djvu) is third-party content.
Python's ElementTree does not resolve *external* entities, but a
document that declares a DTD at all can still attempt internal
entity expansion ("billion laughs") and signals a parser path
this project never needs: no legitimate library response used
here requires a DOCTYPE.  So, uniformly:

- any ``<!DOCTYPE`` or ``<!ENTITY`` declaration is refused
  (case-insensitive, bytes or str input);
- input above ``max_bytes`` is refused before parsing;
- the refusal is an ``ET.ParseError`` subclass so existing
  ``except ET.ParseError`` handling at call sites keeps working.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET

MAX_XML_BYTES = 25 * 1024 * 1024
_FORBIDDEN = re.compile(r"<!(?:DOCTYPE|ENTITY)", re.IGNORECASE)


class UnsafeXmlError(ET.ParseError):
    """Raised when an XML document is refused before parsing."""


def parse_xml(data: str | bytes, *, max_bytes: int = MAX_XML_BYTES) -> ET.Element:
    if isinstance(data, str):
        raw = data.encode("utf-8", "ignore")
        text: str | bytes = data
    else:
        raw = data
        text = data
    if len(raw) > max_bytes:
        raise UnsafeXmlError(
            f"XML input exceeds the size bound ({len(raw)} > {max_bytes})")
    head = raw[:65536].decode("utf-8", "ignore")
    if _FORBIDDEN.search(head):
        raise UnsafeXmlError("XML document declares a DOCTYPE or entities; refused")
    return ET.fromstring(text)
