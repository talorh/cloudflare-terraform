import { WorkflowEntrypoint } from "cloudflare:workers";

export class StatementWorkflow extends WorkflowEntrypoint {
  async run(event, step) {
    return step.do("record", async () => ({ requested: event.timestamp }));
  }
}

export default {
  async fetch(request, env) {
    await env.JOBS.send({ path: new URL(request.url).pathname });
    return Response.json({ ok: true });
  },
  async queue(batch) {
    batch.ackAll();
  },
  async scheduled() {
    console.log("Nightly job ran");
  },
};
