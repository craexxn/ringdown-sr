"""Fresh toy documents exercise layout and revision handling without Word."""

from pathlib import Path
from zipfile import ZipFile

import pytest


@pytest.fixture
def word(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import word

    return word


def _write(path, body):
    with ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            f"""<w:document
        xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
        <w:body>{body}</w:body></w:document>""",
        )
        archive.writestr(
            "word/footnotes.xml",
            """<w:footnotes xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
            <w:footnote><w:p><w:r><w:t>Auch zwölf.</w:t></w:r></w:p></w:footnote></w:footnotes>""",
        )
    return path


def test_body_and_notes(word, tmp_path):
    p = _write(
        tmp_path / "toy.docx",
        """
    <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Übung</w:t></w:r></w:p>
    <w:p><w:del><w:r><w:t>Verworfen 99</w:t></w:r></w:del>
    <w:r><w:rPr><w:vanish/></w:rPr><w:t>Ausgeblendet 77</w:t></w:r>
    <w:r><w:t>Alle sieben Proben ergaben 8,25 · 10</w:t></w:r>
    <w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>−4</w:t></w:r>
    <w:r><w:t>ms; vergleiche Abb. 52.</w:t></w:r></w:p>
    <w:p><m:oMath><m:f><m:num><m:r><m:t>x</m:t></m:r></m:num><m:den><m:r><m:t>y</m:t></m:r></m:den></m:f></m:oMath></w:p>
    <w:p><w:txbxContent><w:p><w:r><w:t>Textkasten 8/9</w:t></w:r></w:p></w:txbxContent></w:p>
    <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Offener Abschnitt</w:t></w:r></w:p>""",
    )
    result = word.inventory(p, None, tmp_path)
    assert result["match"] == "single"
    assert result["sources"]["docx"]["sha256"] == word.digest(p)
    assert any("Offener Abschnitt" in s for s in result["sections"])
    items = result["items"]
    assert {x["kind"] for x in items} == {
        "heading",
        "formula",
        "reference",
        "note",
        "text",
    }
    assert len({i["id"] for i in items}) == len(items)
    words = {i["printed"]: i for i in items}
    assert {"Alle", "sieben", "8/9", "(x)/(y)", "zwölf", "Abb. 52"} <= words.keys()
    assert words["8,25 · 10⁻⁴"]["unit"] == "ms"
    assert "99" not in words and "77" not in words


def test_tokenizer_partial_fractions(word):
    items = list(
        word._events("Gruppe 9 von 871,123 auf 2. Nach 6 ms0,013 und 3 von 5.")
    )
    assert [s["printed"] for s in items] == [
        "9",
        "871,123",
        "2",
        "6",
        "0,013",
        "3 von 5",
    ]
    assert items[3]["unit"] == "ms"


def _table_doc(tmp):
    def cell(text, properties=""):
        return f"<w:tc><w:tcPr>{properties}</w:tcPr><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:tc>"

    return _write(
        tmp / "table.docx",
        """
        <w:p><w:r><w:t>Tab. 33: Neue Buntstifte und Tinte</w:t></w:r></w:p>
        <w:tbl><w:tr>"""
        + cell("Name", '<w:vMerge w:val="restart"/>')
        + cell("Gruppe", '<w:gridSpan w:val="2"/>')
        + "</w:tr><w:tr>"
        + cell("", "<w:vMerge/>")
        + cell("Rot")
        + cell("Blau")
        + "</w:tr><w:tr>"
        + cell("Dose")
        + cell("−3,0")
        + cell("−3,0")
        + "</w:tr></w:tbl>",
    )


@pytest.mark.parametrize(
    ("header", "value", "state"),
    [
        ("Rot   Blau", "−3,0", "row"),
        ("Blau   Rot", "−3,0", "conflict"),
        ("Rot   Blau", "+3,0", "conflict"),
    ],
)
def test_ordered_headers_and_sign(word, tmp_path, header, value, state):
    from thesis_export import word_pdf

    cells = [
        i
        for i in word.inventory(_table_doc(tmp_path), None, tmp_path)["items"]
        if "table_id" in i
    ]
    assert cells[4]["row_values"] == ["Name", "Rot", "Blau"]
    assert cells[5]["row"] == 3 and cells[6]["headers"] == "Gruppe | Rot"
    content = f"Tab. 33: Neue Buntstifte und Tinte\nGruppe\nName\n{header}\nDose   {value}   −3,0\n"
    doc_state = word_pdf.compare_pages(cells, {1: content}, None, tmp_path, [])
    if state == "conflict":
        assert doc_state == "conflict"
    else:
        assert cells[6]["pdf_state"] == "row" and cells[4]["pdf_state"] == "header"


def test_revised_text_and_missing_input(word, tmp_path, monkeypatch):
    from thesis_export import word_pdf

    text = (
        "An der letzten Messstation wurden 38 unterschiedliche Temperaturen ermittelt."
    )
    p = _write(tmp_path / "revision.docx", f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>")
    pdf = tmp_path / "revision.pdf"
    pdf.write_bytes(b"placeholder for the synthetic extraction result")
    monkeypatch.setattr(
        word_pdf, "extract_pages", lambda *_: {1: text.replace("38", "39")}
    )
    first = word.inventory(p, pdf, tmp_path)
    assert first["match"] == "conflict" and first["items"][0]["pdf_text"] == "39"
    assert word.inventory(None, pdf, tmp_path)["items"][0]["printed"] == "39"
    assert word.inventory(None, None, tmp_path)["match"] == "missing"
    monkeypatch.setattr(word_pdf, "extract_pages", lambda *_: {1: text})
    assert word.inventory(p, pdf, tmp_path)["match"] == "paired"


def test_grouped_numbers_and_field_instructions(word, tmp_path):
    p = _write(
        tmp_path / "toy.docx",
        """
        <w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>
        <m:r><m:t>ADDIN INVISIBLE 1234</m:t></m:r>
        <w:r><w:fldChar w:fldCharType="separate"/></w:r>
        <w:r><w:t>3 000 bei 10⁸</w:t></w:r>
        <w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>""",
    )
    text = [
        r for r in word.inventory(p, None, tmp_path)["items"] if r["kind"] == "text"
    ]
    assert [r["printed"] for r in text] == ["3 000", "10⁸"]
    assert all("INVISIBLE" not in r["text"] for r in text)
