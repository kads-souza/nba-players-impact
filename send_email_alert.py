import smtplib
import logging
import os
from email.mime.text import MIMEText


def send_alert(
    subject: str,
    body: str
) -> None:
    '''
    Envia uma notificação de alerta via e-mail utilizando SMTP.

    Envia e-mails de monitoramento para o pipeline de dados em caso de
    falhas. O assunto é automaticamente prefixado com 'NBA EL ALERT: '.
    As credenciais e destinatários são extraídos das variáveis de ambiente.

    Args:
        subject:
            O assunto do alerta, tipicamente a mensagem de erro.

        body:
            O conteúdo detalhado da mensagem de erro.

    Variáveis de ambiente:
        EMAIL_USER: Endereço de e-mail remetente.
        EMAIL_PASS: Senha de aplicativo de 16 dígitos.
        EMAIL_TO:   Endereço de e-mail destinatário.

    Retorna:
        None
    '''

    message = MIMEText(body)
    message['Subject'] = f'NBA EL ALERT: {subject}'
    message['From'] = os.getenv('EMAIL_USER', '')
    message['To'] = os.getenv('EMAIL_TO', '')

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(os.getenv('EMAIL_USER', ''), os.getenv('EMAIL_PASS', ''))
            server.send_message(message)
            logging.info(f'>> Alerta enviado com sucesso: {subject}.')
    except Exception as e:
        logging.error(f'>> Falha ao enviar e-mail: {e}.')
        raise
