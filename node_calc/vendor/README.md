# Vendored calculator

`smogon-calc-0.12.1-68de34c8.tgz` is the official [smogon/damage-calc](https://github.com/smogon/damage-calc) (MIT license,
inside the package), built from commit `68de34c8` without changes. It supports Reg M-D, which the newest npm release
(0.12.0, 2026-09-18) does not. See ADR-177.

**Go back to npm** when a release after 0.12.0 is out: run `npm install @smogon/calc@latest` in `node_calc`, delete this
folder and its `COPY` lines in `Dockerfile` and `Dockerfile.web`, and run `npm test`.

**Build it again:**

```sh
git clone https://github.com/smogon/damage-calc && cd damage-calc && git checkout 68de34c8 && cd calc
npm install --ignore-scripts && npx tsc -p .
```

Pack `dist` (without `dist/test` and the source maps), `LICENSE`, `README.md` and `package.json` with the version
`0.12.1-68de34c8`, no scripts and no development dependencies, using `npm pack`.
