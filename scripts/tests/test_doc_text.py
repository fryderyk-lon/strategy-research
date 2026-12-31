import os
import unittest
import zipfile

from helpers import TempDirMixin
import doc_text

NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


class DocTextTests(TempDirMixin, unittest.TestCase):
    def docx(self, body, ns=NS):
        path = os.path.join(self.dir, "a.docx")
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="%s"><w:body>%s</w:body></w:document>' % (ns, body))
        return path

    def test_paragraphs_join_their_runs(self):
        path = self.docx("<w:p><w:r><w:t>40 </w:t></w:r><w:r><w:t>stores</w:t></w:r></w:p><w:p/>")
        self.assertEqual(doc_text.docx_paragraphs(path), ["40 stores", ""])

    def test_strict_namespace(self):
        path = self.docx("<w:p><w:r><w:t>x</w:t></w:r></w:p>", "http://purl.oclc.org/ooxml/wordprocessingml/main")
        self.assertEqual(doc_text.docx_paragraphs(path), ["x"])

    def test_a_file_without_paragraphs_is_an_error(self):
        with self.assertRaises(ValueError):
            doc_text.docx_paragraphs(self.docx(""))


if __name__ == "__main__":
    unittest.main()
