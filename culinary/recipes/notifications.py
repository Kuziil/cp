from django.conf import settings
from django.core.mail import send_mail
import logging
import smtplib

logger = logging.getLogger(__name__)


def send_notification(subject, message, recipient):
    if not recipient:
        return

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
    except (smtplib.SMTPException, OSError):
        logger.exception("Не удалось отправить email-уведомление")


def notify_recipe_created(recipe):
    send_notification(
        subject="Рецепт добавлен",
        message=f"Ваш рецепт «{recipe.title}» опубликован на сайте.",
        recipient=recipe.author.email,
    )


def notify_new_comment(comment):
    send_notification(
        subject="Новый комментарий к вашему рецепту",
        message=(
            f"К рецепту «{comment.recipe.title}» добавлен комментарий.\n\n"
            f"Автор: {comment.author.username}\n"
            f"{comment.text}"
        ),
        recipient=comment.recipe.author.email,
    )
