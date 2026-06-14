from django.db import models


class Provider(models.Model):
    class Category(models.TextChoices):
        LLM_API = "llm_api", "LLM API"
        CODING_ASSISTANT = "coding_assistant", "Coding Assistant"
        OTHER = "other", "Other"

    name = models.CharField(max_length=255, unique=True)
    category = models.CharField(
        max_length=32,
        choices=Category.choices,
        default=Category.LLM_API,
    )
    official_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Model(models.Model):
    provider = models.ForeignKey(
        Provider,
        on_delete=models.CASCADE,
        related_name="models",
    )
    canonical_name = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255)
    context_window = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Maximum supported context window in tokens.",
    )
    is_active = models.BooleanField(default=True)
    official_url = models.URLField(blank=True)
    catalog_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["provider__name", "display_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "canonical_name"],
                name="pr_model_provider_name_uniq",
            )
        ]

    def __str__(self) -> str:
        return self.display_name


class ModelPricingSnapshot(models.Model):
    class SourceType(models.TextChoices):
        LITELLM = "litellm", "LiteLLM"
        OPENROUTER = "openrouter", "OpenRouter"
        OFFICIAL_API = "official_api", "Official API"
        MANUAL = "manual", "Manual"

    model = models.ForeignKey(
        Model,
        on_delete=models.CASCADE,
        related_name="pricing_snapshots",
    )
    input_token_price = models.DecimalField(max_digits=12, decimal_places=6)
    output_token_price = models.DecimalField(max_digits=12, decimal_places=6)
    currency = models.CharField(max_length=3, default="USD")
    source_url = models.URLField(blank=True)
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    captured_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-captured_at", "model__display_name"]
        indexes = [
            models.Index(fields=["model", "-captured_at"], name="pr_snap_model_captured_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.model.display_name} @ {self.captured_at:%Y-%m-%d %H:%M:%S}"


class UsageRanking(models.Model):
    class RankSource(models.TextChoices):
        OPENROUTER_WEEKLY = "openrouter_weekly", "OpenRouter Weekly"
        OPENROUTER_FALLBACK_ORDER = "openrouter_fallback_order", "OpenRouter Fallback Order"
        MANUAL_ALLOWLIST = "manual_allowlist", "Manual Allowlist"

    model = models.ForeignKey(
        Model,
        on_delete=models.CASCADE,
        related_name="usage_rankings",
    )
    usage_rank = models.PositiveIntegerField()
    rank_source = models.CharField(max_length=32, choices=RankSource.choices)
    rank_label = models.CharField(max_length=255, blank=True)
    rank_window_start = models.DateTimeField(null=True, blank=True)
    rank_window_end = models.DateTimeField(null=True, blank=True)
    last_observed_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["usage_rank", "model__display_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["model", "rank_source", "rank_window_start", "rank_window_end"],
                name="pr_usage_model_window_uniq",
            )
        ]

    def __str__(self) -> str:
        return f"{self.model.display_name} rank {self.usage_rank}"


class SubscriptionPlan(models.Model):
    class PlanType(models.TextChoices):
        INDIVIDUAL = "individual", "Individual"
        TEAM = "team", "Team"
        ENTERPRISE = "enterprise", "Enterprise"
        OTHER = "other", "Other"

    class SourceType(models.TextChoices):
        OFFICIAL_API = "official_api", "Official API"
        MACHINE_READABLE_ENDPOINT = "machine_readable_endpoint", "Machine Readable Endpoint"
        MANUAL_SEED = "manual_seed", "Manual Seed"

    provider = models.ForeignKey(
        Provider,
        on_delete=models.CASCADE,
        related_name="subscription_plans",
    )
    plan_name = models.CharField(max_length=255)
    plan_type = models.CharField(max_length=32, choices=PlanType.choices)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    annual_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    usage_limits = models.JSONField(default=dict, blank=True)
    restrictions = models.TextField(blank=True)
    source_url = models.URLField(blank=True)
    source_type = models.CharField(max_length=32, choices=SourceType.choices)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    freshness_timestamp = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["provider__name", "plan_name"]
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "plan_name", "source_type"],
                name="pr_sub_plan_provider_src_uniq",
            )
        ]

    def __str__(self) -> str:
        return f"{self.provider.name} {self.plan_name}"


class SourceSyncLog(models.Model):
    class SyncStatus(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        PARTIAL = "partial", "Partial"

    source_name = models.CharField(max_length=255)
    source_url = models.URLField(blank=True)
    sync_status = models.CharField(max_length=16, choices=SyncStatus.choices)
    synced_at = models.DateTimeField()
    error_details = models.TextField(blank=True)
    raw_payload_pointer = models.CharField(max_length=500, blank=True)
    manual_curation = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-synced_at", "source_name"]

    def __str__(self) -> str:
        return f"{self.source_name} ({self.sync_status})"
