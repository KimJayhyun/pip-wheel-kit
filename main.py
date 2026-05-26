import ensurepip
import subprocess
import sys


def ensure_pip():
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"], check=True, capture_output=True
        )
    except subprocess.CalledProcessError:
        print("pip not found, installing...")
        ensurepip.bootstrap(upgrade=True)
        print("pip installed!")


def ensure_dependencies():
    for pkg in ["click", "requests"]:
        try:
            __import__(pkg)
        except ImportError:
            print(f"{pkg} not found, installing...")
            subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)


def main():
    ensure_pip()
    ensure_dependencies()

    import click
    from download import download
    from upload import upload
    from delete import delete

    @click.group()
    def cli():
        """pip wheel kit - wheel 파일 다운로드 및 업로드 도구"""
        pass

    cli.add_command(download)
    cli.add_command(upload)
    cli.add_command(delete)
    cli()


if __name__ == "__main__":
    main()
