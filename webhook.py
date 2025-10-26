from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

# This file is served by Vercel as a Python Serverless Function at /api/webhook
# Note: serverless filesystem is ephemeral — consider external storage for persistent logs.

app = Flask(__name__)

scopes = ['https://www.googleapis.com/auth/spreadsheets']
creds = Credentials.from_service_account_file('credentials.json', scopes=scopes)
client = gspread.authorize(creds)

sheet_id = "1WUMefQaW1-42Y8m22NhSLVm4ReGQBCLCCr88s98L2CY"
sheet = client.open_by_key(sheet_id)
worksheet = sheet.get_worksheet(0)

# Add headers if not present
values = worksheet.get_all_values()
if not values or (len(values) > 0 and (not values[0] or values[0][0] != 'Timestamp')):
    worksheet.insert_row([
        'Timestamp',
        'MessageSid',
        'From',
        'To',
        'Body',
        'NumMedia',
        'MediaUrl0',
        'MediaContentType0',
        'ProfileName',
        'WaId',
        'Forwarded',
        'FrequentlyForwarded',
        'OriginalRepliedMessageSid',
        'OriginalRepliedMessageSender',
        'SmsMessageSid',
        'SmsSid',
        'SmsStatus',
        'NumSegments',
        'AccountSid',
        'ApiVersion'
    ], 1)


@app.route('/api/webhook', methods=['POST'])
def whatsapp_webhook():
    """
    Receives WhatsApp messages from Twilio and logs them to Google Sheet.
    On Vercel this endpoint is reachable at: https://<your-deployment>/api/webhook
    """
    try:
        timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

        message_sid = request.values.get('MessageSid', '')
        from_number = request.values.get('From', '')
        to_number = request.values.get('To', '')
        body = request.values.get('Body', '')
        num_media = request.values.get('NumMedia', '0')

        media_url = request.values.get('MediaUrl0', '')
        media_content_type = request.values.get('MediaContentType0', '')

        profile_name = request.values.get('ProfileName', '')
        wa_id = request.values.get('WaId', '')
        forwarded = request.values.get('Forwarded', '')
        frequently_forwarded = request.values.get('FrequentlyForwarded', '')

        original_replied_msg_sid = request.values.get('OriginalRepliedMessageSid', '')
        original_replied_msg_sender = request.values.get('OriginalRepliedMessageSender', '')

        sms_message_sid = request.values.get('SmsMessageSid', '')
        sms_sid = request.values.get('SmsSid', '')
        sms_status = request.values.get('SmsStatus', '')
        num_segments = request.values.get('NumSegments', '')
        account_sid = request.values.get('AccountSid', '')
        api_version = request.values.get('ApiVersion', '')

        # Append to Google Sheet
        try:
            worksheet.append_row([
                timestamp,
                message_sid,
                from_number,
                to_number,
                body,
                num_media,
                media_url,
                media_content_type,
                profile_name,
                wa_id,
                forwarded,
                frequently_forwarded,
                original_replied_msg_sid,
                original_replied_msg_sender,
                sms_message_sid,
                sms_sid,
                sms_status,
                num_segments,
                account_sid,
                api_version
            ])
        except Exception as write_err:
            # Log write errors but still return a success TwiML to Twilio
            print('Sheet write error:', write_err)

        # Console log for debugging
        print(f"[webhook] {timestamp} From={from_number} Body={body[:120]}")

        # Return empty TwiML response (no reply to user)
        resp = MessagingResponse()
        return str(resp)

    except Exception as e:
        print(f"Error processing webhook: {e}")
        resp = MessagingResponse()
        return str(resp)


@app.route('/api/webhook', methods=['GET'])
def webhook_info():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>WhatsApp Webhook Status</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 0;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                color: #333;
            }
            .container {
                background: white;
                border-radius: 15px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                padding: 40px;
                max-width: 600px;
                text-align: center;
                animation: fadeIn 0.8s ease-in;
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(30px); }
                to { opacity: 1; transform: translateY(0); }
            }
            h1 {
                color: #4CAF50;
                margin-bottom: 20px;
                font-size: 2.5em;
            }
            .status {
                background: #e8f5e8;
                border: 2px solid #4CAF50;
                border-radius: 10px;
                padding: 15px;
                margin: 20px 0;
                font-size: 1.2em;
                font-weight: bold;
            }
            .instructions {
                text-align: left;
                margin: 30px 0;
                line-height: 1.6;
            }
            .instructions h2 {
                color: #2196F3;
                margin-top: 30px;
                margin-bottom: 15px;
            }
            .instructions p {
                margin-bottom: 15px;
            }
            .phone-number {
                background: #f5f5f5;
                padding: 10px;
                border-radius: 5px;
                font-family: monospace;
                font-size: 1.1em;
                display: inline-block;
                margin: 10px 0;
            }
            .whatsapp-link {
                display: inline-block;
                background: #25D366;
                color: white;
                padding: 15px 30px;
                text-decoration: none;
                border-radius: 25px;
                font-weight: bold;
                margin-top: 20px;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(37, 211, 102, 0.3);
            }
            .whatsapp-link:hover {
                background: #128C7E;
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(37, 211, 102, 0.4);
            }
            .live-update {
                background: #fff3cd;
                border: 1px solid #ffeaa7;
                border-radius: 5px;
                padding: 15px;
                margin-top: 20px;
                font-style: italic;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 WhatsApp Webhook</h1>
            <div class="status">✅ Webhook is Active!</div>
            
            <div class="instructions">
                <h2>📱 How to Test the Webhook</h2>
                <p>Send a WhatsApp message to this number by clicking the button below to open WhatsApp:</p>
                <a href="https://api.whatsapp.com/send/?phone=%2B14155238886&text=join+star-warm&type=phone_number&app_absent=0" class="whatsapp-link" target="_blank">
                    📲 Send Message to +14155238886
                </a>
                
                <div class="live-update">
                    <a href="https://docs.google.com/spreadsheets/d/1WUMefQaW1-42Y8m22NhSLVm4ReGQBCLCCr88s98L2CY/edit?usp=sharing" target="_blank">
                        📊 View Google Sheet Logs
                    </a>
                    <p>💡 Start messaging and watch the Google Sheet update in real-time!</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content


# Note: Do NOT call app.run() here. Vercel will import `app` and serve it.

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=3000)
