import os
from pathlib import Path

import click
import requests

from upload import parse_wheel_filename, parse_sdist_filename


def delete_package(url: str, username: str | None, password: str | None) -> bool:
    auth = (username, password) if username else None
    response = requests.delete(url, auth=auth)

    if response.status_code in (200, 204):
        return True
    elif response.status_code == 404:
        return None  # 없는 항목
    else:
        raise requests.HTTPError(f"{response.status_code}: {response.text[:200]}")


def collect_packages_from_dir(input_path: Path) -> list[tuple[str, str]]:
    """디렉토리의 wheel/sdist 파일에서 (name, version) 목록을 중복 없이 추출합니다."""
    seen = set()
    packages = []

    for filepath in sorted(input_path.iterdir()):
        filename = filepath.name
        try:
            if filename.endswith(".whl"):
                meta = parse_wheel_filename(filename)
            elif filename.endswith(".tar.gz"):
                meta = parse_sdist_filename(filename)
            else:
                continue
        except ValueError:
            print(f"  ⚠️  파일명 파싱 실패, 건너뜀: {filename}")
            continue

        normalized_name = meta["name"].replace("_", "-").lower()
        key = (normalized_name, meta["version"])
        if key not in seen:
            seen.add(key)
            packages.append(key)

    return packages


@click.command()
@click.option(
    "-e",
    "--endpoint",
    required=True,
    help="삭제 URL 템플릿 (ex. http://localhost:3000/api/v1/packages/admin/pypi/{name}/{version})",
)
@click.option(
    "-i",
    "--input",
    "input_dir",
    default="./packages",
    show_default=True,
    type=click.Path(exists=True, file_okay=False),
    help="wheel 파일이 있는 디렉토리",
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
    help="비밀번호 또는 Access Token (환경변수 PYPI_PASSWORD)",
)
def delete(endpoint, input_dir, username, password):
    """디렉토리의 wheel 파일 목록을 기반으로 PyPI 서버에서 패키지를 삭제합니다."""
    packages = collect_packages_from_dir(Path(input_dir))

    if not packages:
        print("⚠️  삭제할 패키지가 없습니다.")
        return

    print(f"🗑️  Endpoint: {endpoint}")
    print(f"📦 삭제 대상: {len(packages)}개\n")

    success, skipped, failed = 0, 0, 0
    for name, version in packages:
        url = endpoint.format(name=name, version=version)
        try:
            result = delete_package(url, username, password)
            if result is None:
                print(f"  ⚠️  {name}=={version} (서버에 없음, 건너뜀)")
                skipped += 1
            else:
                print(f"  ✅ {name}=={version}")
                success += 1
        except requests.HTTPError as e:
            print(f"  ❌ {name}=={version} ({e})")
            failed += 1

    summary = f"\n✅ 완료: {success}개 성공"
    if skipped:
        summary += f", {skipped}개 건너뜀"
    if failed:
        summary += f", {failed}개 실패"
    print(summary)
