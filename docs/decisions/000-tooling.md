# 000 — Dependency and environment management

**Chose:** uv, with `pyproject.toml` for declared dependencies and a committed `uv.lock`.
**Rejected:** pip + venv + `requirements.txt` (pip freeze), and Poetry.
**Why:** The service runs locally, in Docker, in CI and on Azure, so all four must have
identical dependencies. `uv.lock` pins every package, including transitive ones, with
hashes, and `uv sync` reproduces it exactly. `pip freeze` only snapshots whatever is
installed and doesn't separate direct from transitive dependencies. Poetry offers the
same model, but uv is much faster, which shortens Docker and CI builds, and it also
manages the Python version.