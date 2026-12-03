# DeepSeek recoverable tool demo

Run from repository root with existing Lumen credentials in .env.

```powershell
uv run --locked --env-file .env python demo/recoverable_tool_agent/run.py --workdir demo/recoverable_tool_agent/artifacts
```

The model queries synthetic order facts and invokes a durable replacement tool. The default fault commits the first tool action and loses its response. The executor recovers using the same idempotency key. Run again using the same workdir to verify cached replay. A fresh directory creates a fresh demonstration. The SQLite service database records orders and tool call counts. Credentials are never included in saved messages.

See DEVELOPMENT_SPEC.md for the full contract, architecture and benchmark validation commands.
