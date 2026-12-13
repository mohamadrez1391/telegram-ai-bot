from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.urls import path
from django.template.response import TemplateResponse
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta

from apps.users.models import User, UserActivity
from apps.ai_chat.models import AIProvider, AIModel, Conversation, ChatMessage
from apps.novel.models import Novel, Chapter, Genre
from apps.downloader.models import DownloadTask
from apps.image_gen.models import ImageGenerationTask
from apps.payment.models import CreditPackage, SubscriptionPlan, DiscountCode, Transaction


class AdminDashboardAdmin(admin.AdminSite):
    site_header = 'Telegram AI Bot Admin'
    site_title = 'AI Bot Admin'
    index_title = 'Dashboard'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('', self.admin_view(self.dashboard_view), name='dashboard'),
        ]
        return custom_urls + urls

    def dashboard_view(self, request):
        now = timezone.now()
        last_30_days = now - timedelta(days=30)
        last_7_days = now - timedelta(days=7)

        context = {
            'total_users': User.objects.count(),
            'new_users_30d': User.objects.filter(created_at__gte=last_30_days).count(),
            'active_users_7d': UserActivity.objects.filter(
                created_at__gte=last_7_days
            ).values('user').distinct().count(),
            'premium_users': User.objects.filter(is_subscribed=True).count(),
            'total_conversations': Conversation.objects.count(),
            'total_messages': ChatMessage.objects.count(),
            'messages_30d': ChatMessage.objects.filter(created_at__gte=last_30_days).count(),
            'total_downloads': DownloadTask.objects.count(),
            'total_images': ImageGenerationTask.objects.count(),
            'total_novels': Novel.objects.count(),
            'total_revenue': Transaction.objects.filter(
                status='completed'
            ).aggregate(total=Sum('amount'))['total'] or 0,
            'transactions_30d': Transaction.objects.filter(
                created_at__gte=last_30_days, status='completed'
            ).count(),
            'title': 'Admin Dashboard',
        }
        return TemplateResponse(request, 'admin/dashboard.html', context)


admin_site = AdminDashboardAdmin(name='admin')

# Re-register models
admin_site.register(User, UserAdmin)
admin_site.register(UserActivity)
admin_site.register(AIProvider)
admin_site.register(AIModel)
admin_site.register(Conversation)
admin_site.register(ChatMessage)
admin_site.register(Novel)
admin_site.register(Chapter)
admin_site.register(Genre)
admin_site.register(DownloadTask)
admin_site.register(ImageGenerationTask)
admin_site.register(CreditPackage)
admin_site.register(SubscriptionPlan)
admin_site.register(DiscountCode)
admin_site.register(Transaction)
