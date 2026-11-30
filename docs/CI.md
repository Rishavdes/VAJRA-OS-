# CI notes

Bruce ships five GitHub Actions workflows that build **every** upstream env
(`PR_All_envs.yml`, `PR_check.yml`, `buil_parallel.yml`, `issue_handler.yml`,
`manual_build_sel_env.yml`). None of them target `vajra-s3`, and they make a plain
`git push` fail for any token that does not carry the `workflow` scope:

```
! [remote rejected] main -> main (refusing to allow a Personal Access Token to
  create or update workflow `.github/workflows/PR_All_envs.yml` without `workflow` scope)
```

They are therefore **removed from git** (listed in `.gitignore`) but still on disk under
`.github/workflows/` if you cloned this locally.

## Build it yourself in CI

Create `.github/workflows/build.yml` with this, and the repo owner's token must have
`workflow` scope to push it:

```yaml
name: build
on: [push, workflow_dispatch]
jobs:
  vajra-s3:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install platformio
      - run: pio run -e vajra-s3
      - uses: actions/upload-artifact@v4
        with:
          name: VAJRA_OS_vajra-s3
          path: .pio/build/vajra-s3/firmware.bin
```

A build takes about 7 minutes cold, 90 seconds with the PlatformIO cache warm.

## Local build is the supported path

`pio run -e vajra-s3` is what actually produces the shipped binary. CI here is a
convenience, not a requirement. On a 2 GB machine the LTO link step gets killed with
signal 9 — add a 4 GB swapfile first.
