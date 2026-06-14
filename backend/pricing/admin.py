from django.contrib import admin

from .models import Model, ModelPricingSnapshot, Provider, SourceSyncLog, SubscriptionPlan, UsageRanking


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "official_url")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    list_display = ("display_name", "provider", "canonical_name", "context_window", "is_active")
    list_filter = ("provider", "is_active")
    search_fields = ("display_name", "canonical_name", "provider__name")


@admin.register(ModelPricingSnapshot)
class ModelPricingSnapshotAdmin(admin.ModelAdmin):
    list_display = (
        "model",
        "source_type",
        "currency",
        "input_token_price",
        "output_token_price",
        "captured_at",
    )
    list_filter = ("source_type", "currency")
    search_fields = ("model__display_name", "model__canonical_name", "model__provider__name")


@admin.register(UsageRanking)
class UsageRankingAdmin(admin.ModelAdmin):
    list_display = ("model", "usage_rank", "rank_source", "last_observed_at")
    list_filter = ("rank_source",)
    search_fields = ("model__display_name", "model__canonical_name", "model__provider__name")


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("plan_name", "provider", "plan_type", "source_type", "monthly_price", "annual_price", "is_active")
    list_filter = ("plan_type", "source_type", "is_active")
    search_fields = ("plan_name", "provider__name")


@admin.register(SourceSyncLog)
class SourceSyncLogAdmin(admin.ModelAdmin):
    list_display = ("source_name", "sync_status", "synced_at", "manual_curation")
    list_filter = ("sync_status", "manual_curation")
    search_fields = ("source_name", "source_url")
