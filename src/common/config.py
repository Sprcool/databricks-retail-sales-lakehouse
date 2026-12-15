"""Environment-aware naming helpers.

Everything that differs between environments (catalog, landing location) lives in
Config and is passed in from job parameters / bundle variables. No other module
should hardcode a catalog, schema path or host.
"""
from dataclasses import dataclass

# Schemas that hold tables. Landing files live in a volume, not in these schemas.
SCHEMAS = ("bronze", "silver", "gold", "ref", "ops", "governance")


@dataclass(frozen=True)
class Config:
    catalog: str        # e.g. retail_dev, retail_test, retail_prod
    landing_root: str   # e.g. /Volumes/retail_dev/landing/raw (Free Edition) or an abfss:// path (Azure)

    def __post_init__(self):
        if not self.catalog or not self.landing_root:
            raise ValueError("catalog and landing_root must be non-empty")

    def table(self, schema: str, name: str) -> str:
        """Fully qualified table name, e.g. retail_dev.silver.sales."""
        if schema not in SCHEMAS:
            raise ValueError(f"unknown schema '{schema}', expected one of {SCHEMAS}")
        return f"{self.catalog}.{schema}.{name}"

    def landing_path(self, source: str) -> str:
        """Landing folder for one source, always with a single trailing slash."""
        return f"{self.landing_root.rstrip('/')}/{source.strip('/')}/"