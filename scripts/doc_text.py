"""Small text helpers shared by the programs. Python 3.9, standard library only."""
import sys
import xml.etree.ElementTree as ET
import zipfile

# the two namespaces Word writes: Transitional (default) and Strict
WORD_NS = ["{http://schemas.openxmlformats.org/wordprocessingml/2006/main}",
           "{http://purl.oclc.org/ooxml/wordprocessingml/main}"]


def blank(match):
    """Remove a block but keep its line breaks, so that line numbers stay right."""
    return "\n" * match.group(0).count("\n")


def docx_paragraphs(path):
    """Text of the paragraphs in the main text of a .docx file; headers and footnotes are not read."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = ["".join(t.text or "" for t in p.iter(ns + "t")) for ns in WORD_NS for p in root.iter(ns + "p")]
    if not paras:
        raise ValueError("no paragraphs found")
    return paras


def utf8_streams():
    """Read and write UTF-8 whatever the console's own encoding is (Windows)."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (ValueError, OSError):
                pass
