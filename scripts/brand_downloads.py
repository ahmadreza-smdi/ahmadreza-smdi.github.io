"""Inspect public text resources, vCards, PDFs and archived documents without executing their contents."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import stat
import subprocess
import zipfile
from check_internal_links import protected

TEXT = {
    ".txt",
    ".md",
    ".csv",
    ".tsv",
    ".json",
    ".vcf",
    ".html",
    ".xml",
    ".yaml",
    ".yml",
    ".py",
    ".js",
    ".mjs",
    ".cjs",
    ".css",
    ".toml",
    ".rst",
}


PROFILE_KIT = "assets/profile/ahmadreza-samadi-profile-kit.zip"
PROFILE_BIO = "ahmadreza-samadi-bio.txt"
PROFILE_CARD = "ahmadreza-samadi.vcf"
# These three files have no loose equivalent in the site. Pin the reviewed artwork.
PROFILE_PNGS = {
    "ahmadreza-samadi-portrait.png": "893862ee7972a34cab50a178577f135faeccbeae400824631a720e16d708518a",
    "ahmadreza-samadi-mark-azure.png": "7c121e4325224f5e2e5a521a31f603973af61d445c7a92ac83f69929f72e3a8b",
    "ahmadreza-samadi-mark-white.png": "0f4c83e3662bd699a23df7b598771972ff56b1f38790f423cdd8aeb283984fdb",
}


def check_profile_kit(root, lead):
    """Check the six permitted resources against public sources without extracting the ZIP."""
    archive = root / PROFILE_KIT
    mark = "ahmadreza-samadi-mark-azure.svg"
    sources = {
        PROFILE_BIO: archive.parent / PROFILE_BIO,
        PROFILE_CARD: archive.parent / PROFILE_CARD,
        mark: root / "assets/brand" / mark,
    }
    for path in [archive, *sources.values()]:
        if not path.is_file() or path.resolve() != path.absolute():
            raise ValueError("Missing or linked profile resource " + path.name)
    bio = sources[PROFILE_BIO].read_text(encoding="utf-8")
    brand = bio.split("\nBRAND LINE\n\n")
    if len(brand) != 2 or not brand[1].startswith(lead):
        raise ValueError("The public biography needs the approved brand line")
    names = set(sources) | set(PROFILE_PNGS)
    with zipfile.ZipFile(archive) as bundle:
        items = bundle.infolist()
        if len(items) != len(names) or set(bundle.namelist()) != names:
            raise ValueError("Expected each of the six approved profile resources exactly once")
        if bundle.comment:
            raise ValueError("Unexpected archive comment in the profile kit")
        for item in items:
            name = item.filename
            if (
                item.orig_filename != name or item.comment or item.extra
                or item.flag_bits & 1 or item.file_size > 2_000_000
                or stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG)
            ):
                raise ValueError("Unexpected metadata or file type for " + name)
            data = bundle.read(item)
            if name in sources:
                if data != sources[name].read_bytes():
                    raise ValueError("Profile kit differs from the standalone " + name)
            elif sha256(data).hexdigest() != PROFILE_PNGS[name]:
                raise ValueError("Profile kit artwork changed in " + name)


def pdf_text(data):
    try:
        from pypdf import PdfReader
    except ImportError:
        yield subprocess.check_output(["pdftotext", "-", "-"], input=data).decode(
            "utf-8"
        )
        yield subprocess.check_output(["pdfinfo", "-url", "-"], input=data).decode(
            "utf-8"
        )
        return
    reader = PdfReader(BytesIO(data))
    for page in reader.pages:
        yield page.extract_text() or ""
        for ref in page.get("/Annots", []):
            obj = ref.get_object()
            action = obj.get("/A", {})
            if action and action.get("/URI"):
                yield str(action["/URI"])


def documents(path, data, depth=0):
    ext = Path(path).suffix.lower()
    if ext == ".pdf":
        yield path, "\n".join(pdf_text(data))
    elif ext in (".zip", ".xlsx"):
        with zipfile.ZipFile(BytesIO(data)) as bundle:
            for entry in bundle.infolist():
                if entry.is_dir():
                    continue
                name = Path(entry.filename)
                if protected(name) or ".." in name.parts or name.is_absolute():
                    raise ValueError("archive member requires private review")
                if name.suffix.lower() not in TEXT | {".pdf", ".zip", ".xlsx"}:
                    continue
                if depth >= 4 or entry.file_size > 64_000_000:
                    raise ValueError("archive exceeds review limits")
                yield from documents(
                    path + "!" + entry.filename, bundle.read(entry), depth + 1
                )
    elif ext in TEXT:
        yield path, data.decode("utf-8-sig", errors="replace")


def downloads(root):
    folders = ["assets", "studies", "tools"]
    paths = set(root.glob("llms*.txt"))
    for directory in folders:
        for p in (root / directory).rglob("*"):
            if p.is_symlink() or not p.is_file() or protected(p.relative_to(root)):
                continue
            if p.suffix.lower() in (".zip", ".xlsx", ".vcf", ".pdf") or (
                p.suffix.lower() == ".txt"
                and (
                    "profile" in p.parts
                    or "downloads" in p.parts
                    or "resources" in p.parts
                )
            ):
                paths.add(p)
    for p in sorted(paths):
        yield p.relative_to(root).as_posix(), p
