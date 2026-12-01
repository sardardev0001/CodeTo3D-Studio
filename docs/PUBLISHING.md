# Publish to GitHub (owner-controlled)
This source archive does not include a `.git` directory or configure a remote. Review the files and proposed MIT license before publishing. Keep the original private toolkit outside the repository. Create an empty GitHub repository named `CodeTo3D-Studio` (do not initialize with README/license). Start private if you want to validate CI before making it public.

From the extracted root, using PowerShell or a terminal:

```sh
git init -b main
git add .
git status --short
git diff --cached --stat
git commit -m "feat: publish CodeTo3D Studio public preview v0.1.1"
git remote add origin https://github.com/YOUR_USERNAME/CodeTo3D-Studio.git
git push -u origin main
```

Replace YOUR_USERNAME with your actual account. If working from an existing repository, inspect its existing history/remotes instead of initializing or overwriting it. Never force-push an existing repository. GitHub authentication is handled through your normal Git credential flow; do not paste credentials into files.

In Actions, confirm Core CI for all matrix jobs. Run Optional studio verification and Dependency audit manually. Review and commit valid npm lockfiles only after dependencies resolve and compile. Do not mark untested engine integrations or binaries as stable. If core CI passes and license is approved, create a **pre-release**, e.g. `v0.1.1`:

```sh
git tag -a v0.1.1 -m "CodeTo3D Studio public preview"
git push origin v0.1.1
```

In GitHub Releases, select the tag, check **Set as a pre-release**, describe the limitations from RELEASE_STATUS.md and publish source only. Do not upload an unvalidated Windows installer. Enable private vulnerability reporting, restrict workflow permissions, and consider protecting the main branch.
