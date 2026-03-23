import urllib.parse
import urllib.request
import logging
import database
import models
import analysis
import config

logger = logging.getLogger(__name__)

def send_whatsapp_message(message: str):
    if not config.PHONE_NUMBER or config.PHONE_NUMBER == "TUPHONE" or not config.API_KEY or config.API_KEY == "TUAPIKEY":
        logger.warning("Credenciales de WhatsApp no configuradas en config.py. Mensaje no enviado.")
        return
        
    encoded_msg = urllib.parse.quote(message)
    url = f"https://api.callmebot.com/whatsapp.php?phone={config.PHONE_NUMBER}&text={encoded_msg}&apikey={config.API_KEY}"
    
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as response:
            if response.status == 200:
                logger.info("Notificación WhatsApp enviada exitosamente")
            else:
                logger.error(f"Error al enviar WhatsApp: {response.status}")
    except Exception as e:
        logger.error(f"Error enviando WhatsApp: {e}")

def create_and_send_portfolio_report():
    # Usar session de DB
    db = database.SessionLocal()
    try:
        items = db.query(models.PortfolioItem).all()
        if not items:
            logger.info("El portafolio está vacío, omitiendo reporte WhatsApp.")
            return

        msg_lines = ["📊 *Reporte de Mercado DayTrading* 📊", ""]
        
        for item in items:
            res = analysis.analyze_stock(item.symbol)
            if res:
                signal = res['signal']
                icon = "🟢" if signal == "BUY" else "🔴" if signal == "SELL" else "🟡"
                msg_lines.append(f"{icon} *{item.symbol}*: ${res['current_price']}")
                msg_lines.append(f"└ Sugerencia: {signal}")
                
        msg = "\n".join(msg_lines)
        send_whatsapp_message(msg)
    except Exception as e:
        logger.error(f"Error generando reporte de Whatsapp: {e}")
    finally:
        db.close()
