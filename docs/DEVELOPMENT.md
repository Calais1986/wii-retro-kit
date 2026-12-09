# Development and maintenance

Read [architecture](ARCHITECTURE.md) before modifying the installer.

## Repository rules

One permanent main branch, one current public release, two platform ZIPs. Preserve history and immutable assets. Documentation-only commits do not require new versions. README is the overview; USER-GUIDE.md is the detailed tutorial. Keep Wii binaries and personal SD packages out of Git and public CI artifacts.

## Implementation priorities

One Python/Tkinter implementation, Windows BAT with official bundled runtime, Linux/macOS system Python. Current v0.5.3: four pinned official releases, five OSC entries. Approved next design: developer-first sources, reviewed OSC fallback, one manifest with versions, hashes, source alternatives and layouts. Stabilize the nine apps before adding arcade scope. Preserve GUI recovery, offline inputs, streaming to upstream/, cleanup, validation and staging. Do not bypass automatic-download checksum failures.

## Tests

```sh
python -m unittest -v
python packaging/test_offline_fixture.py /path/to/new/fixture
python installer.py --local /path/to/new/fixture --zip /path/to/new/output.zip
```

Fixtures are synthetic, not actual Wii programs. Test each adapter and failure path deterministically, then live sources individually. Hardware/controller testing is separate.

## Release process

Current workflow .github/workflows/test-source.yml triggers on main pushes and manual dispatch, is pinned to v0.5.3, and does not replace existing release assets. Unit tests, offline fixtures on all platforms and Windows GUI smoke test are required. Live diagnostics use continue-on-error: inspect logs, not just green job status. Publish only after required gates pass. Windows packaging builds official embedded Python plus matching Tk; Linux/macOS uses git archive excluding BAT/runtime. Verify two asset links before retiring previous public release pages. See [checklist](RELEASE-CHECKLIST.md).

Arcade research is archived in [arcade-research.md](arcade-research.md) and [arcade-candidates.json](arcade-candidates.json), not active configuration.
