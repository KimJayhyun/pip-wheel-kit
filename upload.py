import hashlib
import os
import re
from pathlib import Path

import click
import requests


def parse_wheel_filename(filename: str) -> dict:
    """wheel 파일명 파싱: {name}-{version}-{python}-{abi}-{platform}.whl"""
    stem = filename[:-4]
    parts = stem.split("-")
    if len(parts) < 5:
        raise ValueError(f"wheel 파일명 형식이 잘못되었습니다: {filename}")
    return {
        "name": parts[0],
        "version": parts[1],
        "python_tag": parts[2],
    }


def parse_sdist_filename(filename: str) -> dict:
    """sdist 파일명 파싱: {name}-{version}.tar.gz"""
    stem = filename[:-7]
    match = re.match(r"^(.+?)-(\d.*)$", stem)
    if not match:
        raise ValueError(f"sdist 파일명 형식이 잘못되었습니다: {filename}")
    return {
        "name": match.group(1),
        "version": match.group(2),
    }


def upload_file(
    filepath: Path,
    endpoint: str,
    username: str | None,
    password: str | None,
    skip_existing: bool,
) -> bool:
    filename = filepath.name

    if filename.endswith(".whl"):
        meta = parse_wheel_filename(filename)
        filetype = "bdist_wheel"
        pyversion = meta["python_tag"]
    elif filename.endswith(".tar.gz"):
        meta = parse_sdist_filename(filename)
        filetype = "sdist"
        pyversion = "source"
    else:
        print(f"  ⚠️  건너뜀 (지원하지 않는 형식): {filename}")
        return False

    content = filepath.read_bytes()

    data = {
        ":action": "file_upload",
        "name": meta["name"],
        "version": meta["version"],
        "filetype": filetype,
        "pyversion": pyversion,
        "md5_digest": hashlib.md5(content).hexdigest(),
        "sha256_digest": hashlib.sha256(content).hexdigest(),
    }

    auth = (username, password) if username else None

    files = {"content": (filename, content, "application/octet-stream")}
    response = requests.post(endpoint, data=data, files=files, auth=auth)

    if response.status_code in (200, 201):
        print(f"  ✅ {filename}")
        return True
    elif response.status_code == 409 and skip_existing:
        print(f"  ⏭️  {filename} (이미 존재, 건너뜀)")
        return True
    else:
        print(f"  ❌ {filename} ({response.status_code}: {response.text[:200]})")
        return False


@click.command()
@click.option(
    "-i",
    "--input",
    "input_dir",
    default="./packages",
    show_default=True,
    type=click.Path(exists=True, file_okay=False),
    help="업로드할 wheel 파일이 있는 디렉토리",
)
@click.option(
    "-e",
    "--endpoint",
    required=True,
    help="PyPI 서버 업로드 endpoint URL (ex. http://my-pypi:8080/)",
)
@click.option(
    "-u",
    "--username",
    default=lambda: os.environ.get("PYPI_USERNAME"),
    help="사용자명 (환경변수 PYPI_USERNAME)",
)
@click.option(
    "-p",
    "--password",
    default=lambda: os.environ.get("PYPI_PASSWORD"),
    help="비밀번호 또는 API 토큰 (환경변수 PYPI_PASSWORD)",
)
@click.option(
    "--skip-existing",
    is_flag=True,
    default=False,
    help="서버에 이미 존재하는 파일 건너뜀 (HTTP 409)",
)
def upload(input_dir, endpoint, username, password, skip_existing):
    """PyPI 서버에 wheel 파일을 업로드합니다."""
    input_path = Path(input_dir)

    files = sorted(
        [f for f in input_path.iterdir() if f.suffix == ".whl" or f.name.endswith(".tar.gz")]
    )

    if not files:
        print(f"⚠️  업로드할 파일이 없습니다: {input_path}")
        return

    print(f"📡 Endpoint: {endpoint}")
    print(f"📁 Input: {input_path}")
    print(f"📦 파일 수: {len(files)}\n")

    success, failed = 0, 0
    for filepath in files:
        result = upload_file(filepath, endpoint, username, password, skip_existing)
        if result:
            success += 1
        else:
            failed += 1

    print(f"\n✅ 완료: {success}개 성공" + (f", {failed}개 실패" if failed else ""))
