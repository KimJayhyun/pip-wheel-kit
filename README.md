# pip-wheel-kit

여러 플랫폼의 wheel 파일을 다운로드하고, private PyPI 서버에 업로드/삭제하는 CLI 도구입니다.

## Requirements

- Python 3.11+
- uv (recommended)

## Installation

```bash
uv sync
```

---

## Commands

### `download` — wheel 파일 다운로드

여러 플랫폼의 wheel 파일을 로컬 디렉토리에 다운로드합니다.

```bash
python main.py download [OPTIONS] [PACKAGES]...
```

| Option | Default | Description |
|--------|---------|-------------|
| `-r, --requirements` | None | requirements.txt 경로 |
| `-o, --output` | `./packages` | 다운로드 디렉토리 |
| `-p, --platform` | win_amd64, manylinux2014_x86_64 | 플랫폼 지정 (여러 번 사용 가능) |
| `-v, --python-version` | None | Python 버전 (ex. `313`) |
| `--no-pure` | False | pure Python wheel 다운로드 건너뜀 |

**Examples**

```bash
# requirements.txt 기반 다운로드 (기본 플랫폼: win_amd64 + manylinux2014_x86_64)
python main.py download -r requirements.txt

# 특정 패키지 직접 지정
python main.py download requests==2.31.0 numpy==1.26.0

# Python 버전 지정
python main.py download -r requirements.txt -v 313

# 플랫폼 직접 지정
python main.py download -r requirements.txt -p win_amd64 -p manylinux2014_x86_64

# 출력 디렉토리 지정
python main.py download -r requirements.txt -o ./my-packages
```

---

### `upload` — PyPI 서버에 업로드

디렉토리 내의 wheel / sdist 파일을 PyPI 서버에 업로드합니다.

```bash
python main.py upload [OPTIONS]
```

| Option | Default | Description |
|--------|---------|-------------|
| `-i, --input` | `./packages` | 업로드할 파일이 있는 디렉토리 |
| `-e, --endpoint` | 필수 | PyPI 서버 업로드 endpoint URL |
| `-u, --username` | `$PYPI_USERNAME` | 사용자명 |
| `-p, --password` | `$PYPI_PASSWORD` | 비밀번호 또는 Access Token |
| `--skip-existing` | False | 이미 존재하는 파일 건너뜀 (HTTP 409) |

인증 정보는 환경변수로도 전달할 수 있습니다.

```bash
set PYPI_USERNAME=admin
set PYPI_PASSWORD=your_token
```

**Endpoint 형식 (서버별)**

| 서버 | Endpoint |
|------|----------|
| Gitea | `http://{host}:{port}/api/packages/{owner}/pypi` |
| devpi | `http://{host}:{port}/{user}/{index}/` |
| pypiserver | `http://{host}:{port}/` |

**Examples**

```bash
# Gitea
python main.py upload -e http://localhost:3000/api/packages/admin/pypi -u admin -p {token}

# 디렉토리 지정
python main.py upload -e http://localhost:3000/api/packages/admin/pypi -i ./my-packages -u admin -p {token}

# 이미 존재하는 파일 건너뜀
python main.py upload -e http://localhost:3000/api/packages/admin/pypi -u admin -p {token} --skip-existing
```

---

### `delete` — PyPI 서버에서 패키지 삭제

디렉토리 내의 wheel 파일명을 파싱하여 PyPI 서버에서 해당 패키지를 삭제합니다.  
같은 패키지의 여러 플랫폼 wheel이 있어도 `(name, version)` 기준으로 중복 제거 후 1번만 삭제합니다.

```bash
python main.py delete [OPTIONS]
```

| Option | Default | Description |
|--------|---------|-------------|
| `-i, --input` | `./packages` | wheel 파일이 있는 디렉토리 |
| `-e, --endpoint` | 필수 | 삭제 URL 템플릿 (`{name}`, `{version}` 치환자 포함) |
| `-u, --username` | `$PYPI_USERNAME` | 사용자명 |
| `-p, --password` | `$PYPI_PASSWORD` | 비밀번호 또는 Access Token |

**Endpoint 템플릿 형식 (서버별)**

| 서버 | Endpoint 템플릿 |
|------|----------------|
| Gitea | `http://{host}:{port}/api/v1/packages/{owner}/pypi/{name}/{version}` |
| devpi | `http://{host}:{port}/{user}/{index}/{name}/{version}` |

**Examples**

```bash
# Gitea — packages 디렉토리 기반 일괄 삭제
python main.py delete \
  -e "http://localhost:3000/api/v1/packages/admin/pypi/{name}/{version}" \
  -u admin -p {token}

# 디렉토리 직접 지정
python main.py delete \
  -e "http://localhost:3000/api/v1/packages/admin/pypi/{name}/{version}" \
  -i ./my-packages \
  -u admin -p {token}
```
