from django.contrib import admin

from .models import Business, OutboxEvent, PastQuote, PastQuoteLine, PriceItem, Quote, QuoteLine


class PriceItemInline(admin.TabularInline):
    model = PriceItem
    extra = 0


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ["name", "trade"]
    inlines = [PriceItemInline]


class PastQuoteLineInline(admin.TabularInline):
    model = PastQuoteLine
    extra = 0


@admin.register(PastQuote)
class PastQuoteAdmin(admin.ModelAdmin):
    list_display = ["external_id", "business", "total", "job_text"]
    list_filter = ["business"]
    exclude = ["embedding"]
    inlines = [PastQuoteLineInline]


class QuoteLineInline(admin.TabularInline):
    model = QuoteLine
    extra = 0


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ["id", "business", "status", "total", "confidence", "latency_ms", "created_at"]
    list_filter = ["status", "business"]
    inlines = [QuoteLineInline]


@admin.register(OutboxEvent)
class OutboxEventAdmin(admin.ModelAdmin):
    list_display = ["id", "event_type", "topic", "aggregate_id", "created_at", "sent_at"]
