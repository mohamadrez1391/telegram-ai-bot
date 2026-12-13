"""Activity logging middleware."""
import logging
from telegram.ext import BaseHandler, ContextTypes, TelegramObject

logger = logging.getLogger('bot.activity')


class ActivityMiddleware(BaseHandler):
    """Middleware to log user activities."""

    def __init__(self):
        super().__init__(self._callback, block=False)

    async def _callback(self, update: TelegramObject, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user:
            logger.info(
                f"User {update.effective_user.id} "
                f"({update.effective_user.username or 'unknown'}) "
                f"interaction"
            )
        return True
