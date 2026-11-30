Beta-testing launcher for udriver
=================================

These files run ``udriver`` straight from a source checkout with
`uv <https://docs.astral.sh/uv/>`_, for testing before a release. They are
not installed with the package.

``udriver-beta``
    Runs ``uv run scripts/udriver`` from the checkout. Output goes to
    ``~/.udriver/launcher.log``; if udriver fails, a dialog says so.

``install-udriver-launcher``
    Adds a "udriver (beta)" launcher to the applications menu and the
    desktop (written for Xfce, but works on any freedesktop.org desktop).

Setup, on the Linux box::

    git clone https://github.com/HiPERCAM/hcam-drivers.git
    cd hcam-drivers
    git switch udriver_port
    uv sync                           # check this works before going on
    contrib/install-udriver-launcher

``uv sync`` needs the ``[tool.uv.sources]`` entry in ``pyproject.toml``
pointing at the hcam_widgets branch until hcam_widgets 2.0.0 is on PyPI.

Run ``contrib/install-udriver-launcher`` again if the checkout is moved, and
``contrib/install-udriver-launcher --uninstall`` to remove the launcher.
