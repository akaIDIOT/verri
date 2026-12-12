# Test Repositories

The repositories used in testing are snapshots of the same test repository, archived in various states to test the
behaviour of verri's git components:

```plain
    2026-04-27
               00-no-repository.tar.gz
               01-init-no-commits.tar.gz
●      2de5e2d 02-initial-commit.tar.gz
● ╮    eb9a1ee 03-two-commits.tar.gz
│ ●    d1a9df9 04-feature-branch.tar.gz
│ ●    07319e1 05-feature-branch-two-commits.tar.gz
● ╯    f586083 06-merge-feature-branch.tar.gz
│              07-dirty.tar.gz
●      8ffcba0 08-authored-2001.tar.gz
│              12-detached-head.tar.gz
│   2026-06-10
●      f5a0194 09-new-commit-date.tar.gz
│              10-clone-depth-1.tar.gz
│              11-clone-depth-3.tar.gz
```
