import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings
from django.core.mail import send_mail


def main():
    recipient = input("Адрес получателя: ").strip()

    sent = send_mail(
        subject="Проверка почты Django",
        message="Тест",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )

    print(f"Писем: {sent}")


if __name__ == "__main__":
    main()
