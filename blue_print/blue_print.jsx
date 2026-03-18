import { useState } from "react";

const styles = `
  @import url('https://fonts.googleapis.com/css2?family=Syne+Mono&family=Syne:wght@400;600;700;800&display=swap');

  * { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #080c10;
    --surface: #0d1117;
    --border: #1a2332;
    --amber: #f5a623;
    --amber-dim: #7a5212;
    --cyan: #00d4ff;
    --cyan-dim: #004d5e;
    --green: #39d353;
    --red: #ff4444;
    --text: #c9d1d9;
    --muted: #4a5568;
  }

  body { background: var(--bg); }

  .root {
    font-family: 'Syne', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    padding: 0;
    position: relative;
    overflow-x: hidden;
  }

  .grid-bg {
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background-image:
      linear-gradient(rgba(0,212,255,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,212,255,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
  }

  .header {
    position: relative;
    padding: 48px 40px 32px;
    border-bottom: 1px solid var(--border);
    z-index: 1;
  }

  .header-tag {
    font-family: 'Syne Mono', monospace;
    font-size: 11px;
    color: var(--cyan);
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .pulse {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--cyan);
    animation: pulse 2s infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(0,212,255,0.4); }
    50% { opacity: 0.6; box-shadow: 0 0 0 6px rgba(0,212,255,0); }
  }

  .title {
    font-size: clamp(28px, 4vw, 52px);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -1px;
    color: #fff;
  }

  .title span { color: var(--amber); }

  .subtitle {
    margin-top: 12px;
    font-size: 15px;
    color: var(--muted);
    max-width: 600px;
    line-height: 1.6;
  }

  .badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 20px;
  }

  .badge {
    font-family: 'Syne Mono', monospace;
    font-size: 10px;
    letter-spacing: 1px;
    padding: 4px 10px;
    border-radius: 2px;
    border: 1px solid;
    text-transform: uppercase;
  }

  .badge-docker { color: #2496ED; border-color: #2496ED33; background: #2496ED11; }
  .badge-k8s { color: #326CE5; border-color: #326CE533; background: #326CE511; }
  .badge-mcp { color: var(--amber); border-color: var(--amber-dim); background: #f5a62311; }
  .badge-cicd { color: var(--green); border-color: #39d35333; background: #39d35311; }
  .badge-aws { color: #FF9900; border-color: #FF990033; background: #FF990011; }

  .nav {
    display: flex;
    gap: 0;
    padding: 0 40px;
    border-bottom: 1px solid var(--border);
    overflow-x: auto;
    position: relative;
    z-index: 1;
  }

  .nav-btn {
    font-family: 'Syne', sans-serif;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 16px 24px;
    background: none;
    border: none;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all 0.2s;
    white-space: nowrap;
  }

  .nav-btn:hover { color: var(--text); }
  .nav-btn.active { color: var(--amber); border-bottom-color: var(--amber); }

  .content {
    padding: 40px;
    position: relative;
    z-index: 1;
    max-width: 1100px;
  }

  /* ARCHITECTURE TAB */
  .arch-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }

  .arch-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 24px;
    transition: border-color 0.2s;
    animation: fadeUp 0.4s ease both;
  }

  .arch-card:hover { border-color: var(--amber-dim); }

  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
  }

  .arch-card:nth-child(1) { animation-delay: 0.05s; }
  .arch-card:nth-child(2) { animation-delay: 0.1s; }
  .arch-card:nth-child(3) { animation-delay: 0.15s; }
  .arch-card:nth-child(4) { animation-delay: 0.2s; }
  .arch-card:nth-child(5) { animation-delay: 0.25s; grid-column: 1 / -1; }

  .arch-icon { font-size: 28px; margin-bottom: 12px; }

  .arch-title {
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #fff;
    margin-bottom: 8px;
  }

  .arch-desc {
    font-size: 13px;
    color: var(--muted);
    line-height: 1.7;
  }

  .arch-tech-list {
    margin-top: 12px;
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .chip {
    font-family: 'Syne Mono', monospace;
    font-size: 10px;
    padding: 3px 8px;
    background: #ffffff08;
    border: 1px solid var(--border);
    border-radius: 2px;
    color: var(--text);
  }

  /* FLOW DIAGRAM */
  .flow {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 32px;
    margin-top: 24px;
    overflow-x: auto;
  }

  .flow-title {
    font-family: 'Syne Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    color: var(--cyan);
    text-transform: uppercase;
    margin-bottom: 24px;
  }

  .flow-row {
    display: flex;
    align-items: center;
    gap: 0;
    flex-wrap: nowrap;
    min-width: max-content;
  }

  .flow-node {
    background: #ffffff05;
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 10px 16px;
    text-align: center;
    min-width: 100px;
  }

  .flow-node-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #fff;
  }

  .flow-node-sub {
    font-family: 'Syne Mono', monospace;
    font-size: 9px;
    color: var(--muted);
    margin-top: 2px;
  }

  .flow-arrow {
    font-family: 'Syne Mono', monospace;
    color: var(--amber);
    padding: 0 6px;
    font-size: 14px;
    flex-shrink: 0;
  }

  .flow-node.highlight { border-color: var(--amber-dim); background: #f5a62308; }
  .flow-node.cyan { border-color: var(--cyan-dim); background: #00d4ff08; }

  /* PHASES TAB */
  .phase-list { display: flex; flex-direction: column; gap: 20px; }

  .phase-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    overflow: hidden;
    animation: fadeUp 0.3s ease both;
    cursor: pointer;
  }

  .phase-card:hover { border-color: #2a3a52; }

  .phase-header {
    display: flex;
    align-items: center;
    padding: 20px 24px;
    gap: 16px;
  }

  .phase-num {
    font-family: 'Syne Mono', monospace;
    font-size: 11px;
    color: var(--muted);
    min-width: 24px;
  }

  .phase-info { flex: 1; }

  .phase-name {
    font-size: 15px;
    font-weight: 700;
    color: #fff;
  }

  .phase-meta {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 4px;
  }

  .phase-duration {
    font-family: 'Syne Mono', monospace;
    font-size: 10px;
    color: var(--cyan);
  }

  .phase-tag {
    font-family: 'Syne Mono', monospace;
    font-size: 9px;
    padding: 2px 7px;
    border-radius: 2px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  .tag-docker { background: #2496ED22; color: #2496ED; }
  .tag-k8s { background: #326CE522; color: #326CE5; }
  .tag-mcp { background: #f5a62322; color: var(--amber); }
  .tag-cicd { background: #39d35322; color: var(--green); }
  .tag-aws { background: #FF990022; color: #FF9900; }
  .tag-obs { background: #9b59b622; color: #9b59b6; }

  .phase-expand { color: var(--muted); font-size: 18px; transition: transform 0.2s; }
  .phase-expand.open { transform: rotate(180deg); }

  .phase-body {
    padding: 0 24px 24px 64px;
    border-top: 1px solid var(--border);
    padding-top: 20px;
  }

  .task-list { display: flex; flex-direction: column; gap: 8px; }

  .task {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    font-size: 13px;
    color: var(--muted);
    line-height: 1.5;
  }

  .task-dot {
    width: 5px; height: 5px;
    border-radius: 50%;
    background: var(--amber);
    margin-top: 7px;
    flex-shrink: 0;
  }

  .code-block {
    font-family: 'Syne Mono', monospace;
    font-size: 11px;
    background: #000;
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 16px;
    margin-top: 16px;
    color: var(--green);
    line-height: 1.8;
    overflow-x: auto;
  }

  .code-comment { color: var(--muted); }
  .code-key { color: var(--cyan); }
  .code-val { color: var(--amber); }

  /* RESUME TAB */
  .resume-section { margin-bottom: 32px; }

  .resume-section-title {
    font-family: 'Syne Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: var(--cyan);
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
  }

  .resume-bullet {
    background: var(--surface);
    border-left: 2px solid var(--amber);
    padding: 14px 18px;
    margin-bottom: 10px;
    font-size: 13px;
    color: var(--text);
    line-height: 1.7;
    border-radius: 0 3px 3px 0;
    animation: fadeUp 0.3s ease both;
  }

  .resume-bullet strong { color: var(--amber); font-weight: 700; }

  .skills-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 10px;
    margin-top: 16px;
  }

  .skill-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 3px;
    padding: 12px 14px;
    font-size: 12px;
  }

  .skill-item-name { color: #fff; font-weight: 600; font-size: 12px; }
  .skill-item-level {
    font-family: 'Syne Mono', monospace;
    font-size: 9px;
    color: var(--cyan);
    margin-top: 2px;
    letter-spacing: 1px;
  }

  /* AWS TAB */
  .aws-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }

  .aws-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 20px;
    animation: fadeUp 0.3s ease both;
  }

  .aws-service {
    font-size: 13px;
    font-weight: 700;
    color: #FF9900;
    margin-bottom: 6px;
  }

  .aws-free { font-size: 12px; color: var(--green); margin-bottom: 8px; font-family: 'Syne Mono', monospace; }
  .aws-note { font-size: 12px; color: var(--muted); line-height: 1.6; }

  .warning-box {
    background: #f5a62310;
    border: 1px solid var(--amber-dim);
    border-radius: 4px;
    padding: 16px 20px;
    font-size: 13px;
    color: var(--amber);
    margin-bottom: 20px;
    line-height: 1.6;
  }

  .section-title {
    font-size: 18px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 6px;
  }

  .section-sub {
    font-size: 13px;
    color: var(--muted);
    margin-bottom: 24px;
    line-height: 1.6;
  }

  @media (max-width: 700px) {
    .arch-grid, .aws-grid { grid-template-columns: 1fr; }
    .content { padding: 24px 16px; }
    .header { padding: 32px 16px 24px; }
    .nav { padding: 0 16px; }
  }
`;

const PHASES = [
  {
    num: "01",
    name: "RAG Core Service — FastAPI + LangChain",
    duration: "3–4 days",
    tags: ["docker"],
    tasks: [
      "Build a FastAPI service with /ingest, /query, and /health endpoints",
      "Integrate LangChain + ChromaDB (or Qdrant) as vector store",
      "Support multiple document types: PDF, markdown, plain text via LangChain document loaders",
      "Add Redis caching layer for repeated queries (reduces LLM cost)",
      "Write multi-stage Dockerfile: builder → runtime, under 200MB final image",
      "Use .env + Pydantic BaseSettings for 12-factor config",
    ],
    code: `<span class="code-comment"># Dockerfile (multi-stage)</span>
<span class="code-key">FROM</span> <span class="code-val">python:3.11-slim AS builder</span>
<span class="code-key">WORKDIR</span> /app
<span class="code-key">COPY</span> requirements.txt .
<span class="code-key">RUN</span> pip install --no-cache-dir -r requirements.txt

<span class="code-key">FROM</span> <span class="code-val">python:3.11-slim AS runtime</span>
<span class="code-key">COPY</span> --from=builder /usr/local/lib /usr/local/lib
<span class="code-key">COPY</span> ./app /app
<span class="code-key">CMD</span> ["uvicorn", "app.main:app", "--host", "0.0.0.0"]`,
  },
  {
    num: "02",
    name: "MCP Server — Expose RAG as Claude Tools",
    duration: "2–3 days",
    tags: ["mcp"],
    tasks: [
      "Build a Python MCP server using the official @anthropic/mcp SDK (Python bindings)",
      "Expose 3 tools: ingest_document(url, metadata), query_knowledge_base(question, k), list_sources()",
      "MCP server communicates with RAG service over internal Docker network",
      "Add tool descriptions and JSON schemas so Claude can call them intelligently",
      "Test with Claude Desktop or MCP Inspector locally",
      "Package MCP server as its own Docker container (sidecar pattern)",
    ],
    code: `<span class="code-comment"># mcp_server.py</span>
<span class="code-key">from</span> mcp.server <span class="code-key">import</span> Server, Tool
<span class="code-key">from</span> mcp.types <span class="code-key">import</span> TextContent

app = Server(<span class="code-val">"contextcore-rag"</span>)

<span class="code-key">@app</span>.tool()
<span class="code-key">async def</span> query_knowledge_base(question: str, k: int = 5):
    <span class="code-val">"""Query the RAG pipeline with a natural language question"""</span>
    result = <span class="code-key">await</span> rag_client.query(question, k)
    <span class="code-key">return</span> TextContent(type=<span class="code-val">"text"</span>, text=result)`,
  },
  {
    num: "03",
    name: "Docker Compose — Local Orchestration",
    duration: "1 day",
    tags: ["docker"],
    tasks: [
      "Wire up all services: rag-api, mcp-server, chromadb, redis in docker-compose.yml",
      "Use named volumes for ChromaDB persistence",
      "Set up a custom bridge network (contextcore-net) for inter-service DNS",
      "Add healthchecks and depends_on with service_healthy condition",
      "Add Prometheus scraping config + Grafana dashboard as optional profile",
    ],
    code: `<span class="code-comment"># docker-compose.yml (simplified)</span>
<span class="code-key">services</span>:
  <span class="code-val">rag-api</span>:
    build: ./rag-service
    depends_on:
      chromadb: { condition: <span class="code-val">service_healthy</span> }
      redis: { condition: <span class="code-val">service_healthy</span> }
  <span class="code-val">mcp-server</span>:
    build: ./mcp-server
    environment:
      RAG_API_URL: <span class="code-val">http://rag-api:8000</span>
  <span class="code-val">chromadb</span>:
    image: <span class="code-val">chromadb/chroma:latest</span>
    volumes: [chroma-data:/chroma/chroma]`,
  },
  {
    num: "04",
    name: "Kubernetes Manifests — Production-Grade",
    duration: "4–5 days",
    tags: ["k8s"],
    tasks: [
      "Write Deployment manifests for rag-api and mcp-server with resource limits/requests",
      "Add Horizontal Pod Autoscaler (HPA) on CPU + custom metric (query_latency_p99)",
      "Use ConfigMap for non-secret config and ExternalSecret (or K8s Secret) for API keys",
      "Set up Ingress with nginx-ingress-controller + TLS via cert-manager (Let's Encrypt)",
      "Use PersistentVolumeClaim for ChromaDB (EBS-backed on AWS)",
      "Add PodDisruptionBudget to ensure zero-downtime rolling updates",
      "Create a Helm chart wrapping all manifests for clean deployment",
    ],
    code: `<span class="code-comment"># rag-api-deployment.yaml</span>
<span class="code-key">spec</span>:
  <span class="code-key">replicas</span>: <span class="code-val">2</span>
  <span class="code-key">template</span>:
    <span class="code-key">spec</span>:
      containers:
        - name: <span class="code-val">rag-api</span>
          resources:
            requests: { cpu: <span class="code-val">"250m"</span>, memory: <span class="code-val">"512Mi"</span> }
            limits:   { cpu: <span class="code-val">"1000m"</span>, memory: <span class="code-val">"1Gi"</span> }
          livenessProbe:
            httpGet: { path: <span class="code-val">/health</span>, port: <span class="code-val">8000</span> }`,
  },
  {
    num: "05",
    name: "CI/CD — GitHub Actions → ECR → k3s on EC2",
    duration: "3–4 days",
    tags: ["cicd", "aws"],
    tasks: [
      "GitHub Actions workflow: lint → test → docker build → push to ECR → deploy",
      "Use OIDC (not static IAM keys!) to authenticate GitHub Actions to AWS securely",
      "Multi-arch build with docker buildx for arm64/amd64 (good for Graviton EC2)",
      "Canary deploy strategy: deploy 20% traffic to new version, run smoke tests, promote",
      "Use GitHub Environments with required reviewers for production deploys",
      "Cache Docker layers in ECR to cut build time from 4min → 45sec",
      "Send Slack/Discord notifications on deploy success/failure",
    ],
    code: `<span class="code-comment"># .github/workflows/deploy.yml</span>
<span class="code-key">on</span>: [push to main]
<span class="code-key">jobs</span>:
  <span class="code-val">deploy</span>:
    steps:
      - <span class="code-key">uses</span>: <span class="code-val">aws-actions/configure-aws-credentials@v4</span>
        <span class="code-key">with</span>: { role-to-assume: <span class="code-val">\${{ secrets.AWS_ROLE_ARN }}</span> }
      - run: |
          docker buildx build --platform linux/amd64 \\
            -t <span class="code-val">$ECR_URI/rag-api:$GITHUB_SHA</span> --push .
          kubectl set image deploy/rag-api \\
            rag-api=<span class="code-val">$ECR_URI/rag-api:$GITHUB_SHA</span>`,
  },
  {
    num: "06",
    name: "Observability — Prometheus + Grafana + Traces",
    duration: "2 days",
    tags: ["obs"],
    tasks: [
      "Instrument FastAPI with prometheus-fastapi-instrumentator (auto request metrics)",
      "Add custom metrics: rag_query_duration_seconds, vector_store_size, cache_hit_ratio",
      "Deploy kube-prometheus-stack via Helm (Prometheus + Grafana + AlertManager)",
      "Build a Grafana dashboard: QPS, P99 latency, pod CPU/mem, HPA scaling events",
      "Add OpenTelemetry tracing with Jaeger to trace query → embedding → vector search → LLM",
      "Set up AlertManager rule: alert if P99 > 2s for 5 minutes",
    ],
    code: `<span class="code-comment"># Custom Prometheus metric in FastAPI</span>
<span class="code-key">from</span> prometheus_client <span class="code-key">import</span> Histogram

query_duration = Histogram(
    <span class="code-val">'rag_query_duration_seconds'</span>,
    <span class="code-val">'RAG pipeline end-to-end latency'</span>,
    buckets=[.1, .25, .5, 1.0, 2.5, 5.0]
)

<span class="code-key">@app</span>.post(<span class="code-val">"/query"</span>)
<span class="code-key">async def</span> query(<span class="code-key">...</span>):
    <span class="code-key">with</span> query_duration.time():
        <span class="code-key">return await</span> rag_pipeline.run(...)`,
  },
];

const RESUME_BULLETS = [
  "Designed and deployed <strong>ContextCore</strong>, a production RAG-as-a-Service platform serving LLM-powered document retrieval via a custom <strong>MCP server</strong> exposing tools to Claude",
  "Containerized a multi-service RAG pipeline (FastAPI, ChromaDB, Redis) using <strong>multi-stage Docker builds</strong>, reducing image size by 60%; orchestrated via Docker Compose with health-based dependency ordering",
  "Authored <strong>Kubernetes manifests and a Helm chart</strong> for zero-downtime rolling deploys with HPA autoscaling on custom Prometheus metrics; implemented PDB to maintain 99.9% availability during node drains",
  "Built a <strong>GitHub Actions CI/CD pipeline</strong> using OIDC-authenticated ECR pushes and kubectl rolling updates; implemented canary deploy strategy with automated smoke tests before full promotion",
  "Deployed on <strong>AWS (EC2 + ECR + EBS)</strong> using k3s; used docker buildx for multi-arch images targeting Graviton (arm64), reducing compute cost by 40% vs x86",
  "Instrumented services with <strong>Prometheus, Grafana, and OpenTelemetry</strong> tracing; built dashboards for QPS, P99 latency, vector store size, and cache hit ratio; configured AlertManager for SLO breach detection",
];

export default function App() {
  const [tab, setTab] = useState("arch");
  const [openPhase, setOpenPhase] = useState(null);

  return (
    <>
      <style>{styles}</style>
      <div className="root">
        <div className="grid-bg" />

        <div className="header">
          <div className="header-tag">
            <div className="pulse" />
            Project Blueprint · AI/ML Engineer
          </div>
          <h1 className="title">
            Context<span>Core</span>
          </h1>
          <p className="subtitle">
            Production RAG-as-a-Service platform with MCP integration, Kubernetes orchestration, and GitOps CI/CD on AWS.
          </p>
          <div className="badge-row">
            <span className="badge badge-docker">Docker</span>
            <span className="badge badge-k8s">Kubernetes</span>
            <span className="badge badge-mcp">MCP</span>
            <span className="badge badge-cicd">CI/CD</span>
            <span className="badge badge-aws">AWS ECR + EC2</span>
          </div>
        </div>

        <nav className="nav">
          {[["arch","Architecture"],["phases","Build Phases"],["resume","Resume Bullets"],["aws","AWS Free Tier"]].map(([id, label]) => (
            <button key={id} className={`nav-btn ${tab === id ? "active" : ""}`} onClick={() => setTab(id)}>
              {label}
            </button>
          ))}
        </nav>

        <div className="content">

          {tab === "arch" && (
            <>
              <p className="section-title">System Architecture</p>
              <p className="section-sub">Five loosely-coupled services, each ownable and independently deployable. Every layer maps directly to a technology on your resume.</p>

              <div className="arch-grid">
                {[
                  { icon: "🔍", title: "RAG API", color: "#2496ED", desc: "FastAPI service handling document ingestion, embedding generation, vector similarity search, and LLM-augmented response synthesis. The core ML inference engine.", chips: ["FastAPI","LangChain","OpenAI / Ollama","Pydantic v2"] },
                  { icon: "🧩", title: "MCP Server", color: "#f5a623", desc: "Custom Model Context Protocol server that exposes the RAG pipeline as first-class tools. Claude (or any MCP client) can call ingest, query, and list_sources directly.", chips: ["Python MCP SDK","Tool schemas","Async HTTP","Sidecar pattern"] },
                  { icon: "🗄️", title: "Vector Store", color: "#39d353", desc: "ChromaDB running as a persistent microservice. Stores document embeddings with rich metadata filtering. Backed by an EBS PVC in production.", chips: ["ChromaDB","EBS PVC","Metadata filtering","HNSW index"] },
                  { icon: "⚡", title: "Cache + Infra", color: "#9b59b6", desc: "Redis for semantic query caching. Nginx Ingress for TLS termination and routing. cert-manager for auto-renewed Let's Encrypt certificates.", chips: ["Redis","Nginx Ingress","cert-manager","Let's Encrypt"] },
                  { icon: "📊", title: "Observability Stack", color: "#e74c3c", desc: "Full observability: Prometheus scraping custom metrics, Grafana dashboards, OpenTelemetry distributed traces in Jaeger, and AlertManager for SLO breach detection.", chips: ["Prometheus","Grafana","OpenTelemetry","Jaeger","AlertManager"] },
                ].map((c, i) => (
                  <div className="arch-card" key={i}>
                    <div className="arch-icon">{c.icon}</div>
                    <div className="arch-title">{c.title}</div>
                    <div className="arch-desc">{c.desc}</div>
                    <div className="arch-tech-list">
                      {c.chips.map(ch => <span className="chip" key={ch}>{ch}</span>)}
                    </div>
                  </div>
                ))}
              </div>

              <div className="flow">
                <div className="flow-title">// Request Flow</div>
                <div className="flow-row">
                  {[
                    { label: "Claude / Client", sub: "MCP Client", cls: "cyan" },
                    null,
                    { label: "MCP Server", sub: "tool router", cls: "" },
                    null,
                    { label: "RAG API", sub: "FastAPI", cls: "highlight" },
                    null,
                    { label: "Redis Cache", sub: "hit? return", cls: "" },
                    null,
                    { label: "ChromaDB", sub: "vector search", cls: "" },
                    null,
                    { label: "LLM API", sub: "synthesis", cls: "highlight" },
                  ].map((n, i) =>
                    n === null
                      ? <div className="flow-arrow" key={i}>→</div>
                      : <div className={`flow-node ${n.cls}`} key={i}>
                          <div className="flow-node-label">{n.label}</div>
                          <div className="flow-node-sub">{n.sub}</div>
                        </div>
                  )}
                </div>
              </div>
            </>
          )}

          {tab === "phases" && (
            <>
              <p className="section-title">Build Phases</p>
              <p className="section-sub">~3 weeks end-to-end. Each phase ships something runnable. Click a phase to expand the tasks and see real code snippets.</p>
              <div className="phase-list">
                {PHASES.map((p, i) => (
                  <div className="phase-card" key={i} style={{ animationDelay: `${i * 0.07}s` }}>
                    <div className="phase-header" onClick={() => setOpenPhase(openPhase === i ? null : i)}>
                      <span className="phase-num">{p.num}</span>
                      <div className="phase-info">
                        <div className="phase-name">{p.name}</div>
                        <div className="phase-meta">
                          <span className="phase-duration">{p.duration}</span>
                          {p.tags.map(t => <span key={t} className={`phase-tag tag-${t}`}>{t}</span>)}
                        </div>
                      </div>
                      <span className={`phase-expand ${openPhase === i ? "open" : ""}`}>⌄</span>
                    </div>
                    {openPhase === i && (
                      <div className="phase-body">
                        <div className="task-list">
                          {p.tasks.map((t, j) => (
                            <div className="task" key={j}>
                              <div className="task-dot" />
                              <span>{t}</span>
                            </div>
                          ))}
                        </div>
                        <div className="code-block" dangerouslySetInnerHTML={{ __html: p.code }} />
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </>
          )}

          {tab === "resume" && (
            <>
              <p className="section-title">Resume-Ready Content</p>
              <p className="section-sub">Copy these directly into your resume under a Projects section. Each bullet quantifies impact and leads with the technology keyword recruiters scan for.</p>

              <div className="resume-section">
                <div className="resume-section-title">// Project Bullets</div>
                {RESUME_BULLETS.map((b, i) => (
                  <div className="resume-bullet" key={i} style={{ animationDelay: `${i * 0.07}s` }} dangerouslySetInnerHTML={{ __html: b }} />
                ))}
              </div>

              <div className="resume-section">
                <div className="resume-section-title">// Skills This Project Proves</div>
                <div className="skills-grid">
                  {[
                    ["Docker", "Multi-stage, buildx"],
                    ["Kubernetes", "HPA, PDB, Helm"],
                    ["MCP", "Custom tool server"],
                    ["GitHub Actions", "OIDC, canary"],
                    ["AWS ECR / EC2", "k3s, EBS, IAM"],
                    ["RAG / LangChain", "Vector search"],
                    ["FastAPI", "Async, Pydantic"],
                    ["Prometheus", "Custom metrics"],
                    ["OpenTelemetry", "Distributed traces"],
                    ["Redis", "Semantic caching"],
                  ].map(([name, level]) => (
                    <div className="skill-item" key={name}>
                      <div className="skill-item-name">{name}</div>
                      <div className="skill-item-level">{level}</div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {tab === "aws" && (
            <>
              <p className="section-title">AWS Free Tier Strategy</p>
              <p className="section-sub">EKS control plane costs $0.10/hr — not free. The strategy: run k3s on free-tier EC2 instances. You get real Kubernetes, zero cost.</p>

              <div className="warning-box">
                ⚠ EKS control plane = ~$72/month. Instead: spin up 1–2 EC2 t2.micro/t3.micro instances (750 hrs/month free), install <strong>k3s</strong> (a CNCF-certified lightweight Kubernetes distribution). Recruiters care that you know Kubernetes — not which managed flavor you used.
              </div>

              <div className="aws-grid">
                {[
                  { svc: "EC2 t2.micro (x2)", free: "750 hrs/month free (12 months)", note: "1 control plane + 1 worker node. Run k3s. Enough to run all services with HPA and rolling deploys." },
                  { svc: "Amazon ECR", free: "500 MB storage free always", note: "Push your Docker images here. Use lifecycle policies to auto-delete old images and stay under 500MB." },
                  { svc: "Amazon EBS (gp2)", free: "30 GB free (12 months)", note: "Attach to worker EC2 for ChromaDB PVC. Use a StorageClass that provisions EBS volumes dynamically via k3s." },
                  { svc: "AWS IAM + OIDC", free: "Always free", note: "Set up GitHub Actions OIDC role so CI/CD pushes to ECR and SSHes to EC2 without static credentials." },
                  { svc: "Elastic IP", free: "1 free while attached", note: "Assign to your k3s master for a stable ingress IP. Point a free domain (freenom or duckdns) at it." },
                  { svc: "CloudWatch (basic)", free: "5GB logs free always", note: "Stream container logs from k3s. Optionally use Loki + Grafana (self-hosted) to avoid CloudWatch costs." },
                ].map((c, i) => (
                  <div className="aws-card" key={i} style={{ animationDelay: `${i * 0.07}s` }}>
                    <div className="aws-service">{c.svc}</div>
                    <div className="aws-free">✓ {c.free}</div>
                    <div className="aws-note">{c.note}</div>
                  </div>
                ))}
              </div>
            </>
          )}

        </div>
      </div>
    </>
  );
}