# Working in this repository

Read [project context](docs/PROJECT_CONTEXT.md) and [inventory](docs/DATA_INVENTORY.md) first. Check [lineage](docs/DATA_PIPELINE.md) and [readiness](docs/DATA_READINESS.md) before changing scope. Phase 0 ends at documentation and configuration. Wait for a new instruction before analysis, feature creation, training or site work.

- Resolve aliases in `config/data_paths.local.yaml` relative to its `data_root`. For a new machine copy the example locally and set the root. Use the catalog for other relative paths. Keep machine paths out of source.
- The external practicum tree is read-only. This repository lives inside it. Exclude the repository from future scans. Never run old notebooks in place, change research outputs or overwrite originals.
- Never copy or commit large datasets without explicit approval. Keep local settings, credentials, operational records, free text and sensitive outputs private. Check staged paths and content before any authorized Git operation. An existing app asset is not publication permission.
- Record changes to datasets, aliases, definitions and pipeline decisions in the catalog and docs. Separate verified file checks, code evidence, assumptions and future work. Preserve file IDs across updates.
