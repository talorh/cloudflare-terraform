# Collects events over HTTP and writes them to R2 as Parquet files.
# Keep format, cors, worker_binding and the sink's schema, though they look empty. Without them, provider 5.30 plans to
# delete the stream and the sink, and make them again, every time.
resource "cloudflare_pipeline_stream" "events" {
  account_id     = var.account_id
  name           = "events_stream"
  format         = { type = "json" }
  worker_binding = { enabled = true }

  http = {
    enabled        = true
    authentication = true
    cors           = {}
  }

  schema = {
    fields = [
      { name = "event_id", type = "string", required = true },
      { name = "occurred_at", type = "timestamp", required = true, unit = "millisecond" },
    ]
  }
}

resource "cloudflare_pipeline_sink" "events" {
  account_id = var.account_id
  name       = "events_sink"
  type       = "r2"
  schema     = { fields = [] }

  config = {
    account_id = var.account_id
    bucket     = cloudflare_r2_bucket.events.name
    path       = "raw"
    credentials = {
      access_key_id     = var.r2_access_key_id
      secret_access_key = var.r2_secret_access_key
    }
    rolling_policy = { interval_seconds = 300 }
  }

  format = {
    type        = "parquet"
    compression = "zstd"
  }
}

resource "cloudflare_pipeline" "events" {
  account_id = var.account_id
  name       = "events"
  sql        = "INSERT INTO ${cloudflare_pipeline_sink.events.name} SELECT * FROM ${cloudflare_pipeline_stream.events.name};"
}

# Makes the bucket readable by query engines that speak Apache Iceberg.
resource "cloudflare_r2_data_catalog" "events" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.events.name
  credential  = { token = var.catalog_token }
}
