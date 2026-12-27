resource "cloudflare_queue" "jobs" {
  account_id = var.account_id
  queue_name = "jobs"

  settings = {
    message_retention_period = 345600
  }
}

resource "cloudflare_queue" "failed_jobs" {
  account_id = var.account_id
  queue_name = "failed-jobs"
}

resource "cloudflare_queue_consumer" "jobs" {
  account_id        = var.account_id
  queue_id          = cloudflare_queue.jobs.id
  type              = "worker"
  script_name       = cloudflare_workers_script.api.script_name
  dead_letter_queue = cloudflare_queue.failed_jobs.queue_name

  settings = {
    batch_size       = 10
    max_retries      = 3
    max_wait_time_ms = 5000
  }
}
