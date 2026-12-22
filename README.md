# MAX Autonomous Software Factory

**MAX: FROM IDEA TO UPLOAD™**

An independent autonomous software manufacturing enterprise designed to manufacture, qualify, package and deliver complete software products across five production tiers.

Governing principle:

ONE IDEA → ONE PRODUCT REPOSITORY → ONE MANUFACTURING LIFECYCLE → ONE FINISHED PRODUCT.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:29a6ce8dc0440c90d0fd97c286492e915e9c48f37a7e62ca0df9eca2a0a273e8 -->

## Developer setup

Requires Python 3.11 or newer; no packages or external services are required.
From the repository root:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The baseline configuration is `config/factory.json`. To load it in your own
Python process, pass a path and an environment mapping explicitly:

```python
import os
from pathlib import Path
from factory.core.config import load_config

config = load_config(Path("config/factory.json"), os.environ)
```

Use `PYTHONPATH=src` when running code from this checkout. Optional
`FACTORY_ID` and `FACTORY_MAX_REPAIR_ATTEMPTS` environment variables
override their file values. The latter must be a non-negative decimal integer.
No secrets are needed. See [architecture](docs/architecture.md) and
[decisions](docs/decisions.md) for scope and open questions.


<!-- /coderabbit-ai-generated:v1 -->
