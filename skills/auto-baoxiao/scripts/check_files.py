"""Offline, read-only receipt inventory. No inbox access or archive extraction."""
import argparse
import hashlib
import io
import json
import ntpath
import re
import stat
import sys
import zipfile
import zlib
from pathlib import Path, PureWindowsPath

from audit import unique

MIB = 1024 * 1024
LIMIT = 32 * MIB
TYPES = {".pdf", ".zip", ".ofd", ".xml", ".png", ".jpg", ".jpeg"}


def allowed(name):
    # Accept single filenames on either platform. No paths or alternate data streams.
    if not isinstance(name, str) or not name.isprintable() or name != name.strip():
        return False
    reserved = ntpath.isreserved(name) if hasattr(ntpath, "isreserved") else PureWindowsPath(name).is_reserved()
    return (not reserved and not re.search(r'[/\\:<>|"?*]', name)
            and Path(name).suffix.lower() in TYPES)


def problem(data, suffix):
    if not data:
        return "空文件"
    if len(data) > LIMIT:
        return "大文件，需人工核对"
    if suffix == ".pdf":
        if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
            return "PDF 首尾异常，请检查下载结果"
    elif suffix in (".zip", ".ofd"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                members = archive.infolist()
                if not any(m.file_size and not m.is_dir() for m in members):
                    return "压缩包无有效内容"
                if (len(members) > 256 or sum(m.file_size for m in members) > 4 * LIMIT
                        or len({m.filename for m in members}) != len(members)):
                    return "压缩包超限或重名，需人工核对"
                for m in members:
                    path = PureWindowsPath(m.filename)
                    if (path.anchor or ".." in path.parts or ":" in m.filename
                            or stat.S_ISLNK(m.external_attr >> 16) or m.flag_bits & 1
                            or m.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                        return "压缩包路径、加密或格式需人工核对"
                if archive.testzip() is not None:
                    return "压缩包校验失败"
        except (OSError, RuntimeError, ValueError, EOFError, zipfile.BadZipFile, zlib.error):
            return "压缩包无法校验"
    return None


def inventory(manifest):
    if manifest.is_symlink() or not manifest.is_file() or manifest.stat().st_size > MIB:
        raise ValueError
    files = json.loads(manifest.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(files, dict) or not files or len(files) > 500:
        raise ValueError
    if not all(re.fullmatch(r"F[0-9]{1,5}", ref) and allowed(name) for ref, name in files.items()):
        raise ValueError
    folder = manifest.resolve().parent
    passed, issues, hashes = [], {}, {}
    for ref, name in files.items():
        path = folder / name
        try:
            if path.is_symlink() or not path.is_file() or path.resolve().parent != folder:
                issues[ref] = "缺件或非本目录普通文件"
                continue
            with path.open("rb") as stream:
                data = stream.read(LIMIT + 1)
        except (OSError, RuntimeError, ValueError):
            issues[ref] = "无法读取"
            continue
        reason = problem(data, path.suffix.lower())
        if reason:
            issues[ref] = reason
            continue
        digest = hashlib.sha256(data).digest()
        if digest in hashes:
            issues[ref] = "与 " + hashes[digest] + " 内容相同，请核对关联"
        else:
            hashes[digest] = ref
            passed.append(ref)
    return {"清单项数": len(files), "初检无异常": passed, "待核": issues,
            "范围": "只检查列出的文件。未验真、未核票面、未确认可读性或材料齐全。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.manifest)
    except (OSError, RuntimeError, ValueError):
        print("请核对本地清单、文件名和权限，未完成检查。", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result["待核"] else 0


if __name__ == "__main__":
    sys.exit(main())
