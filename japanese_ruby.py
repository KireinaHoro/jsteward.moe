"""Render [[日本語|English]] as HTML ruby in Python-Markdown."""

from xml.etree import ElementTree as ET

from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor
from markdown.util import AtomicString


class JapaneseRuby(InlineProcessor):
    def handleMatch(self, match, data):
        ruby = ET.Element("ruby", lang="ja")
        ruby.text = AtomicString(match[1])
        ET.SubElement(ruby, "rp").text = " ("
        ET.SubElement(ruby, "rt", lang="en").text = AtomicString(match[2])
        ET.SubElement(ruby, "rp").text = ")"
        return ruby, match.start(), match.end()


class JapaneseRubyExtension(Extension):
    def extendMarkdown(self, md):
        # After code spans and escapes, before Markdown links.
        md.inlinePatterns.register(
            JapaneseRuby(r"\[\[([^\[\]|\n]+)\|([^\[\]|\n]+)\]\]"),
            "japanese_ruby", 165,
        )
