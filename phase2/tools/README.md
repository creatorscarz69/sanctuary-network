# Phase Two accessibility audit tools

Optional, local tools for the agent-run accessibility audit. They are not required to run the prototype.

```bash
npm install --prefix phase2/tools
python3 phase2/prototype/server.py --port 8765
node phase2/tools/audit-a11y.js
```

`node_modules` and the JSON result file are not committed. See [../ACCESSIBILITY_REPORT.md](../ACCESSIBILITY_REPORT.md).
