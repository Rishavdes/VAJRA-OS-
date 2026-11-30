# CI notes — and how to push workflow files

## Why upstream Bruce's workflows are not in this repo

Bruce ships five GitHub Actions workflows that build **every** upstream env
(`PR_All_envs.yml`, `PR_check.yml`, `buil_parallel.yml`, `issue_handler.yml`,
`manual_build_sel_env.yml`). None of them target `vajra-s3`, and they make a plain
`git push` fail for any token without the `workflow` scope:

```
! [remote rejected] main -> main (refusing to allow a Personal Access Token to
  create or update workflow `.github/workflows/PR_All_envs.yml` without `workflow` scope)
```

They are listed in `.gitignore` and therefore not tracked. If you cloned this repo
locally they are still on disk under `.github/workflows/`.

## Giving a token the `workflow` scope

Fine-grained tokens (**Settings → Developer settings → Personal access tokens →
Fine-grained tokens**) cannot be given `workflow` at all — that scope only exists on
classic tokens. Use a classic token:

1. GitHub → your avatar → **Settings**
2. Left sidebar, bottom → **Developer settings**
3. **Personal access tokens** → **Tokens (classic)**
4. **Generate new token (classic)**
5. Note: `vajra-os push`. Expiration: 90 days is fine.
6. Tick these scopes:
   - `repo` — the whole block (repo status, repo_deployment, public_repo, repo:invite, security_events)
   - **`workflow`** — this is the one that is missing right now
7. **Generate token**, copy the `ghp_…` string immediately (it is shown once).

Then either push normally, or store it once:

```sh
git remote set-url origin https://<TOKEN>@github.com/Rishavdes/VAJRA-OS-.git
git push origin main
```

**Keep the token out of the repo.** Never commit it, never paste it into a file that
gets pushed. If one leaks, revoke it at the same Settings page — a leaked `ghp_`
token with `repo` scope can rewrite your repository.

## Drop-in vajra-s3 build workflow

`.github/workflows/build.yml`:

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

Roughly 7 minutes cold, 90 seconds with a warm PlatformIO cache.

## Local build is the supported path

`pio run -e vajra-s3` is what produces the shipped binary. CI is a convenience, not a
requirement. On a 2 GB machine the LTO link step gets killed with signal 9 — add a
4 GB swapfile first.
