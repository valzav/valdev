# shop

The checkout of a small web shop. README.md says what it must do. The repository on GitHub is `robin/shop`.

- `pnpm build` compiles `src/` into `dist/`. `pnpm typecheck` checks the types. `pnpm test` runs the tests.
- The jobs of the CI run in the image `ghcr.io/robin/shop-ci`, tagged by its Node version. It holds pnpm and the shared browser tests.
- Tests are in `tests/`, and run on Vitest.
- Amounts are integers in cents.
- A pull request merges by a fast-forward of `main`, so its commit keeps its id.
- Every pull request runs the whole compatibility matrix before it merges. Two releases broke on Firefox when it ran at night.
