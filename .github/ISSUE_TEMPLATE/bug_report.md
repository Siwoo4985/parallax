---
name: Bug report
about: Something in Parallax behaves incorrectly
title: "[bug] "
labels: bug
---

**What happened**
A clear description of the bug.

**Minimal repro**
Ideally against the **mock panel** so it runs without keys:

```python
from parallax import Parallax, Panel
from parallax.providers import MockProvider
# ...
```

**Expected vs actual**
- Expected:
- Actual:

**Environment**
- Parallax version:
- Python version:
- OS:

**Ledger (if relevant)**
Paste the `--json` ledger, with any sensitive claim text redacted.
