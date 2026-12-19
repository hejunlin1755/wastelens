# WasteLens Report — knolo-core (real OSS benchmark)

- **Efficiency Score**: **30/100 (Grade F)**
- **Total Size**: 32.2 MB (1962 files)
- **Measurable Waste**: **19.4 MB (60.43%)** across 185 findings
- **Duplicate Groups**: 111 (480.9 KB wasted)

## Annual Impact if Eliminated (500 clones/CI runs per month)

- **Bandwidth Saved**: 113.953 GB/year
- **Energy Saved**: 6.837 kWh/year
- **Carbon Avoided**: 2.393 kg CO₂e/year
- **Est. Egress Cost Saved**: $10.26/year

## Top Waste Sources

| Severity | Category | Wasted | Path | Action |
| :--- | :--- | ---: | :--- | :--- |
| **HIGH** | Oversized File | 9.5 MB | `experiments/kar-theory/results/results.json` | Compress, convert to WebP/AVIF, or move to Git LFS / CDN / Releases. |
| **HIGH** | Oversized File | 7.0 MB | `experiments/kar-theory/fixtures/instances.json` | Compress, convert to WebP/AVIF, or move to Git LFS / CDN / Releases. |
| **MEDIUM** | Oversized File | 2.0 MB | `experiments/kar-semantics/results/results.json` | Compress, convert to WebP/AVIF, or move to Git LFS / CDN / Releases. |
| **MEDIUM** | Duplicate Blobs | 127.0 KB | `packages/core-rust/src/lib.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/lib.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 57.7 KB | `packages/core-python/src/knolo/__pycache__/v5.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 55.3 KB | `packages/core-python/tests/__pycache__/test_v5.cpython-312-pytest-9.2.0.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 43.8 KB | `packages/core-python/tests/__pycache__/test_kar_kite.cpython-312-pytest-9.2.0.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 39.1 KB | `packages/core-python/src/knolo/__pycache__/kar_model.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 38.9 KB | `packages/core-python/src/knolo/__pycache__/kar_session.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 36.8 KB | `packages/core-rust/src/kar/session.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/kar/session.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 33.1 KB | `packages/core-python/tests/__pycache__/test_runtime.cpython-312-pytest-9.2.0.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 31.8 KB | `packages/core-rust/src/kar/model.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/kar/model.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 30.0 KB | `packages/core-python/src/knolo/__pycache__/kite.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 29.8 KB | `packages/core-rust/src/kite/mod.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/kite/mod.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Duplicate Blobs | 26.3 KB | `packages/core-rust/tests/fixtures/kite-v1/cases.json` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/tests/fixtures/kite-v1/cases.json` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 26.2 KB | `packages/core-python/tests/__pycache__/test_v5.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 25.5 KB | `packages/core-python/src/knolo/__pycache__/kar_cover.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 22.1 KB | `packages/core-python/src/knolo/__pycache__/jsoncanon.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 20.0 KB | `packages/core-rust/src/kar/cover.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/kar/cover.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 19.5 KB | `packages/core-python/src/knolo/__pycache__/runtime.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 18.5 KB | `examples/atomic_agents/__pycache__/test_atomic_agents_knolo.cpython-312-pytest-9.2.0.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 16.9 KB | `packages/icp-canister/src/lib.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-icp-canister/src/lib.rs` instead of storing a duplicate copy. |
| **MEDIUM** | Cache & Temp Artifacts | 16.6 KB | `packages/core-python/tests/__pycache__/test_kar_kite.cpython-312.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Cache & Temp Artifacts | 15.5 KB | `examples/griptape/__pycache__/test_griptape_knolo.cpython-312-pytest-9.2.0.pyc` | Delete locally and add pattern to .gitignore. |
| **MEDIUM** | Duplicate Blobs | 14.3 KB | `packages/core-rust/src/kar/json.rs` | Reference `packages/cli/templates/icp-knowledge-canister/canisters/knolo-core-rust/src/kar/json.rs` instead of storing a duplicate copy. |
