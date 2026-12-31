import io
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pdf_service"))

from parsers.document_parsers import epub_bytes_to_markdown  # noqa: E402


def _write_book(book) -> bytes:
    from ebooklib import epub

    with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as tmp:
        epub_path = tmp.name
    try:
        epub.write_epub(epub_path, book)
        return Path(epub_path).read_bytes()
    finally:
        Path(epub_path).unlink(missing_ok=True)


def _two_chapter_epub() -> bytes:
    from ebooklib import epub

    book = epub.EpubBook()
    book.set_identifier("spine-order")
    book.set_title("Spine Order")
    book.set_language("en")
    first = epub.EpubHtml(title="First", file_name="first.xhtml", lang="en", uid="first")
    first.content = "<h1>First chapter</h1><p>Alpha text.</p>"
    second = epub.EpubHtml(title="Second", file_name="second.xhtml", lang="en", uid="second")
    second.content = "<h1>Second chapter</h1><p>Beta text.</p>"
    book.add_item(first)
    book.add_item(second)
    book.add_item(epub.EpubNcx())
    book.spine = [second, first]
    return _write_book(book)


def _opf_name(raw: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        root = etree.fromstring(zf.read("META-INF/container.xml"))
        node = root.xpath(
            "//c:rootfile[@media-type='application/oebps-package+xml']",
            namespaces={"c": "urn:oasis:names:tc:opendocument:xmlns:container"},
        )[0]
        full_path = node.get("full-path")
        for name in zf.namelist():
            if name.replace("\\", "/") == full_path:
                return name
    raise AssertionError("package document was not in the zip")


def _replace_opf(raw: bytes, new_opf: bytes) -> bytes:
    opf_name = _opf_name(raw)
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as source, zipfile.ZipFile(output, "w") as dest:
        infos = sorted(source.infolist(), key=lambda info: 0 if info.filename == "mimetype" else 1)
        for info in infos:
            data = new_opf if info.filename == opf_name else source.read(info.filename)
            replacement = zipfile.ZipInfo(filename=info.filename, date_time=info.date_time)
            replacement.compress_type = zipfile.ZIP_STORED if info.filename == "mimetype" else info.compress_type
            dest.writestr(replacement, data)
    return output.getvalue()


def _with_spine_toc(raw: bytes, toc_id: str) -> bytes:
    opf_name = _opf_name(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        opf = zf.read(opf_name)
    text = opf.decode("utf-8")
    if 'toc="' not in text:
        raise AssertionError("generated package has no spine toc id")
    text = text.replace('toc="ncx"', f'toc="{toc_id}"', 1)
    return _replace_opf(raw, text.encode("utf-8"))


def _without_ncx_file(raw: bytes) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as source, zipfile.ZipFile(output, "w") as dest:
        infos = sorted(source.infolist(), key=lambda info: 0 if info.filename == "mimetype" else 1)
        removed = False
        for info in infos:
            if info.filename.replace("\\", "/").endswith("toc.ncx"):
                removed = True
                continue
            data = source.read(info.filename)
            replacement = zipfile.ZipInfo(filename=info.filename, date_time=info.date_time)
            replacement.compress_type = zipfile.ZIP_STORED if info.filename == "mimetype" else info.compress_type
            dest.writestr(replacement, data)
    if not removed:
        raise AssertionError("generated package has no toc.ncx")
    return output.getvalue()


def _with_dangling_itemref(raw: bytes) -> bytes:
    opf_name = _opf_name(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        text = zf.read(opf_name).decode("utf-8")
    needle = "<itemref "
    if needle not in text:
        raise AssertionError("generated package has no spine item")
    text = text.replace(needle, '<itemref idref="missing-chapter" />' + needle, 1)
    return _replace_opf(raw, text.encode("utf-8"))


def _markdown(raw: bytes) -> str:
    markdown, _names = epub_bytes_to_markdown(raw)
    return markdown


def test_chapters_follow_spine_order():
    markdown = _markdown(_two_chapter_epub())
    assert "Beta text." in markdown
    assert "Alpha text." in markdown
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


def test_missing_spine_toc_id_still_reads_chapters_in_spine_order():
    raw = _with_spine_toc(_two_chapter_epub(), "missing-toc")
    from ebooklib import epub

    with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as tmp:
        tmp.write(raw)
        path = tmp.name
    try:
        try:
            epub.read_epub(path)
        except AttributeError as exc:
            assert "get_name" in str(exc)
        else:
            raise AssertionError("ebooklib should fail when the spine contents id is missing")
    finally:
        Path(path).unlink(missing_ok=True)

    markdown = _markdown(raw)
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


def test_missing_contents_file_is_skipped():
    markdown = _markdown(_without_ncx_file(_two_chapter_epub()))
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


def test_dangling_spine_item_is_skipped():
    markdown = _markdown(_with_dangling_itemref(_two_chapter_epub()))
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


_COVER_XHTML = (
    b'<?xml version="1.0" encoding="utf-8"?>'
    b'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>Cover page.</p></body></html>'
)


def _with_present_but_unresolved_contents_id(raw: bytes) -> bytes:
    """Point spine toc at a manifest id ebooklib will not keep.

    A cover property makes ebooklib store the document as a cover and drop the
    manifest id, so the contents lookup is empty even though the file is in the zip.
    """
    opf_name = _opf_name(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        text = zf.read(opf_name).decode("utf-8")
    if 'toc="ncx"' not in text:
        raise AssertionError("generated package has no ncx spine toc id")
    text = text.replace('toc="ncx"', 'toc="contents"', 1)
    item = (
        '<item id="contents" href="cover.xhtml" '
        'media-type="application/xhtml+xml" properties="cover"/>'
    )
    if "</manifest>" not in text:
        raise AssertionError("generated package has no manifest")
    text = text.replace("</manifest>", item + "</manifest>", 1)
    opf_posix = opf_name.replace("\\", "/")
    opf_dir = opf_posix.rsplit("/", 1)[0] if "/" in opf_posix else ""
    cover_name = f"{opf_dir}/cover.xhtml" if opf_dir else "cover.xhtml"
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw)) as source, zipfile.ZipFile(output, "w") as dest:
        infos = sorted(source.infolist(), key=lambda info: 0 if info.filename == "mimetype" else 1)
        for info in infos:
            data = text.encode("utf-8") if info.filename == opf_name else source.read(info.filename)
            replacement = zipfile.ZipInfo(filename=info.filename, date_time=info.date_time)
            replacement.compress_type = (
                zipfile.ZIP_STORED if info.filename == "mimetype" else info.compress_type
            )
            dest.writestr(replacement, data)
        dest.writestr(cover_name, _COVER_XHTML)
    return output.getvalue()


def test_unresolved_contents_id_is_stripped_after_get_name():
    raw = _with_present_but_unresolved_contents_id(_two_chapter_epub())
    from ebooklib import epub
    from parsers.document_parsers import prepare_epub_for_read

    with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as tmp:
        tmp.write(raw)
        path = tmp.name
    try:
        prepare_epub_for_read(path)
        package = Path(path).read_bytes()
        with zipfile.ZipFile(io.BytesIO(package)) as zf:
            opf = zf.read(_opf_name(package)).decode("utf-8")
        assert 'toc="contents"' in opf
        try:
            epub.read_epub(path)
        except AttributeError as exc:
            assert "get_name" in str(exc)
        else:
            raise AssertionError("ebooklib should fail while the contents id is still in the package")
    finally:
        Path(path).unlink(missing_ok=True)

    markdown = _markdown(raw)
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


def _mark_chapters_as_covers(raw: bytes) -> bytes:
    opf_name = _opf_name(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        text = zf.read(opf_name).decode("utf-8")
    needle = 'media-type="application/xhtml+xml"'
    if needle not in text:
        raise AssertionError("generated package has no xhtml item")
    text = text.replace(needle, needle + ' properties="cover"')
    return _replace_opf(raw, text.encode("utf-8"))


def test_cover_property_does_not_drop_chapter_text():
    markdown = _markdown(_mark_chapters_as_covers(_two_chapter_epub()))
    assert "Beta text." in markdown
    assert "Alpha text." in markdown
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")
    assert "![Cover]()" not in markdown


def _with_filename_spine_and_html_media(raw: bytes) -> bytes:
    opf_name = _opf_name(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        root = etree.fromstring(zf.read(opf_name))
    manifest = None
    spine = None
    for child in root:
        if etree.QName(child).localname == "manifest":
            manifest = child
        elif etree.QName(child).localname == "spine":
            spine = child
    if manifest is None or spine is None:
        raise AssertionError("generated package has no manifest or spine")
    href_by_id = {}
    for item in manifest:
        if etree.QName(item).localname != "item":
            continue
        if (item.get("media-type") or "") != "application/xhtml+xml":
            continue
        href_by_id[item.get("id")] = item.get("href")
        item.set("media-type", "text/html")
        item.set("id", "id-" + (item.get("id") or ""))
    for ref in spine:
        if etree.QName(ref).localname != "itemref":
            continue
        href = href_by_id.get(ref.get("idref"))
        if href:
            ref.set("idref", href)
    return _replace_opf(raw, etree.tostring(root, xml_declaration=True, encoding="utf-8"))


def test_filename_spine_and_html_media_type_still_reads_chapters():
    markdown = _markdown(_with_filename_spine_and_html_media(_two_chapter_epub()))
    assert markdown.index("Beta text.") < markdown.index("Alpha text.")


def test_keep_failed_upload_copies_beside_storage(tmp_path):
    from parsers.document_parsers import keep_failed_upload

    storage = tmp_path / "pdfs"
    storage.mkdir()
    source = storage / "job_7.epub"
    source.write_bytes(b"epub-bytes")
    kept = keep_failed_upload(str(source), str(storage))
    assert kept == str(tmp_path / "failed" / "job_7.epub")
    assert Path(kept).read_bytes() == b"epub-bytes"
    assert source.read_bytes() == b"epub-bytes"
