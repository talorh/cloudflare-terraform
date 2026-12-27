# Every resource type

This lists all the resource types in version 5.30 of the Cloudflare provider, with the example that shows each one.
`tools/write_tables.py` writes it, and the build fails if a type is missing.

**Applied for real** means we created it in a real Cloudflare account, saw no changes in a second plan, and deleted it. A setting
can't be deleted, so there we put the old value back. The rest have been validated and planned, but Cloudflare may still refuse
something in them.

**Stays as it was** means a destroy changes nothing in Cloudflare, because the provider's delete is empty. We read that in the
source code of version 5.30. [Turn it off first](06-operations.md#turn-a-setting-off-before-you-remove-it).

Some Cloudflare products have no Terraform resource yet. [What Terraform can't manage](not-in-terraform.md) lists those.

<!-- table: start -->
278 of the provider's 292 resource types have an example. 131 of them have been created and deleted in a real account.

| Resource | Example | Applied for real | After a destroy | Can discovery find it? |
|---|---|---|---|---|
| `cloudflare_access_rule` | [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_account` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_account_dns_settings` | [dns](../examples/dns/README.md) |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_account_dns_settings_internal_view` | [dns](../examples/dns/README.md) |  |  | Yes |
| `cloudflare_account_member` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_account_subscription` | [billing](../examples/billing/README.md) |  |  | No: Billing. Add it by hand, so nobody changes a bill by accident. |
| `cloudflare_account_token` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_address_map` | [ip-addressing](../examples/ip-addressing/README.md) |  |  | Yes |
| `cloudflare_ai_gateway` | [ai](../examples/ai/README.md) | Yes |  | Yes |
| `cloudflare_ai_gateway_dynamic_routing` | [ai](../examples/ai/README.md) | Yes |  | Yes |
| `cloudflare_ai_search_instance` | [ai](../examples/ai/README.md) | Yes |  | Yes |
| `cloudflare_ai_search_namespace` | [ai](../examples/ai/README.md) | Yes |  | Yes |
| `cloudflare_ai_search_token` | [ai](../examples/ai/README.md) | Yes |  | Yes |
| `cloudflare_ai_security` | [ai](../examples/ai/README.md) |  | Stays as it was | Yes |
| `cloudflare_ai_security_custom_topics` | [ai](../examples/ai/README.md) |  | Stays as it was | Yes |
| `cloudflare_api_shield` | [api-security](../examples/api-security/README.md) |  | Stays as it was | Yes |
| `cloudflare_api_shield_discovery_operation` | Deprecated by the provider. Review discovered endpoints in the dashboard, then manage them with cloudflare_api_shield_operation. |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_api_shield_operation` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_api_shield_operation_schema_validation_settings` | Deprecated by the provider. Use cloudflare_schema_validation_operation_settings. |  | Stays as it was | No: Deprecated. Use cloudflare_schema_validation_operation_settings. |
| `cloudflare_api_shield_schema` | Deprecated by the provider. Use cloudflare_schema_validation_schemas. |  |  | No: Terraform can't import it |
| `cloudflare_api_shield_schema_validation_settings` | [api-security](../examples/api-security/README.md) |  | Stays as it was | Yes |
| `cloudflare_api_token` | [account](../examples/account/README.md) |  |  | No: Belongs to a person, not an account. Create account tokens instead. |
| `cloudflare_argo_smart_routing` | [cache-and-performance](../examples/cache-and-performance/README.md) |  | Stays as it was | Yes |
| `cloudflare_argo_tiered_caching` | [cache-and-performance](../examples/cache-and-performance/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_authenticated_origin_pulls` | [mtls](../examples/mtls/README.md) | Yes |  | No: Cloudflare has no list of these hostnames. Import each one as <zone_id>/<hostname>. |
| `cloudflare_authenticated_origin_pulls_certificate` | [mtls](../examples/mtls/README.md) |  |  | Yes |
| `cloudflare_authenticated_origin_pulls_hostname_certificate` | [mtls](../examples/mtls/README.md) | Yes |  | Yes |
| `cloudflare_authenticated_origin_pulls_settings` | [mtls](../examples/mtls/README.md) |  | Stays as it was | Yes |
| `cloudflare_bot_management` | [bots-and-turnstile](../examples/bots-and-turnstile/README.md) |  | Stays as it was | Yes |
| `cloudflare_byo_ip_prefix` | [ip-addressing](../examples/ip-addressing/README.md) |  |  | Yes |
| `cloudflare_calls_sfu_app` | Broken in provider 5.30: once it's made, every later plan fails. Use cf realtime sfu apps create. |  |  | No: Terraform can't import it |
| `cloudflare_calls_turn_app` | [media](../examples/media/README.md) | Yes |  | Yes |
| `cloudflare_certificate_authorities_hostname_associations` | [mtls](../examples/mtls/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_certificate_pack` | [tls](../examples/tls/README.md) |  |  | Yes |
| `cloudflare_client_certificate` | [mtls](../examples/mtls/README.md) | Yes |  | Yes |
| `cloudflare_cloud_connector_rules` | [rules](../examples/rules/README.md) | Yes |  | Yes |
| `cloudflare_cloudforce_one_request` | [threat-intelligence](../examples/threat-intelligence/README.md) |  |  | No: A support request, not configuration. |
| `cloudflare_cloudforce_one_request_asset` | [threat-intelligence](../examples/threat-intelligence/README.md) |  |  | No: A support request, not configuration. |
| `cloudflare_cloudforce_one_request_message` | [threat-intelligence](../examples/threat-intelligence/README.md) |  |  | No: A support request, not configuration. |
| `cloudflare_cloudforce_one_request_priority` | [threat-intelligence](../examples/threat-intelligence/README.md) |  |  | No: Cloudflare has no list command for these. Import each one as <account_id>/<priority_id>. |
| `cloudflare_connectivity_directory_service` | [workers-releases](../examples/workers-releases/README.md) | Yes |  | Yes |
| `cloudflare_content_scanning` | [waf](../examples/waf/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_content_scanning_expression` | Broken in provider 5.30: Terraform never learns its ID, so it can't change or delete it. Use cf content-scan expressions create. |  |  | No: Terraform can't import it |
| `cloudflare_ct_alerting` | [tls](../examples/tls/README.md) |  | Stays as it was | Yes |
| `cloudflare_custom_csr` | [tls](../examples/tls/README.md) | Yes |  | Yes |
| `cloudflare_custom_hostname` | [saas-hostnames](../examples/saas-hostnames/README.md) |  |  | Yes |
| `cloudflare_custom_hostname_fallback_origin` | [saas-hostnames](../examples/saas-hostnames/README.md) |  |  | Yes |
| `cloudflare_custom_origin_trust_store` | [tls](../examples/tls/README.md) |  |  | Yes |
| `cloudflare_custom_page_asset` | [rules](../examples/rules/README.md) | Yes |  | Yes |
| `cloudflare_custom_pages` | [rules](../examples/rules/README.md) |  | Stays as it was | Yes |
| `cloudflare_custom_ssl` | [tls](../examples/tls/README.md) |  |  | Yes |
| `cloudflare_d1_database` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_dls_prefix_binding` | [ip-addressing](../examples/ip-addressing/README.md) |  |  | Yes |
| `cloudflare_dns_firewall` | [dns-advanced](../examples/dns-advanced/README.md) |  |  | Yes |
| `cloudflare_dns_record` | [dns](../examples/dns/README.md), [pages](../examples/pages/README.md), [saas-hostnames](../examples/saas-hostnames/README.md), [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_dns_zone_transfers_acl` | [dns-advanced](../examples/dns-advanced/README.md) | Yes |  | Yes |
| `cloudflare_dns_zone_transfers_incoming` | [dns-advanced](../examples/dns-advanced/README.md) |  |  | Yes |
| `cloudflare_dns_zone_transfers_outgoing` | [dns-advanced](../examples/dns-advanced/README.md) |  |  | Yes |
| `cloudflare_dns_zone_transfers_peer` | [dns-advanced](../examples/dns-advanced/README.md) | Yes |  | Yes |
| `cloudflare_dns_zone_transfers_tsig` | [dns-advanced](../examples/dns-advanced/README.md) | Yes |  | Yes |
| `cloudflare_email_routing_address` | [email](../examples/email/README.md) |  |  | Yes |
| `cloudflare_email_routing_catch_all` | [email](../examples/email/README.md) |  | Stays as it was | Yes |
| `cloudflare_email_routing_dns` | [email](../examples/email/README.md) |  |  | Yes |
| `cloudflare_email_routing_rule` | [email](../examples/email/README.md) |  |  | Yes |
| `cloudflare_email_routing_settings` | [email](../examples/email/README.md) |  |  | Yes |
| `cloudflare_email_security_allow_policy` | [email-security](../examples/email-security/README.md) |  |  | Yes |
| `cloudflare_email_security_block_sender` | [email-security](../examples/email-security/README.md) |  |  | Yes |
| `cloudflare_email_security_domain` | [email-security](../examples/email-security/README.md) |  |  | Yes |
| `cloudflare_email_security_impersonation_registry` | [email-security](../examples/email-security/README.md) |  |  | Yes |
| `cloudflare_email_security_trusted_domains` | [email-security](../examples/email-security/README.md) |  |  | Yes |
| `cloudflare_email_sending_subdomain` | [email](../examples/email/README.md) |  |  | Yes |
| `cloudflare_field_extractor` | [logs](../examples/logs/README.md) |  |  | Yes |
| `cloudflare_filter` | Deprecated by the provider. Use cloudflare_ruleset. |  |  | No: Deprecated. Use cloudflare_ruleset. |
| `cloudflare_firewall_rule` | Deprecated by the provider. Use cloudflare_ruleset. |  |  | No: Deprecated. Use cloudflare_ruleset. |
| `cloudflare_flagship_app` | [workers-releases](../examples/workers-releases/README.md) | Yes |  | Yes |
| `cloudflare_flagship_flag` | [workers-releases](../examples/workers-releases/README.md) | Yes |  | Yes |
| `cloudflare_google_tag_gateway` | [cache-and-performance](../examples/cache-and-performance/README.md) |  | Stays as it was | Yes |
| `cloudflare_healthcheck` | [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_hostname_tls_setting` | [tls](../examples/tls/README.md) | Yes |  | Yes |
| `cloudflare_hyperdrive_config` | [workers](../examples/workers/README.md) |  |  | Yes |
| `cloudflare_image` | [media](../examples/media/README.md) |  |  | No: Content, not configuration. |
| `cloudflare_image_variant` | [media](../examples/media/README.md) | Yes |  | Yes |
| `cloudflare_keyless_certificate` | [tls](../examples/tls/README.md) |  |  | Yes |
| `cloudflare_leaked_credential_check` | [waf](../examples/waf/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_leaked_credential_check_rule` | [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_list` | [rules](../examples/rules/README.md), [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_list_item` | [waf](../examples/waf/README.md) | Yes |  | No: Comes with cloudflare_list, which holds its own items. |
| `cloudflare_load_balancer` | [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_load_balancer_monitor` | [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_load_balancer_monitor_group` | [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_load_balancer_pool` | [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_log_explorer_dataset` | [logs](../examples/logs/README.md) |  |  | Yes |
| `cloudflare_logpull_retention` | [logs](../examples/logs/README.md) |  | Stays as it was | Yes |
| `cloudflare_logpush_job` | [logs](../examples/logs/README.md) |  |  | Yes |
| `cloudflare_logpush_ownership_challenge` | [logs](../examples/logs/README.md) |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_magic_network_monitoring_configuration` | [network-services](../examples/network-services/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_magic_network_monitoring_rule` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_cf1_site` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_connector` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_site` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_site_acl` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_site_lan` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_transit_site_wan` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_wan_bgp_filter_profile` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_wan_gre_tunnel` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_wan_ipsec_tunnel` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_magic_wan_static_route` | [network-services](../examples/network-services/README.md) |  |  | Yes |
| `cloudflare_managed_transforms` | [zone](../examples/zone/README.md) |  |  | Yes |
| `cloudflare_monetization_rules` | [ai](../examples/ai/README.md) |  |  | Yes |
| `cloudflare_moq_relay` | In beta, and provider 5.30 shows a change on every plan. Use cf or the API. |  |  | No: In beta, and provider 5.30 shows a change on every plan. Leave it out for now. |
| `cloudflare_mtls_certificate` | [mtls](../examples/mtls/README.md) | Yes |  | Yes |
| `cloudflare_nel_setting` | [zone](../examples/zone/README.md) |  | Stays as it was | No: Cloudflare has no command that reads it. Import it as <zone_id>. |
| `cloudflare_notification_policy` | [account](../examples/account/README.md), [load-balancing](../examples/load-balancing/README.md) | Yes |  | Yes |
| `cloudflare_notification_policy_webhooks` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_oauth_client` | [account](../examples/account/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_observatory_scheduled_test` | [cache-and-performance](../examples/cache-and-performance/README.md) |  |  | No: Cloudflare has no list of scheduled tests. Import each one as <zone_id>/<url>. |
| `cloudflare_organization` | [organization](../examples/organization/README.md) |  |  | No: Needs the Global API key of an organisation admin. Import it as <organization_id>. |
| `cloudflare_organization_profile` | [organization](../examples/organization/README.md) |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_origin_ca_certificate` | [tls](../examples/tls/README.md) | Yes |  | No: List them with cf ssl origin-ca-certificates list, then import each one as <certificate_id>. |
| `cloudflare_origin_cloud_region` | [cache-and-performance](../examples/cache-and-performance/README.md) |  |  | Yes |
| `cloudflare_origin_tls_compliance_modes` | [tls](../examples/tls/README.md) | Yes |  | Yes |
| `cloudflare_page_rule` | [rules](../examples/rules/README.md) | Yes |  | Yes |
| `cloudflare_page_shield_policy` | [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_pages_domain` | [pages](../examples/pages/README.md) |  |  | Yes |
| `cloudflare_pages_project` | [pages](../examples/pages/README.md) | Yes |  | Yes |
| `cloudflare_pipeline` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_pipeline_sink` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_pipeline_stream` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_precursor` | [bots-and-turnstile](../examples/bots-and-turnstile/README.md) |  | Stays as it was | No: Import it as <zone_id>/<cloudflare_version>. The Cloudflare dashboard shows the version. |
| `cloudflare_queue` | [r2-storage](../examples/r2-storage/README.md), [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_queue_consumer` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_r2_bucket` | [ai](../examples/ai/README.md), [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_r2_bucket_cors` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | No: Terraform can't import it |
| `cloudflare_r2_bucket_event_notification` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | No: Terraform can't import it |
| `cloudflare_r2_bucket_lifecycle` | [r2-storage](../examples/r2-storage/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_r2_bucket_lock` | [r2-storage](../examples/r2-storage/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_r2_bucket_sippy` | [r2-storage](../examples/r2-storage/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_r2_custom_domain` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_r2_data_catalog` | [r2-storage](../examples/r2-storage/README.md) | Yes |  | Yes |
| `cloudflare_r2_managed_domain` | [r2-storage](../examples/r2-storage/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_rate_limit` | Deprecated by the provider. Use cloudflare_ruleset. |  |  | No: Deprecated. Use cloudflare_ruleset. |
| `cloudflare_regional_hostname` | [ip-addressing](../examples/ip-addressing/README.md) | Yes |  | Yes |
| `cloudflare_regional_tiered_cache` | [cache-and-performance](../examples/cache-and-performance/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_ruleset` | [bots-and-turnstile](../examples/bots-and-turnstile/README.md), [cache-and-performance](../examples/cache-and-performance/README.md), [logs](../examples/logs/README.md), [mtls](../examples/mtls/README.md), [network-services](../examples/network-services/README.md), [organization](../examples/organization/README.md), [rules](../examples/rules/README.md), [waf](../examples/waf/README.md), [waf-account](../examples/waf-account/README.md) | Yes |  | Yes |
| `cloudflare_schema_validation_operation_settings` | [api-security](../examples/api-security/README.md) | Yes |  | No: Terraform can't import it |
| `cloudflare_schema_validation_schemas` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_schema_validation_settings` | [api-security](../examples/api-security/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_secrets_store` | [workers](../examples/workers/README.md) |  |  | No: Provider 5.30 fails after it imports one. Leave the store in the dashboard, and use its ID. |
| `cloudflare_secrets_store_secret` | [workers](../examples/workers/README.md) | Yes |  | No: Cloudflare never shows the value again. Create it with a new value. |
| `cloudflare_security_insights_configuration` | [account](../examples/account/README.md) |  | Stays as it was | No: Cloudflare has no command that reads it. Import it as <account_id>. |
| `cloudflare_security_txt` | [zone](../examples/zone/README.md) | Yes |  | Yes |
| `cloudflare_share` | [organization](../examples/organization/README.md) |  |  | Yes |
| `cloudflare_share_recipient` | [organization](../examples/organization/README.md) |  |  | Yes |
| `cloudflare_share_resource` | [organization](../examples/organization/README.md) |  |  | Yes |
| `cloudflare_snippet` | [rules](../examples/rules/README.md) |  |  | Yes |
| `cloudflare_snippet_rules` | [rules](../examples/rules/README.md) | Yes |  | Yes |
| `cloudflare_snippets` | Deprecated by the provider. Use cloudflare_snippet. |  |  | No: Terraform can't import it |
| `cloudflare_spectrum_application` | [spectrum](../examples/spectrum/README.md) |  |  | Yes |
| `cloudflare_sso_connector` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_stream` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_stream_audio_track` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_stream_caption_language` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_stream_download` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_stream_key` | [media](../examples/media/README.md) | Yes |  | Yes |
| `cloudflare_stream_live_input` | Broken in provider 5.30: once it's made, every later plan fails. Use cf stream live-inputs create. |  |  | No: Terraform can't import it |
| `cloudflare_stream_watermark` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_stream_webhook` | [media](../examples/media/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_tiered_cache` | [cache-and-performance](../examples/cache-and-performance/README.md) | Yes |  | Yes |
| `cloudflare_token_validation_config` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_token_validation_rules` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_total_tls` | [tls](../examples/tls/README.md) |  | Stays as it was | Yes |
| `cloudflare_turnstile_widget` | [bots-and-turnstile](../examples/bots-and-turnstile/README.md) | Yes |  | Yes |
| `cloudflare_universal_ssl_setting` | [tls](../examples/tls/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_url_normalization_settings` | [zone](../examples/zone/README.md) | Yes |  | Yes |
| `cloudflare_user` | Holds one person's own profile, so it doesn't belong in shared code. |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_user_agent_blocking_rule` | [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_user_group` | [account](../examples/account/README.md) | Yes |  | Yes |
| `cloudflare_user_group_members` | [account](../examples/account/README.md) |  |  | Yes |
| `cloudflare_vulnerability_scanner_credential` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_vulnerability_scanner_credential_set` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_vulnerability_scanner_target_environment` | [api-security](../examples/api-security/README.md) | Yes |  | Yes |
| `cloudflare_waf_payload_logging_key` | [waf](../examples/waf/README.md) | Yes |  | No: Terraform can't import it |
| `cloudflare_waiting_room` | [waiting-room](../examples/waiting-room/README.md) | Yes |  | Yes |
| `cloudflare_waiting_room_event` | [waiting-room](../examples/waiting-room/README.md) |  |  | Yes |
| `cloudflare_waiting_room_rules` | [waiting-room](../examples/waiting-room/README.md) |  |  | Yes |
| `cloudflare_waiting_room_settings` | [waiting-room](../examples/waiting-room/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_web3_hostname` | [media](../examples/media/README.md) |  |  | Yes |
| `cloudflare_web_analytics_rule` | [cache-and-performance](../examples/cache-and-performance/README.md) |  |  | No: Terraform can't import it |
| `cloudflare_web_analytics_site` | [cache-and-performance](../examples/cache-and-performance/README.md) | Yes |  | Yes |
| `cloudflare_worker` | [workers-releases](../examples/workers-releases/README.md) | Yes |  | No: The same Worker as cloudflare_workers_script. Manage it one way only. |
| `cloudflare_worker_version` | [workers-releases](../examples/workers-releases/README.md) | Yes | Stays as it was | No: A release. Terraform makes a new one when you change the code. |
| `cloudflare_workers_cron_trigger` | [workers](../examples/workers/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_workers_custom_domain` | [workers](../examples/workers/README.md) |  |  | Yes |
| `cloudflare_workers_deployment` | [workers-releases](../examples/workers-releases/README.md) | Yes | Stays as it was | No: A release. Terraform makes a new one when you change the code. |
| `cloudflare_workers_for_platforms_dispatch_namespace` | [workers-releases](../examples/workers-releases/README.md) |  |  | Yes |
| `cloudflare_workers_kv` | [workers](../examples/workers/README.md) | Yes |  | No: Application data, not configuration. |
| `cloudflare_workers_kv_namespace` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_workers_route` | [workers](../examples/workers/README.md) |  |  | Yes |
| `cloudflare_workers_script` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_workers_script_subdomain` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_workflow` | [workers](../examples/workers/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_ai_controls_mcp_portal` | [zero-trust-access](../examples/zero-trust-access/README.md) |  |  | Yes |
| `cloudflare_zero_trust_access_ai_controls_mcp_server` | [zero-trust-access](../examples/zero-trust-access/README.md) |  |  | Yes |
| `cloudflare_zero_trust_access_application` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_custom_page` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_group` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_identity_provider` | [zero-trust-access](../examples/zero-trust-access/README.md) |  |  | Yes |
| `cloudflare_zero_trust_access_infrastructure_target` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_key_configuration` | [zero-trust-access](../examples/zero-trust-access/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_access_mtls_certificate` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_mtls_hostname_settings` | [zero-trust-access](../examples/zero-trust-access/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_access_policy` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_service_token` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_access_short_lived_certificate` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | No: Import it as accounts/<account_id>/<app_id>, using the ID of its Access application. |
| `cloudflare_zero_trust_access_tag` | [zero-trust-access](../examples/zero-trust-access/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_casb_finding_type` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_casb_integration` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_casb_policy` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_casb_webhook` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_connectivity_settings` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_cws_basic_auth_credential` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_basic_auth_secret` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | No: Cloudflare never shows the value again. Create it with a new value. |
| `cloudflare_zero_trust_cws_deployment` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_domain_acl` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_policy` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_policy_set` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_rego_metadata` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_rego_module` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_tenant_structure` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_tenant_structure_node` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_cws_workload` | [cloud-workload-security](../examples/cloud-workload-security/README.md) |  |  | Yes |
| `cloudflare_zero_trust_device_custom_profile` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  |  | Yes |
| `cloudflare_zero_trust_device_custom_profile_local_domain_fallback` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_device_default_profile` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_device_default_profile_certificates` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_zero_trust_device_default_profile_local_domain_fallback` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_device_deployment_groups` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  |  | Yes |
| `cloudflare_zero_trust_device_ip_profile` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_device_managed_networks` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_device_posture_integration` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  |  | Yes |
| `cloudflare_zero_trust_device_posture_rule` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_device_settings` | [zero-trust-devices](../examples/zero-trust-devices/README.md) |  |  | Yes |
| `cloudflare_zero_trust_device_subnet` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dex_rule` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dex_test` | [zero-trust-devices](../examples/zero-trust-devices/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_custom_entry` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_custom_profile` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_data_class` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_data_tag` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_data_tag_category` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_dataset` | Broken in provider 5.30: once it's made, every later plan fails, and it can't be imported. Use the dashboard. |  |  | No: Terraform can't import it |
| `cloudflare_zero_trust_dlp_entry` | Replaced by cloudflare_zero_trust_dlp_custom_entry. |  |  | No: Replaced by cloudflare_zero_trust_dlp_custom_entry. |
| `cloudflare_zero_trust_dlp_integration_entry` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) |  |  | No: Made by an integration. Import only the ones you change, as <account_id>/<entry_id>. |
| `cloudflare_zero_trust_dlp_predefined_entry` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) |  |  | No: Made by Cloudflare. Import only the ones you change, as <account_id>/<entry_id>. |
| `cloudflare_zero_trust_dlp_predefined_profile` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) |  |  | No: Made by Cloudflare. Import only the ones you change, as <account_id>/<profile_id>. |
| `cloudflare_zero_trust_dlp_proximity_validator` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_sensitivity_group` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_sensitivity_level` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_dlp_sensitivity_level_order` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_zero_trust_dlp_settings` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md) |  |  | Yes |
| `cloudflare_zero_trust_dns_location` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_gateway_certificate` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_gateway_logging` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_gateway_pacfile` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_gateway_policy` | [zero-trust-dlp](../examples/zero-trust-dlp/README.md), [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_gateway_proxy_endpoint` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_gateway_settings` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_list` | [zero-trust-gateway](../examples/zero-trust-gateway/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_network_hostname_route` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_organization` | [zero-trust-access](../examples/zero-trust-access/README.md) |  | Stays as it was | Yes |
| `cloudflare_zero_trust_organization_trust_settings` | [zero-trust-multi-account](../examples/zero-trust-multi-account/README.md) |  |  | Yes |
| `cloudflare_zero_trust_resource_library_application` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_risk_behavior` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  | Stays as it was | No: Terraform can't import it |
| `cloudflare_zero_trust_risk_scoring_integration` | [zero-trust-casb-and-risk](../examples/zero-trust-casb-and-risk/README.md) |  |  | Yes |
| `cloudflare_zero_trust_tunnel_cloudflared` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_tunnel_cloudflared_config` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_tunnel_cloudflared_route` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_tunnel_cloudflared_virtual_network` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_tunnel_warp_connector` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes |  | Yes |
| `cloudflare_zero_trust_tunnel_warp_connector_config` | [zero-trust-networks](../examples/zero-trust-networks/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_zone` | [zone](../examples/zone/README.md) |  |  | Yes |
| `cloudflare_zone_auto_origin_tls_kex` | [tls](../examples/tls/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_zone_cache_reserve` | [cache-and-performance](../examples/cache-and-performance/README.md) |  | Stays as it was | Yes |
| `cloudflare_zone_cache_variants` | [cache-and-performance](../examples/cache-and-performance/README.md) |  |  | Yes |
| `cloudflare_zone_dns_settings` | [dns](../examples/dns/README.md) | Yes | Stays as it was | No: Terraform can't import it |
| `cloudflare_zone_dnssec` | [dns](../examples/dns/README.md) |  |  | Yes |
| `cloudflare_zone_hold` | [zone](../examples/zone/README.md) |  |  | Yes |
| `cloudflare_zone_lockdown` | [waf](../examples/waf/README.md) | Yes |  | Yes |
| `cloudflare_zone_setting` | [zone](../examples/zone/README.md) | Yes | Stays as it was | Yes |
| `cloudflare_zone_subscription` | [billing](../examples/billing/README.md) |  | Stays as it was | No: Billing. Add it by hand, so nobody changes a bill by accident. |
| `cloudflare_zone_tracing` | [zone](../examples/zone/README.md) |  |  | Yes |
| `cloudflare_zone_tracing_rules` | [zone](../examples/zone/README.md) |  |  | Yes |
<!-- table: end -->
