export default {
  async fetch(request) {
    const forwarded = new Request(request);
    forwarded.headers.set("X-Request-ID", crypto.randomUUID());
    return fetch(forwarded);
  },
};
