"""User middleware for Telegram bot."""
from telegram.ext import BaseHandler, ContextTypes, TelegramObject


class UserMiddleware(BaseHandler):
    """Middleware to attach user info to context."""

    def __init__(self):
        super().__init__(self._callback, block=False)

    async def _callback(self, update: TelegramObject, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user:
            context.user_data['telegram_id'] = update.effective_user.id
            context.user_data['username'] = update.effective_user.username or ''
            context.user_data['first_name'] = update.effective_user.first_name or ''
        return True
