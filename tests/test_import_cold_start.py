"""Cold-start import checks for the public rosettes package."""

from __future__ import annotations

import subprocess
import sys


def _run_isolated(code: str) -> subprocess.CompletedProcess[str]:
    """Run code in a fresh interpreter so pytest's own imports cannot leak in."""
    return subprocess.run(
        [sys.executable, "-c", code],
        check=False,
        capture_output=True,
        text=True,
    )


class TestImportColdStart:
    """`import rosettes` should stay cheap until parallel APIs are used."""

    def test_import_rosettes_does_not_load_concurrent_futures(self) -> None:
        """Importing the package must not pull in concurrent.futures."""
        result = _run_isolated(
            "import sys\n"
            "import rosettes\n"
            "loaded = [name for name in sys.modules if name == 'concurrent.futures' "
            "or name.startswith('concurrent.futures.')]\n"
            "assert not loaded, loaded\n"
        )
        assert result.returncode == 0, result.stderr

    def test_highlight_does_not_load_concurrent_futures(self) -> None:
        """The common highlight() path must not import concurrent.futures."""
        result = _run_isolated(
            "import sys\n"
            "from rosettes import highlight\n"
            "highlight('x = 1', 'python')\n"
            "loaded = [name for name in sys.modules if name == 'concurrent.futures' "
            "or name.startswith('concurrent.futures.')]\n"
            "assert not loaded, loaded\n"
        )
        assert result.returncode == 0, result.stderr

    def test_highlight_many_large_batch_loads_concurrent_futures(self) -> None:
        """Parallel batches still import ThreadPoolExecutor on first use."""
        result = _run_isolated(
            "import sys\n"
            "from rosettes import highlight_many\n"
            "items = [('x = 1', 'python')] * 8\n"
            "results = highlight_many(items)\n"
            "assert len(results) == 8\n"
            "assert 'concurrent.futures' in sys.modules\n"
        )
        assert result.returncode == 0, result.stderr
