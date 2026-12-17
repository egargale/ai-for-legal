# Official Legal MCP supply-chain record

- Imported from AutoClaw commit `929618bfd8cbd07b792fee5dca5f8cb267173ff9`.
- Providers: `legal-us-federal@1.2.0`, `legal-eu-official@1.0.0`,
  `legal-jp-egov@1.0.0`, and `legal-hk-official@1.0.0`.
- Runtime: the EU, Japan, and Hong Kong servers share the pinned
  `runtime/mcp-runtime.cjs`; the United States server is self-contained.
- Third-party package: the EU server includes `clawpdf` under `vendor/clawpdf` so
  Electron packaging preserves it (nested `node_modules` directories are filtered); its `LICENSE`,
  `THIRD_PARTY_NOTICES.md`, package metadata, changelog, and source files are retained
  byte-for-byte in the pinned pack tree. The other provider trees declare no vendored
  npm package.
- Integrity: every byte is covered by `pack/zwork-pack.json.files`; each provider also
  verifies the SHA-256 of its `tools.json` against `manifest.json` before declarations
  are admitted.
- Execution: Desktop starts these servers only through Zwork's bundled Node runtime.
  No `mcporter`, shell lookup, user plugin directory, or downloaded executable is used.
- Maintenance owner: Zwork Legal vertical maintainers. Provider API changes, upstream
  version updates, license review, and vulnerability response require a new pinned
  import, focused provider tests, and a Legal pack version bump.
