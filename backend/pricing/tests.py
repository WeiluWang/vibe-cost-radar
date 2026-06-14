from decimal import Decimal

from django.contrib import admin
from django.test import Client, TestCase
from django.utils import timezone

from .models import Model, ModelPricingSnapshot, Provider, SourceSyncLog, SubscriptionPlan, UsageRanking


class HealthViewTests(TestCase):
    def test_health_endpoint_returns_ok(self):
        response = Client().get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "ok"})


class PricingModelTests(TestCase):
    def test_core_pricing_models_can_be_created(self):
        provider = Provider.objects.create(
            name="Example Provider",
            category=Provider.Category.LLM_API,
            official_url="https://example.com/provider",
        )
        llm_model = Model.objects.create(
            provider=provider,
            canonical_name="example-model",
            display_name="Example Model",
            context_window=128000,
            official_url="https://example.com/model",
        )
        captured_at = timezone.now()
        ranking_observed_at = timezone.now()

        snapshot = ModelPricingSnapshot.objects.create(
            model=llm_model,
            input_token_price=Decimal("0.001500"),
            output_token_price=Decimal("0.002500"),
            source_type=ModelPricingSnapshot.SourceType.MANUAL,
            source_url="https://example.com/pricing",
            captured_at=captured_at,
        )
        ranking = UsageRanking.objects.create(
            model=llm_model,
            usage_rank=1,
            rank_source=UsageRanking.RankSource.MANUAL_ALLOWLIST,
            rank_label="placeholder",
            last_observed_at=ranking_observed_at,
        )
        plan = SubscriptionPlan.objects.create(
            provider=provider,
            plan_name="Source-backed Placeholder",
            plan_type=SubscriptionPlan.PlanType.OTHER,
            source_type=SubscriptionPlan.SourceType.MANUAL_SEED,
            usage_limits={},
        )
        sync_log = SourceSyncLog.objects.create(
            source_name="manual_seed",
            source_url="https://example.com/subscriptions.json",
            sync_status=SourceSyncLog.SyncStatus.SUCCESS,
            synced_at=timezone.now(),
            manual_curation=True,
        )

        self.assertEqual(str(provider), "Example Provider")
        self.assertEqual(str(llm_model), "Example Model")
        self.assertEqual(snapshot.model, llm_model)
        self.assertEqual(ranking.model, llm_model)
        self.assertEqual(plan.provider, provider)
        self.assertTrue(sync_log.manual_curation)


class AdminRegistrationTests(TestCase):
    def test_pricing_models_are_registered_in_admin(self):
        registered_models = admin.site._registry

        self.assertIn(Provider, registered_models)
        self.assertIn(Model, registered_models)
        self.assertIn(ModelPricingSnapshot, registered_models)
        self.assertIn(UsageRanking, registered_models)
        self.assertIn(SubscriptionPlan, registered_models)
        self.assertIn(SourceSyncLog, registered_models)
