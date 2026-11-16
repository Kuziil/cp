import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings
from django.core.mail import EmailMessage


def build_test_email(recipient):
    # Keep Russian text in this UTF-8 file, not in a PowerShell pipeline.
    email = EmailMessage(
        subject="Проверка отправки почты",
        body=(
            "Тестовое письмо из проекта culinary.\n"
            "Отправлено через SMTP с помощью Django.\n"
            "Проверка кириллицы: съешь ещё этих мягких французских булок."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[recipient],
    )
    email.encoding = "utf-8"
    return email


def main():
    recipient = input("Адрес получателя: ").strip()

    sent = build_test_email(recipient).send(fail_silently=False)

    print(f"Писем: {sent}")


if __name__ == "__main__":
    main()
