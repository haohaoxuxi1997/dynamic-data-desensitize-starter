# Dynamic Data Desensitize Starter

> **Research Artifact for Peer Review:** An Adaptive and Decoupled Data Desensitization Architecture for Enterprise Web Services Using Rule Engines.

This repository contains the complete, production-ready implementation of the non-intrusive runtime privacy-preserving middleware framework presented in our manuscript. Engineered as a pluggable Spring Boot Starter component, it decouples privacy compliance from core application domain logic.

## 🔬 Core Scientific Highlights
* **Declarative Metadata Injection:** Zero-touch telemetry capturing at distributed business join-points via customized `@Desensitize` annotations.
* **Thread-Isolated Context Security:** Eliminates cross-thread context pollution and persistent memory leaks under concurrent worker recycling via explicit lifecycle destructors (`clear()`).
* **AST Instruction-Cached Optimization:** Bypasses high-cost runtime script tokenization and grammar parsing overheads by enforcing compiled Abstract Syntax Tree (AST) instructions execution parameters (`IsCacheInstruction=true`), achieving a concurrency throughput of **over 13,500 req/sec at 7ms latency**.

## 🛠️ Project Structure & Component Matrix
```text
com.desensitize.starter
├── annotation   # Custom declarative metadata triggers
├── aop          # Runtime Dynamic Aspect-Oriented Join-Point Proxy Handler
├── context      # Thread-Local Security Context Context tracking registers
├── control      # Hot-reload Cache-Eviction REST Endpoint (/desensitize/reload)
├── core         # QLExpress Compilation Engine & Multi-level Consistent Cache Core
└── model        # Persistence DB Schema & ABAC Privacy level rule entities
```

## 📊 Benchmark & Replication Pipeline
To reproduce the empirical stress profiles (1,000,000 concurrent sample request iterations) presented in Section 5 of the manuscript:

1. **Database Setup:** Initialize the schema using MySQL 8.0 on port `3308`. Ensure tables `sys_desensitize_rule` and `sys_role_desensitize` are provisioned.
2. **Bootstrap Application:** Execute the main class `DynamicDesensitizeApplication` via port `8080`.
3. **JMeter Injection:** Launch Apache JMeter, import the benchmark test plan file (`.jmx`), set the thread parameters to 1,000,000 loops, and execute the test suite against `/test/user/info`.

## 📜 License & Citation
This project is open-sourced under the MIT License. For academic inquiries or citation, please refer to the main JSS manuscript.
