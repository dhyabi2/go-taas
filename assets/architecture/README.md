# Architecture diagrams

`architecture-en.png` and `architecture-zh.png` are the platform architecture
diagrams embedded in the root `README.md` / `README.zh-cn.md`, the docs-site
architecture page and the landing page.

- `architecture-*.svg` — the rendered source (editable directly).
- `generate.py` — regenerates both SVGs and PNGs (requires `cairosvg`):

  ```bash
  python3 assets/architecture/generate.py     # writes SVG + PNG next to it
  ```

The diagram shows the current two-Envoy topology (with `example.com` hosts):

- two audiences — Console / SDK / CLI / Skill on `https://taas.example.com`
  and Agents / SDK / Chatbots on `https://llm.example.com`;
- the **control-plane Envoy** (`taas-console` Gateway) terminates TLS and
  routes `/` + `/admin` to `taas-console` while `/api/v1/*` goes straight to
  `taas-server`; behind them sit `taas-server` (20+ microservices in one
  Deployment), PostgreSQL, RabbitMQ, Redis, the multi-replica
  `taas-controller` with Lease leader election, and the Kubernetes resources
  it reconciles (`LLMInferenceService`, `InferencePool`, download/warmup `Job`s);
- the **data-plane Envoy** (`taas-inference` Gateway) fronts the Wasm plugin
  (auth, rate limits, metering, routing), the optional `model-router` second
  hop and the vLLM / SGLang engines.

## Copies in the site

The docs site is deployed with `site/` as its web root, so the same PNGs are
also published from `site/assets/architecture/`. When a diagram changes, update
both copies:

```bash
cp assets/architecture/architecture-*.png site/assets/architecture/
```
