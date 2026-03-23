import os

# Configuración de WhatsApp (CallMeBot)
# Reemplaza 'TUPHONE' con tu número de teléfono incluyendo código de país (ej. +34600123123 o +57300123123)
# Reemplaza 'TUAPIKEY' con el número que te entregó el bot.
PHONE_NUMBER = os.environ.get("WHATSAPP_PHONE", "TUPHONE")
API_KEY = os.environ.get("WHATSAPP_APIKEY", "TUAPIKEY")
